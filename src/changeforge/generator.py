"""
Changelog generation engine for ChangeForge.
Supports Markdown, JSON, and HTML output formats.
"""

import json
import re
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

from .config import Config
from .fragment import Fragment


class ChangelogGenerator:
    """Generates changelog from fragments in multiple formats."""

    def __init__(self, config: Config):
        self.config = config

    def generate(
        self,
        fragments: List[Fragment],
        version: str,
        date: Optional[str] = None,
        header: Optional[str] = None,
        previous_entries: Optional[str] = None,
    ) -> Dict[str, str]:
        """Generate changelog in all configured output formats.

        Args:
            fragments: List of change fragments to include.
            version: Version string for this release.
            date: Release date string. Defaults to today.
            header: Optional header content to prepend.
            previous_entries: Existing changelog content to append.

        Returns:
            Dict mapping format name to generated content.
        """
        if date is None:
            date = datetime.now().strftime(self.config.date_format)

        grouped = self._group_fragments(fragments)
        results = {}

        for fmt in self.config.output_formats:
            if fmt == "markdown":
                results["markdown"] = self._generate_markdown(
                    grouped, version, date, header, previous_entries
                )
            elif fmt == "json":
                results["json"] = self._generate_json(
                    fragments, version, date, header
                )
            elif fmt == "html":
                results["html"] = self._generate_html(
                    grouped, version, date, header, previous_entries
                )

        return results

    def _group_fragments(self, fragments: List[Fragment]) -> Dict[str, List[Fragment]]:
        """Group fragments by kind, respecting kind_order from config."""
        grouped: Dict[str, List[Fragment]] = {}
        for kind in self.config.kind_order:
            kind_fragments = [f for f in fragments if f.kind == kind]
            if kind_fragments:
                grouped[kind] = kind_fragments

        # Add any kinds not in kind_order
        for fragment in fragments:
            if fragment.kind not in grouped:
                grouped[fragment.kind] = [fragment]

        return grouped

    def _generate_markdown(
        self,
        grouped: Dict[str, List[Fragment]],
        version: str,
        date: str,
        header: Optional[str],
        previous_entries: Optional[str],
    ) -> str:
        """Generate Markdown format changelog."""
        lines = []

        # Header
        if header:
            lines.append(header)
            lines.append("")

        # Version header
        if self.config.include_date:
            version_header = self.config.version_format.replace("{{version}}", version).replace("{{date}}", date)
        else:
            version_header = f"## {version}"
        lines.append(version_header)
        lines.append("")

        # Grouped entries
        for kind, fragments in grouped.items():
            kind_config = self.config.kinds.get(kind, {})
            label = kind_config.get("label", kind.title())
            emoji = kind_config.get("emoji", "")

            # Breaking changes section
            breaking_frags = [f for f in fragments if f.breaking]
            if breaking_frags:
                lines.append(f"### {emoji} {label}" if emoji else f"### {label}")
                lines.append("")
                for frag in breaking_frags:
                    prefix = self.config.kind_prefix.replace("{{kind}}", kind)
                    body_line = self.config.body_template.replace("{{body}}", frag.body)
                    component_prefix = f"[{frag.component}] " if frag.component else ""
                    lines.append(f"  {prefix} {component_prefix}{body_line.lstrip('- ')}")
                lines.append("")

            # Non-breaking entries
            non_breaking = [f for f in fragments if not f.breaking]
            if non_breaking:
                lines.append(f"### {emoji} {label}" if emoji else f"### {label}")
                lines.append("")
                for frag in non_breaking:
                    component_prefix = f"**[{frag.component}]** " if frag.component else ""
                    body_line = self.config.body_template.replace("{{body}}", frag.body)
                    lines.append(f"  {component_prefix}{body_line.lstrip('- ')}")
                lines.append("")

        # Previous entries
        if previous_entries:
            lines.append(previous_entries)

        return "\n".join(lines)

    def _generate_json(
        self,
        fragments: List[Fragment],
        version: str,
        date: str,
        header: Optional[str],
    ) -> str:
        """Generate JSON format changelog."""
        data = {
            "version": version,
            "date": date,
            "generated_at": datetime.now().isoformat(),
            "header": header,
            "changes": [],
        }

        for frag in fragments:
            entry = {
                "kind": frag.kind,
                "body": frag.body,
                "breaking": frag.breaking,
                "id": frag.id,
            }
            if frag.component:
                entry["component"] = frag.component
            if frag.custom:
                entry["custom"] = frag.custom
            data["changes"].append(entry)

        return json.dumps(data, indent=2, ensure_ascii=False)

    def _generate_html(
        self,
        grouped: Dict[str, List[Fragment]],
        version: str,
        date: str,
        header: Optional[str],
        previous_entries: Optional[str],
    ) -> str:
        """Generate HTML format changelog."""
        html_parts = [
            "<!DOCTYPE html>",
            "<html lang=\"en\">",
            "<head>",
            "  <meta charset=\"UTF-8\">",
            "  <meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\">",
            f"  <title>Changelog - {version}</title>",
            "  <style>",
            "    body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; max-width: 800px; margin: 0 auto; padding: 20px; color: #333; }",
            "    .version { border-bottom: 2px solid #e1e4e8; padding-bottom: 10px; margin-bottom: 20px; }",
            "    .version h2 { margin: 0; color: #24292e; }",
            "    .version .date { color: #6a737d; font-size: 0.9em; }",
            "    .kind { margin-bottom: 16px; }",
            "    .kind h3 { color: #0366d6; margin-bottom: 8px; }",
            "    .change { padding: 4px 0; color: #24292e; }",
            "    .change .component { font-weight: 600; color: #005cc5; }",
            "    .breaking { color: #d73a49; font-weight: 600; }",
            "  </style>",
            "</head>",
            "<body>",
        ]

        if header:
            html_parts.append(f"  <div class=\"header\">{header}</div>")

        # Version section
        html_parts.append(f"  <div class=\"version\">")
        html_parts.append(f"    <h2>{version}</h2>")
        if self.config.include_date:
            html_parts.append(f"    <span class=\"date\">{date}</span>")
        html_parts.append("  </div>")

        # Changes
        for kind, fragments in grouped.items():
            kind_config = self.config.kinds.get(kind, {})
            label = kind_config.get("label", kind.title())
            emoji = kind_config.get("emoji", "")

            html_parts.append(f"  <div class=\"kind\">")
            html_parts.append(f"    <h3>{emoji} {label}</h3>" if emoji else f"    <h3>{label}</h3>")

            for frag in fragments:
                component = f"<span class=\"component\">[{frag.component}]</span> " if frag.component else ""
                breaking = '<span class="breaking">[BREAKING]</span> ' if frag.breaking else ""
                html_parts.append(f"    <div class=\"change\">{breaking}{component}{frag.body}</div>")

            html_parts.append("  </div>")

        html_parts.extend(["</body>", "</html>"])
        return "\n".join(html_parts)

    def write_changelog(
        self,
        content: str,
        filepath: Optional[Path] = None,
    ) -> Path:
        """Write changelog content to file."""
        target = filepath or self.config.changelog_file
        target.parent.mkdir(parents=True, exist_ok=True)

        with open(target, "w", encoding="utf-8") as f:
            f.write(content)

        return target

    def read_existing_changelog(self) -> Optional[str]:
        """Read existing changelog content."""
        changelog = self.config.changelog_file
        if changelog.exists():
            with open(changelog, "r", encoding="utf-8") as f:
                return f.read()
        return None
