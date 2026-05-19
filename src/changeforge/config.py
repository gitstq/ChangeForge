"""
Configuration management for ChangeForge.
Handles loading, validating, and managing project configuration.
"""

import json
import os
from pathlib import Path
from typing import Any, Dict, List, Optional


DEFAULT_CONFIG = {
    "changes_dir": ".changes",
    "unreleased_dir": ".changes/unreleased",
    "changelog_file": "CHANGELOG.md",
    "header_path": None,
    "footer_path": None,
    "version_format": "## {{version}} - {{date}}",
    "kind_prefix": "{{kind}}:",
    "body_template": "- {{body}}",
    "kind_order": [
        "breaking",
        "feature",
        "fix",
        "performance",
        "refactor",
        "docs",
        "test",
        "chore",
        "ci",
        "build",
    ],
    "kinds": {
        "breaking": {"label": "💥 Breaking Changes", "emoji": "💥"},
        "feature": {"label": "✨ Features", "emoji": "✨"},
        "fix": {"label": "🐛 Bug Fixes", "emoji": "🐛"},
        "performance": {"label": "⚡ Performance", "emoji": "⚡"},
        "refactor": {"label": "♻️ Refactoring", "emoji": "♻️"},
        "docs": {"label": "📝 Documentation", "emoji": "📝"},
        "test": {"label": "✅ Tests", "emoji": "✅"},
        "chore": {"label": "🔧 Miscellaneous", "emoji": "🔧"},
        "ci": {"label": "👷 CI/CD", "emoji": "👷"},
        "build": {"label": "📦 Build", "emoji": "📦"},
    },
    "output_formats": ["markdown"],
    "include_date": True,
    "date_format": "%Y-%m-%d",
    "auto_detect_kind": False,
    "git_integration": {
        "enabled": False,
        "auto_extract": False,
        "commit_pattern": r"^(feat|fix|docs|style|refactor|perf|test|build|ci|chore|revert)(\(.+\))?:\s(.+)",
        "breaking_pattern": r"BREAKING[ -]CHANGE",
    },
    "template_engine": {
        "enabled": False,
        "custom_templates_dir": None,
    },
}


class Config:
    """Manages ChangeForge project configuration."""

    def __init__(self, config_path: Optional[str] = None, project_root: Optional[str] = None):
        self.project_root = Path(project_root) if project_root else Path.cwd()
        self.config_path = Path(config_path) if config_path else self.project_root / "changeforge.json"
        self._data: Dict[str, Any] = {}
        self.load()

    def load(self) -> None:
        """Load configuration from file, falling back to defaults."""
        if self.config_path.exists():
            try:
                with open(self.config_path, "r", encoding="utf-8") as f:
                    user_config = json.load(f)
                self._data = self._merge_config(DEFAULT_CONFIG.copy(), user_config)
            except (json.JSONDecodeError, IOError) as e:
                raise ConfigError(f"Failed to load config from {self.config_path}: {e}")
        else:
            self._data = DEFAULT_CONFIG.copy()

    def save(self) -> None:
        """Save current configuration to file."""
        try:
            with open(self.config_path, "w", encoding="utf-8") as f:
                json.dump(self._data, f, indent=2, ensure_ascii=False)
        except IOError as e:
            raise ConfigError(f"Failed to save config to {self.config_path}: {e}")

    def get(self, key: str, default: Any = None) -> Any:
        """Get a configuration value by dot-notation key."""
        keys = key.split(".")
        value = self._data
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        return value

    def set(self, key: str, value: Any) -> None:
        """Set a configuration value by dot-notation key."""
        keys = key.split(".")
        data = self._data
        for k in keys[:-1]:
            if k not in data or not isinstance(data[k], dict):
                data[k] = {}
            data = data[k]
        data[keys[-1]] = value

    @property
    def changes_dir(self) -> Path:
        return self.project_root / self.get("changes_dir", ".changes")

    @property
    def unreleased_dir(self) -> Path:
        return self.project_root / self.get("unreleased_dir", ".changes/unreleased")

    @property
    def changelog_file(self) -> Path:
        return self.project_root / self.get("changelog_file", "CHANGELOG.md")

    @property
    def kind_order(self) -> List[str]:
        return self.get("kind_order", list(DEFAULT_CONFIG["kind_order"]))

    @property
    def kinds(self) -> Dict[str, Dict[str, str]]:
        return self.get("kinds", DEFAULT_CONFIG["kinds"])

    @property
    def output_formats(self) -> List[str]:
        return self.get("output_formats", ["markdown"])

    @property
    def date_format(self) -> str:
        return self.get("date_format", "%Y-%m-%d")

    @property
    def include_date(self) -> bool:
        return self.get("include_date", True)

    @property
    def git_integration(self) -> Dict[str, Any]:
        return self.get("git_integration", {})

    @property
    def version_format(self) -> str:
        return self.get("version_format", "## {{version}} - {{date}}")

    @property
    def body_template(self) -> str:
        return self.get("body_template", "- {{body}}")

    @property
    def kind_prefix(self) -> str:
        return self.get("kind_prefix", "{{kind}}:")

    def _merge_config(self, base: Dict, override: Dict) -> Dict:
        """Deep merge override config into base config."""
        result = base.copy()
        for key, value in override.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self._merge_config(result[key], value)
            else:
                result[key] = value
        return result

    def to_dict(self) -> Dict[str, Any]:
        """Return configuration as a dictionary."""
        return self._data.copy()

    def __repr__(self) -> str:
        return f"Config(path={self.config_path}, root={self.project_root})"


class ConfigError(Exception):
    """Raised when configuration operations fail."""
    pass
