"""
Git integration module for ChangeForge.
Extracts change information from git history and pull requests.
"""

import re
import subprocess
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from .config import Config
from .fragment import Fragment


class GitIntegration:
    """Integrates with git to extract change information."""

    CONVENTIONAL_COMMIT_PATTERN = re.compile(
        r"^(feat|fix|docs|style|refactor|perf|test|build|ci|chore|revert)"
        r"(?:\((.+?)\))?"
        r"!?:\s(.+?)(?:\n|$)"
    )

    BREAKING_PATTERN = re.compile(r"BREAKING[ -]CHANGE:\s*(.+)", re.IGNORECASE)

    KIND_MAP = {
        "feat": "feature",
        "fix": "fix",
        "docs": "docs",
        "style": "refactor",
        "refactor": "refactor",
        "perf": "performance",
        "test": "test",
        "build": "build",
        "ci": "ci",
        "chore": "chore",
        "revert": "fix",
    }

    def __init__(self, config: Config):
        self.config = config
        self.git_config = config.git_integration

    def is_git_repo(self) -> bool:
        """Check if current directory is a git repository."""
        try:
            result = subprocess.run(
                ["git", "rev-parse", "--is-inside-work-tree"],
                capture_output=True,
                text=True,
                timeout=10,
            )
            return result.returncode == 0 and result.stdout.strip() == "true"
        except (subprocess.SubprocessError, FileNotFoundError):
            return False

    def get_latest_tag(self) -> Optional[str]:
        """Get the latest git tag."""
        try:
            result = subprocess.run(
                ["git", "describe", "--tags", "--abbrev=0"],
                capture_output=True,
                text=True,
                timeout=10,
            )
            if result.returncode == 0:
                return result.stdout.strip()
        except (subprocess.SubprocessError, FileNotFoundError):
            pass
        return None

    def get_commits_since(self, ref: Optional[str] = None) -> List[Dict]:
        """Get commit messages since a given ref (tag or branch)."""
        if ref:
            cmd = ["git", "log", f"{ref}..HEAD", "--pretty=format:%H%n%s%n%b%n---END---"]
        else:
            cmd = ["git", "log", "--pretty=format:%H%n%s%n%b%n---END---"]

        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=30,
            )
            if result.returncode != 0:
                return []

            commits = []
            entries = result.stdout.strip().split("---END---")
            for entry in entries:
                entry = entry.strip()
                if not entry:
                    continue
                lines = entry.split("\n")
                if len(lines) >= 2:
                    commits.append({
                        "hash": lines[0],
                        "subject": lines[1],
                        "body": "\n".join(lines[2:]).strip(),
                    })
            return commits
        except (subprocess.SubprocessError, FileNotFoundError):
            return []

    def parse_conventional_commit(self, commit: Dict) -> Optional[Dict]:
        """Parse a conventional commit message into structured data."""
        subject = commit["subject"]
        body = commit.get("body", "")
        full_message = f"{subject}\n{body}"

        match = self.CONVENTIONAL_COMMIT_PATTERN.match(subject)
        if not match:
            return None

        commit_type, component, description = match.groups()
        kind = self.KIND_MAP.get(commit_type, "chore")

        # Check for breaking change
        breaking = False
        breaking_body = ""
        is_breaking = "!" in subject[:subject.index(":")]
        breaking_match = self.BREAKING_PATTERN.search(full_message)

        if is_breaking or breaking_match:
            breaking = True
            breaking_body = breaking_match.group(1) if breaking_match else description

        return {
            "kind": "breaking" if breaking else kind,
            "body": breaking_body if breaking else description,
            "component": component,
            "breaking": breaking,
            "hash": commit["hash"][:8],
        }

    def extract_fragments_from_commits(
        self, since_ref: Optional[str] = None
    ) -> List[Fragment]:
        """Extract change fragments from git commits since a ref."""
        commits = self.get_commits_since(since_ref)
        fragments = []

        for commit in commits:
            parsed = self.parse_conventional_commit(commit)
            if parsed:
                fragment = Fragment(
                    kind=parsed["kind"],
                    body=parsed["body"],
                    component=parsed.get("component"),
                    breaking=parsed["breaking"],
                    custom={"git_hash": parsed["hash"]},
                )
                fragments.append(fragment)

        return fragments

    def auto_create_fragments(self, since_ref: Optional[str] = None) -> List[Fragment]:
        """Auto-create fragment files from git commits."""
        from .fragment import FragmentManager

        manager = FragmentManager(self.config)
        manager.init()

        commits = self.get_commits_since(since_ref)
        created = []

        for commit in commits:
            parsed = self.parse_conventional_commit(commit)
            if parsed:
                fragment = manager.create(
                    kind=parsed["kind"],
                    body=parsed["body"],
                    component=parsed.get("component"),
                    breaking=parsed["breaking"],
                    custom={"git_hash": parsed["hash"]},
                )
                created.append(fragment)

        return created

    def suggest_version(self, fragments: List[Fragment], current_version: str) -> str:
        """Suggest next version based on fragment kinds."""
        parts = current_version.lstrip("v").split(".")
        major = int(parts[0]) if len(parts) > 0 else 0
        minor = int(parts[1]) if len(parts) > 1 else 0
        patch = int(parts[2]) if len(parts) > 2 else 0

        has_breaking = any(f.breaking or f.kind == "breaking" for f in fragments)
        has_feature = any(f.kind == "feature" for f in fragments)

        if has_breaking:
            return f"{major + 1}.0.0"
        elif has_feature:
            return f"{major}.{minor + 1}.0"
        else:
            return f"{major}.{minor + 1}.0" if has_feature else f"{major}.{minor}.{patch + 1}"

    def get_changed_files(self, since_ref: Optional[str] = None) -> List[str]:
        """Get list of changed files since a ref."""
        if ref := since_ref or self.get_latest_tag():
            cmd = ["git", "diff", "--name-only", f"{ref}..HEAD"]
        else:
            cmd = ["git", "ls-files"]

        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=15,
            )
            if result.returncode == 0:
                return [f for f in result.stdout.strip().split("\n") if f]
        except (subprocess.SubprocessError, FileNotFoundError):
            pass
        return []
