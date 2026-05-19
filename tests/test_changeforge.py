"""
Unit tests for ChangeForge.
"""

import json
import os
import sys
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from changeforge.config import Config, ConfigError
from changeforge.fragment import Fragment, FragmentManager
from changeforge.generator import ChangelogGenerator
from changeforge.template import TemplateEngine
from changeforge.version import SemVer, suggest_version_bump, validate_version


class TestFragment(unittest.TestCase):
    """Test Fragment class."""

    def test_create_fragment(self):
        frag = Fragment(kind="feature", body="Add new feature")
        self.assertEqual(frag.kind, "feature")
        self.assertEqual(frag.body, "Add new feature")
        self.assertIsNotNone(frag.id)
        self.assertIsNotNone(frag.timestamp)

    def test_from_dict(self):
        data = {"kind": "fix", "body": "Fix bug", "component": "core", "breaking": True}
        frag = Fragment.from_dict(data)
        self.assertEqual(frag.kind, "fix")
        self.assertEqual(frag.body, "Fix bug")
        self.assertEqual(frag.component, "core")
        self.assertTrue(frag.breaking)

    def test_from_yaml(self):
        yaml_content = """kind: feature
body: Add new API endpoint
component: api
breaking: false"""
        frag = Fragment.from_yaml(yaml_content)
        self.assertEqual(frag.kind, "feature")
        self.assertEqual(frag.body, "Add new API endpoint")
        self.assertEqual(frag.component, "api")
        self.assertFalse(frag.breaking)

    def test_to_yaml(self):
        frag = Fragment(kind="docs", body="Update README")
        yaml_str = frag.to_yaml()
        self.assertIn("kind: docs", yaml_str)
        self.assertIn("body: Update README", yaml_str)

    def test_to_dict(self):
        frag = Fragment(kind="feature", body="Test", component="core", breaking=True)
        d = frag.to_dict()
        self.assertEqual(d["kind"], "feature")
        self.assertEqual(d["body"], "Test")
        self.assertEqual(d["component"], "core")
        self.assertTrue(d["breaking"])


class TestFragmentManager(unittest.TestCase):
    """Test FragmentManager class."""

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.config = Config(project_root=self.temp_dir)
        self.manager = FragmentManager(self.config)

    def test_init_creates_dirs(self):
        self.manager.init()
        self.assertTrue(self.config.unreleased_dir.exists())
        self.assertTrue(self.config.changes_dir.exists())

    def test_create_and_read(self):
        self.manager.init()
        frag = self.manager.create(kind="feature", body="New feature")
        read_frag = self.manager.read(frag.id)
        self.assertIsNotNone(read_frag)
        self.assertEqual(read_frag.kind, "feature")
        self.assertEqual(read_frag.body, "New feature")

    def test_read_all(self):
        self.manager.init()
        self.manager.create(kind="feature", body="Feature 1")
        self.manager.create(kind="fix", body="Fix 1")
        fragments = self.manager.read_all()
        self.assertEqual(len(fragments), 2)

    def test_read_by_kind(self):
        self.manager.init()
        self.manager.create(kind="feature", body="Feature 1")
        self.manager.create(kind="feature", body="Feature 2")
        self.manager.create(kind="fix", body="Fix 1")
        grouped = self.manager.read_by_kind()
        self.assertEqual(len(grouped["feature"]), 2)
        self.assertEqual(len(grouped["fix"]), 1)

    def test_delete(self):
        self.manager.init()
        frag = self.manager.create(kind="feature", body="To delete")
        result = self.manager.delete(frag.id)
        self.assertTrue(result)
        self.assertIsNone(self.manager.read(frag.id))

    def test_clear(self):
        self.manager.init()
        self.manager.create(kind="feature", body="F1")
        self.manager.create(kind="fix", body="F2")
        count = self.manager.clear()
        self.assertEqual(count, 2)
        self.assertEqual(self.manager.count(), 0)

    def test_count(self):
        self.manager.init()
        self.assertEqual(self.manager.count(), 0)
        self.manager.create(kind="feature", body="F1")
        self.assertEqual(self.manager.count(), 1)

    def test_validate_kind(self):
        self.assertTrue(self.manager.validate_kind("feature"))
        self.assertTrue(self.manager.validate_kind("fix"))
        self.assertFalse(self.manager.validate_kind("invalid_kind"))


class TestChangelogGenerator(unittest.TestCase):
    """Test ChangelogGenerator class."""

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.config = Config(project_root=self.temp_dir)
        self.generator = ChangelogGenerator(self.config)

    def test_generate_markdown(self):
        fragments = [
            Fragment(kind="feature", body="Add new API"),
            Fragment(kind="fix", body="Fix crash on startup"),
        ]
        results = self.generator.generate(fragments, "1.0.0")
        self.assertIn("markdown", results)
        self.assertIn("## 1.0.0", results["markdown"])
        self.assertIn("Add new API", results["markdown"])
        self.assertIn("Fix crash on startup", results["markdown"])

    def test_generate_json(self):
        self.config.set("output_formats", ["json"])
        gen = ChangelogGenerator(self.config)
        fragments = [Fragment(kind="feature", body="Test")]
        results = gen.generate(fragments, "1.0.0")
        self.assertIn("json", results)
        data = json.loads(results["json"])
        self.assertEqual(data["version"], "1.0.0")
        self.assertEqual(len(data["changes"]), 1)

    def test_generate_html(self):
        self.config.set("output_formats", ["html"])
        gen = ChangelogGenerator(self.config)
        fragments = [Fragment(kind="feature", body="Test")]
        results = gen.generate(fragments, "1.0.0")
        self.assertIn("html", results)
        self.assertIn("<!DOCTYPE html>", results["html"])

    def test_write_changelog(self):
        content = "# Changelog\n\n## 1.0.0\n- Test entry\n"
        target = self.generator.write_changelog(content)
        self.assertTrue(target.exists())
        with open(target) as f:
            self.assertEqual(f.read(), content)


class TestTemplateEngine(unittest.TestCase):
    """Test TemplateEngine class."""

    def setUp(self):
        self.engine = TemplateEngine()

    def test_variable_replacement(self):
        result = self.engine.render("Hello {{ name }}!", {"name": "World"})
        self.assertEqual(result, "Hello World!")

    def test_version_template(self):
        result = self.engine.render_version_header("1.0.0", "2026-01-01", "## {{version}} - {{date}}")
        self.assertEqual(result, "## 1.0.0 - 2026-01-01")

    def test_conditional(self):
        result = self.engine.render("{% if show %}Visible{% endif %}", {"show": True})
        self.assertEqual(result, "Visible")

    def test_conditional_false(self):
        result = self.engine.render("{% if show %}Visible{% endif %}", {"show": False})
        self.assertEqual(result, "")

    def test_loop(self):
        result = self.engine.render(
            "{% for item in items %}{{ item }} {% endfor %}",
            {"items": ["a", "b", "c"]},
        )
        self.assertEqual(result, "a b c ")


class TestSemVer(unittest.TestCase):
    """Test SemVer class."""

    def test_parse(self):
        v = SemVer.parse("1.2.3")
        self.assertEqual(v.major, 1)
        self.assertEqual(v.minor, 2)
        self.assertEqual(v.patch, 3)

    def test_parse_with_v_prefix(self):
        v = SemVer.parse("v2.0.0")
        self.assertEqual(v.major, 2)

    def test_parse_prerelease(self):
        v = SemVer.parse("1.0.0-rc.1")
        self.assertEqual(v.prerelease, "rc.1")

    def test_bump_major(self):
        v = SemVer(1, 2, 3).bump_major()
        self.assertEqual(str(v), "2.0.0")

    def test_bump_minor(self):
        v = SemVer(1, 2, 3).bump_minor()
        self.assertEqual(str(v), "1.3.0")

    def test_bump_patch(self):
        v = SemVer(1, 2, 3).bump_patch()
        self.assertEqual(str(v), "1.2.4")

    def test_comparison(self):
        self.assertTrue(SemVer(1, 0, 0) < SemVer(2, 0, 0))
        self.assertTrue(SemVer(1, 1, 0) < SemVer(1, 2, 0))
        self.assertTrue(SemVer(1, 0, 1) < SemVer(1, 0, 2))

    def test_prerelease_lower(self):
        self.assertTrue(SemVer(1, 0, 0, "rc.1") < SemVer(1, 0, 0))

    def test_validate_version(self):
        self.assertTrue(validate_version("1.0.0"))
        self.assertTrue(validate_version("v1.0.0"))
        self.assertTrue(validate_version("1.0.0-rc.1"))
        self.assertFalse(validate_version("invalid"))

    def test_suggest_version_bump(self):
        self.assertEqual(suggest_version_bump(True, False, False, "1.0.0"), "2.0.0")
        self.assertEqual(suggest_version_bump(False, True, False, "1.0.0"), "1.1.0")
        self.assertEqual(suggest_version_bump(False, False, True, "1.0.0"), "1.0.1")


class TestConfig(unittest.TestCase):
    """Test Config class."""

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.config_path = os.path.join(self.temp_dir, "changeforge.json")

    def test_default_config(self):
        config = Config(project_root=self.temp_dir)
        self.assertEqual(config.get("changes_dir"), ".changes")
        self.assertIn("feature", config.kinds)

    def test_save_and_load(self):
        config = Config(config_path=self.config_path, project_root=self.temp_dir)
        config.set("custom_key", "custom_value")
        config.save()

        config2 = Config(config_path=self.config_path, project_root=self.temp_dir)
        self.assertEqual(config2.get("custom_key"), "custom_value")

    def test_dot_notation(self):
        config = Config(project_root=self.temp_dir)
        self.assertEqual(config.get("git_integration.enabled"), False)

    def test_paths(self):
        config = Config(project_root=self.temp_dir)
        self.assertEqual(str(config.changes_dir), os.path.join(self.temp_dir, ".changes"))


if __name__ == "__main__":
    unittest.main()
