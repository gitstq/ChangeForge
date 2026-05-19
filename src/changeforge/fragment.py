"""
Fragment management for ChangeForge.
Handles creating, reading, updating, and deleting change fragments.
"""

import os
import re
import uuid
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

from .config import Config


class Fragment:
    """Represents a single change fragment."""

    def __init__(
        self,
        kind: str,
        body: str,
        component: Optional[str] = None,
        breaking: bool = False,
        custom: Optional[Dict] = None,
        fragment_id: Optional[str] = None,
        timestamp: Optional[str] = None,
    ):
        self.kind = kind
        self.body = body
        self.component = component
        self.breaking = breaking
        self.custom = custom or {}
        self.id = fragment_id or self._generate_id()
        self.timestamp = timestamp or datetime.now().strftime("%Y%m%d%H%M%S")

    def _generate_id(self) -> str:
        """Generate a unique fragment ID."""
        short_uuid = uuid.uuid4().hex[:8]
        ts = datetime.now().strftime("%Y%m%d%H%M%S")
        return f"{ts}-{short_uuid}"

    @classmethod
    def from_dict(cls, data: Dict) -> "Fragment":
        """Create a Fragment from a dictionary."""
        return cls(
            kind=data.get("kind", "chore"),
            body=data.get("body", ""),
            component=data.get("component"),
            breaking=data.get("breaking", False),
            custom=data.get("custom"),
            fragment_id=data.get("id"),
            timestamp=data.get("timestamp"),
        )

    @classmethod
    def from_yaml(cls, content: str) -> "Fragment":
        """Parse a Fragment from YAML-like content (simple key: value format)."""
        data = {}
        body_lines = []
        in_body = False
        known_keys = {"kind", "body", "component", "breaking", "id", "timestamp", "custom"}

        for line in content.strip().split("\n"):
            line = line.rstrip()
            stripped = line.strip()
            if not stripped:
                continue
            # Check if this line starts a known key
            key_match = re.match(r"^(\w+):\s*(.*)$", stripped)
            if key_match and key_match.group(1) in known_keys:
                key, value = key_match.groups()
                value = value.strip().strip('"').strip("'")
                if key == "body":
                    in_body = True
                    body_lines.append(value)
                elif value.lower() in ("true", "yes", "1"):
                    data[key] = True
                elif value.lower() in ("false", "no", "0"):
                    data[key] = False
                else:
                    data[key] = value
                    in_body = False
            elif in_body:
                body_lines.append(stripped)
            elif stripped:
                body_lines.append(stripped)

        data["body"] = "\n".join(body_lines).strip()
        return cls.from_dict(data)

    def to_dict(self) -> Dict:
        """Convert Fragment to dictionary."""
        data = {
            "kind": self.kind,
            "body": self.body,
            "id": self.id,
            "timestamp": self.timestamp,
        }
        if self.component:
            data["component"] = self.component
        if self.breaking:
            data["breaking"] = True
        if self.custom:
            data["custom"] = self.custom
        return data

    def to_yaml(self) -> str:
        """Convert Fragment to YAML-like string."""
        lines = [
            f"kind: {self.kind}",
            f"body: {self.body}",
            f"id: {self.id}",
            f"timestamp: {self.timestamp}",
        ]
        if self.component:
            lines.insert(2, f"component: {self.component}")
        if self.breaking:
            lines.insert(2, "breaking: true")
        if self.custom:
            for key, value in self.custom.items():
                lines.append(f"{key}: {value}")
        return "\n".join(lines)

    def __repr__(self) -> str:
        return f"Fragment(id={self.id}, kind={self.kind}, body={self.body[:50]}...)"


class FragmentManager:
    """Manages change fragments on the filesystem."""

    def __init__(self, config: Config):
        self.config = config
        self.unreleased_dir = config.unreleased_dir

    def init(self) -> None:
        """Initialize the fragments directory structure."""
        self.unreleased_dir.mkdir(parents=True, exist_ok=True)
        changes_dir = self.config.changes_dir
        changes_dir.mkdir(parents=True, exist_ok=True)

    def create(
        self,
        kind: str,
        body: str,
        component: Optional[str] = None,
        breaking: bool = False,
        custom: Optional[Dict] = None,
    ) -> Fragment:
        """Create a new change fragment file."""
        self.init()
        fragment = Fragment(
            kind=kind,
            body=body,
            component=component,
            breaking=breaking,
            custom=custom,
        )

        filename = f"{fragment.id}.yaml"
        filepath = self.unreleased_dir / filename

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(fragment.to_yaml())

        return fragment

    def read(self, fragment_id: str) -> Optional[Fragment]:
        """Read a fragment by ID."""
        filepath = self.unreleased_dir / f"{fragment_id}.yaml"
        if not filepath.exists():
            return None
        with open(filepath, "r", encoding="utf-8") as f:
            return Fragment.from_yaml(f.read())

    def read_all(self) -> List[Fragment]:
        """Read all unreleased fragments."""
        if not self.unreleased_dir.exists():
            return []

        fragments = []
        for filepath in sorted(self.unreleased_dir.glob("*.yaml")):
            try:
                with open(filepath, "r", encoding="utf-8") as f:
                    fragment = Fragment.from_yaml(f.read())
                    fragments.append(fragment)
            except (IOError, ValueError) as e:
                print(f"Warning: Failed to read fragment {filepath}: {e}")
        return fragments

    def read_by_kind(self) -> Dict[str, List[Fragment]]:
        """Read all fragments grouped by kind."""
        fragments = self.read_all()
        grouped: Dict[str, List[Fragment]] = {}
        for fragment in fragments:
            kind = fragment.kind
            if kind not in grouped:
                grouped[kind] = []
            grouped[kind].append(fragment)
        return grouped

    def delete(self, fragment_id: str) -> bool:
        """Delete a fragment by ID."""
        filepath = self.unreleased_dir / f"{fragment_id}.yaml"
        if filepath.exists():
            filepath.unlink()
            return True
        return False

    def clear(self) -> int:
        """Delete all unreleased fragments. Returns count of deleted files."""
        if not self.unreleased_dir.exists():
            return 0
        count = 0
        for filepath in self.unreleased_dir.glob("*.yaml"):
            filepath.unlink()
            count += 1
        return count

    def archive(self, version: str) -> Path:
        """Move unreleased fragments to a versioned archive directory."""
        archive_dir = self.config.changes_dir / version
        archive_dir.mkdir(parents=True, exist_ok=True)

        count = 0
        for filepath in self.unreleased_dir.glob("*.yaml"):
            dest = archive_dir / filepath.name
            filepath.rename(dest)
            count += 1

        return archive_dir

    def merge_fragment(self, fragment_id: str, updates: Dict) -> Optional[Fragment]:
        """Update an existing fragment with new values."""
        fragment = self.read(fragment_id)
        if not fragment:
            return None

        if "kind" in updates:
            fragment.kind = updates["kind"]
        if "body" in updates:
            fragment.body = updates["body"]
        if "component" in updates:
            fragment.component = updates["component"]
        if "breaking" in updates:
            fragment.breaking = updates["breaking"]
        if "custom" in updates:
            fragment.custom.update(updates["custom"])

        filepath = self.unreleased_dir / f"{fragment_id}.yaml"
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(fragment.to_yaml())

        return fragment

    def count(self) -> int:
        """Count unreleased fragments."""
        if not self.unreleased_dir.exists():
            return 0
        return len(list(self.unreleased_dir.glob("*.yaml")))

    def validate_kind(self, kind: str) -> bool:
        """Check if a kind is valid according to config."""
        return kind in self.config.kinds

    def get_available_kinds(self) -> List[str]:
        """Get list of available change kinds."""
        return list(self.config.kinds.keys())
