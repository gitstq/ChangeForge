"""
Template engine for ChangeForge.
Provides Jinja2-like template rendering using only Python standard library.
"""

import re
from typing import Dict, Optional


class TemplateEngine:
    """Lightweight template engine for changelog customization."""

    VARIABLE_PATTERN = re.compile(r"\{\{\s*(\w+(?:\.\w+)*)\s*\}\}")
    CONDITIONAL_PATTERN = re.compile(
        r"\{%\s*if\s+(\w+(?:\.\w+)*)\s*%\}(.*?)\{%\s*endif\s*%\}",
        re.DOTALL,
    )
    LOOP_PATTERN = re.compile(
        r"\{%\s*for\s+(\w+)\s+in\s+(\w+(?:\.\w+)*)\s*%\}(.*?)\{%\s*endfor\s*%\}",
        re.DOTALL,
    )

    def __init__(self):
        self._filters: Dict[str, callable] = {
            "upper": str.upper,
            "lower": str.lower,
            "title": str.title,
            "strip": str.strip,
            "capitalize": str.capitalize,
            "length": len,
        }

    def register_filter(self, name: str, func: callable) -> None:
        """Register a custom template filter."""
        self._filters[name] = func

    def render(self, template: str, context: Dict) -> str:
        """Render a template string with the given context."""
        result = template

        # Process conditionals first
        result = self._process_conditionals(result, context)

        # Process loops
        result = self._process_loops(result, context)

        # Process variables
        result = self._process_variables(result, context)

        return result

    def _process_variables(self, template: str, context: Dict) -> str:
        """Replace {{ variable }} placeholders."""
        def replace_var(match):
            var_path = match.group(1)
            value = self._resolve_path(var_path, context)
            if value is not None:
                return str(value)
            return match.group(0)

        return self.VARIABLE_PATTERN.sub(replace_var, template)

    def _process_conditionals(self, template: str, context: Dict) -> str:
        """Process {% if var %}...{% endif %} blocks."""
        def replace_cond(match):
            var_path = match.group(1)
            content = match.group(2)
            value = self._resolve_path(var_path, context)
            if value:
                return self.render(content, context)
            return ""

        return self.CONDITIONAL_PATTERN.sub(replace_cond, template)

    def _process_loops(self, template: str, context: Dict) -> str:
        """Process {% for item in list %}...{% endfor %} blocks."""
        def replace_loop(match):
            item_name = match.group(1)
            list_path = match.group(2)
            content = match.group(3)

            items = self._resolve_path(list_path, context)
            if not isinstance(items, (list, tuple)):
                return ""

            result_parts = []
            for item in items:
                loop_context = context.copy()
                loop_context[item_name] = item
                result_parts.append(self.render(content, loop_context))

            return "".join(result_parts)

        return self.LOOP_PATTERN.sub(replace_loop, template)

    def _resolve_path(self, path: str, context: Dict):
        """Resolve a dot-notation path in the context."""
        parts = path.split(".")
        value = context
        for part in parts:
            if isinstance(value, dict) and part in value:
                value = value[part]
            elif hasattr(value, part):
                value = getattr(value, part)
            else:
                return None
        return value

    def render_version_header(self, version: str, date: str, template: str) -> str:
        """Render a version header template."""
        return self.render(
            template,
            {"version": version, "date": date},
        )

    def render_kind_section(
        self,
        kind: str,
        label: str,
        emoji: str,
        fragments: list,
        template: str,
    ) -> str:
        """Render a kind section template."""
        return self.render(
            template,
            {
                "kind": kind,
                "label": label,
                "emoji": emoji,
                "fragments": fragments,
                "count": len(fragments),
            },
        )

    def render_fragment_entry(
        self,
        body: str,
        component: Optional[str],
        breaking: bool,
        template: str,
    ) -> str:
        """Render a single fragment entry template."""
        return self.render(
            template,
            {
                "body": body,
                "component": component,
                "breaking": breaking,
            },
        )
