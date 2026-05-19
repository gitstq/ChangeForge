"""
Version management utilities for ChangeForge.
Handles semantic versioning operations.
"""

import re
from typing import Optional, Tuple


SEMVER_PATTERN = re.compile(
    r"^v?(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)"
    r"(?:-((?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*)"
    r"(?:\.(?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*))*))?"
    r"(?:\+([0-9a-zA-Z-]+(?:\.[0-9a-zA-Z-]+)*))?$"
)


class SemVer:
    """Semantic version representation and manipulation."""

    def __init__(
        self,
        major: int = 0,
        minor: int = 0,
        patch: int = 0,
        prerelease: Optional[str] = None,
        build: Optional[str] = None,
    ):
        self.major = major
        self.minor = minor
        self.patch = patch
        self.prerelease = prerelease
        self.build = build

    @classmethod
    def parse(cls, version_str: str) -> "SemVer":
        """Parse a version string into a SemVer object."""
        version_str = version_str.strip().lstrip("v")
        match = SEMVER_PATTERN.match(version_str)
        if not match:
            raise ValueError(f"Invalid semantic version: {version_str}")

        major = int(match.group(1))
        minor = int(match.group(2))
        patch = int(match.group(3))
        prerelease = match.group(4)
        build = match.group(5)

        return cls(major, minor, patch, prerelease, build)

    @classmethod
    def from_string(cls, version_str: str) -> "SemVer":
        """Alias for parse()."""
        return cls.parse(version_str)

    def bump_major(self) -> "SemVer":
        """Return a new SemVer with major version incremented."""
        return SemVer(self.major + 1, 0, 0)

    def bump_minor(self) -> "SemVer":
        """Return a new SemVer with minor version incremented."""
        return SemVer(self.major, self.minor + 1, 0)

    def bump_patch(self) -> "SemVer":
        """Return a new SemVer with patch version incremented."""
        return SemVer(self.major, self.minor, self.patch + 1)

    def bump_prerelease(self, prerelease: str = "rc") -> "SemVer":
        """Return a new SemVer with prerelease version incremented."""
        if self.prerelease and self.prerelease.startswith(f"{prerelease}."):
            try:
                num = int(self.prerelease.split(".")[-1])
                new_pre = f"{prerelease}.{num + 1}"
            except ValueError:
                new_pre = f"{prerelease}.1"
        else:
            new_pre = f"{prerelease}.1"
        return SemVer(self.major, self.minor, self.patch, new_pre, self.build)

    def is_prerelease(self) -> bool:
        """Check if this is a prerelease version."""
        return self.prerelease is not None

    def __str__(self) -> str:
        version = f"{self.major}.{self.minor}.{self.patch}"
        if self.prerelease:
            version += f"-{self.prerelease}"
        if self.build:
            version += f"+{self.build}"
        return version

    def __repr__(self) -> str:
        return f"SemVer({self})"

    def __eq__(self, other) -> bool:
        if not isinstance(other, SemVer):
            return False
        return (
            self.major == other.major
            and self.minor == other.minor
            and self.patch == other.patch
            and self.prerelease == other.prerelease
            and self.build == other.build
        )

    def __lt__(self, other) -> bool:
        if not isinstance(other, SemVer):
            return NotImplemented
        if self.major != other.major:
            return self.major < other.major
        if self.minor != other.minor:
            return self.minor < other.minor
        if self.patch != other.patch:
            return self.patch < other.patch
        # Prerelease versions have lower precedence
        if self.prerelease is None and other.prerelease is None:
            return False
        if self.prerelease is not None and other.prerelease is None:
            return True
        if self.prerelease is None and other.prerelease is not None:
            return False
        return self.prerelease < other.prerelease

    def __le__(self, other) -> bool:
        return self == other or self < other

    def __gt__(self, other) -> bool:
        return not self <= other

    def __ge__(self, other) -> bool:
        return not self < other

    def to_tuple(self) -> Tuple[int, int, int]:
        """Return version as a tuple (major, minor, patch)."""
        return (self.major, self.minor, self.patch)


def suggest_version_bump(
    has_breaking: bool,
    has_feature: bool,
    has_fix: bool,
    current_version: str = "0.0.0",
) -> str:
    """Suggest the next version based on change types.

    Args:
        has_breaking: Whether there are breaking changes.
        has_feature: Whether there are new features.
        has_fix: Whether there are bug fixes.
        current_version: Current version string.

    Returns:
        Suggested next version string.
    """
    current = SemVer.parse(current_version)

    if has_breaking:
        return str(current.bump_major())
    elif has_feature:
        return str(current.bump_minor())
    elif has_fix:
        return str(current.bump_patch())
    else:
        return str(current.bump_patch())


def validate_version(version_str: str) -> bool:
    """Validate if a string is a valid semantic version."""
    try:
        SemVer.parse(version_str)
        return True
    except ValueError:
        return False
