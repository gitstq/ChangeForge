"""
Main CLI entry point for ChangeForge.
Provides all command-line subcommands.
"""

import argparse
import json
import sys
from pathlib import Path
from typing import List, Optional

from . import __version__
from .config import Config, ConfigError
from .fragment import Fragment, FragmentManager
from .generator import ChangelogGenerator
from .git import GitIntegration
from .template import TemplateEngine
from .version import SemVer, suggest_version_bump, validate_version


def create_parser() -> argparse.ArgumentParser:
    """Create the CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="changeforge",
        description="🔥 ChangeForge - Intelligent Changelog Automation Engine",
        epilog="Zero dependencies. Pure Python. MIT License.",
    )
    parser.add_argument(
        "-v", "--version",
        action="version",
        version=f"ChangeForge v{__version__}",
    )
    parser.add_argument(
        "-c", "--config",
        default=None,
        help="Path to configuration file (default: changeforge.json)",
    )
    parser.add_argument(
        "-r", "--root",
        default=None,
        help="Project root directory (default: current directory)",
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # init command
    init_parser = subparsers.add_parser(
        "init",
        help="Initialize ChangeForge in the current project",
    )
    init_parser.add_argument(
        "--formats",
        nargs="+",
        choices=["markdown", "json", "html"],
        default=["markdown"],
        help="Output formats to enable",
    )

    # new command
    new_parser = subparsers.add_parser(
        "new",
        help="Create a new change fragment",
    )
    new_parser.add_argument(
        "kind",
        help="Change kind (e.g., feature, fix, breaking, docs)",
    )
    new_parser.add_argument(
        "-b", "--body",
        required=True,
        help="Description of the change",
    )
    new_parser.add_argument(
        "-C", "--component",
        default=None,
        help="Component or module this change affects",
    )
    new_parser.add_argument(
        "--breaking",
        action="store_true",
        help="Mark this change as breaking",
    )

    # batch command
    batch_parser = subparsers.add_parser(
        "batch",
        help="Batch fragments into a changelog release",
    )
    batch_parser.add_argument(
        "version",
        help="Version for this release (e.g., 1.2.0)",
    )
    batch_parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview without writing files",
    )
    batch_parser.add_argument(
        "--header",
        default=None,
        help="Custom header for the changelog",
    )

    # list command
    list_parser = subparsers.add_parser(
        "list",
        aliases=["ls"],
        help="List all unreleased change fragments",
    )
    list_parser.add_argument(
        "--kind",
        default=None,
        help="Filter by kind",
    )
    list_parser.add_argument(
        "--json",
        action="store_true",
        help="Output in JSON format",
    )

    # delete command
    del_parser = subparsers.add_parser(
        "delete",
        aliases=["rm"],
        help="Delete a change fragment",
    )
    del_parser.add_argument(
        "fragment_id",
        help="ID of the fragment to delete",
    )

    # merge command
    merge_parser = subparsers.add_parser(
        "merge",
        help="Generate changelog without archiving fragments",
    )
    merge_parser.add_argument(
        "version",
        help="Version for this release",
    )
    merge_parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview without writing files",
    )

    # git-extract command
    git_parser = subparsers.add_parser(
        "git-extract",
        help="Extract change fragments from git commits",
    )
    git_parser.add_argument(
        "--since",
        default=None,
        help="Git ref to extract commits since (e.g., v1.0.0)",
    )
    git_parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview without creating fragments",
    )

    # version-suggest command
    ver_parser = subparsers.add_parser(
        "version-suggest",
        help="Suggest next version based on unreleased fragments",
    )
    ver_parser.add_argument(
        "--current",
        default=None,
        help="Current version (default: latest git tag)",
    )

    # kinds command
    subparsers.add_parser(
        "kinds",
        help="List available change kinds",
    )

    # config command
    cfg_parser = subparsers.add_parser(
        "config",
        help="Manage project configuration",
    )
    cfg_parser.add_argument(
        "--get",
        default=None,
        help="Get a config value",
    )
    cfg_parser.add_argument(
        "--set",
        nargs=2,
        metavar=("KEY", "VALUE"),
        help="Set a config value",
    )
    cfg_parser.add_argument(
        "--show",
        action="store_true",
        help="Show full configuration",
    )

    # template command
    tpl_parser = subparsers.add_parser(
        "template",
        help="Preview template rendering",
    )
    tpl_parser.add_argument(
        "template_str",
        help="Template string to render",
    )
    tpl_parser.add_argument(
        "--version",
        default="1.0.0",
        help="Version to use in template context",
    )
    tpl_parser.add_argument(
        "--date",
        default=None,
        help="Date to use in template context",
    )

    return parser


def cmd_init(args, config: Config) -> int:
    """Initialize ChangeForge project."""
    print("🔥 Initializing ChangeForge...")

    # Create directory structure
    manager = FragmentManager(config)
    manager.init()

    # Update config with formats
    config.set("output_formats", args.formats)
    config.save()

    # Create initial changelog header
    changelog = config.changelog_file
    if not changelog.exists():
        header = "# Changelog\n\nAll notable changes to this project will be documented in this file.\n\n"
        with open(changelog, "w", encoding="utf-8") as f:
            f.write(header)
        print(f"  ✅ Created {changelog.name}")

    print(f"  ✅ Created {config.changes_dir}/")
    print(f"  ✅ Created {config.unreleased_dir}/")
    print(f"  ✅ Saved changeforge.json")
    print(f"\n🎉 ChangeForge initialized successfully!")
    print(f"   Run 'changeforge new feature -b \"Your feature description\"' to create your first fragment.")
    return 0


def cmd_new(args, config: Config) -> int:
    """Create a new change fragment."""
    manager = FragmentManager(config)

    if not manager.validate_kind(args.kind):
        available = manager.get_available_kinds()
        print(f"❌ Invalid kind: '{args.kind}'")
        print(f"   Available kinds: {', '.join(available)}")
        return 1

    fragment = manager.create(
        kind=args.kind,
        body=args.body,
        component=args.component,
        breaking=args.breaking,
    )

    kind_config = config.kinds.get(args.kind, {})
    emoji = kind_config.get("emoji", "📝")
    label = kind_config.get("label", args.kind.title())

    print(f"✅ Fragment created: {fragment.id}")
    print(f"   {emoji} {label}: {args.body}")
    if args.breaking:
        print(f"   💥 Breaking Change: YES")
    if args.component:
        print(f"   📦 Component: {args.component}")
    return 0


def cmd_batch(args, config: Config) -> int:
    """Batch fragments into a release."""
    if not validate_version(args.version):
        print(f"❌ Invalid version format: '{args.version}'")
        print(f"   Expected format: MAJOR.MINOR.PATCH (e.g., 1.2.0)")
        return 1

    manager = FragmentManager(config)
    fragments = manager.read_all()

    if not fragments:
        print("⚠️  No unreleased fragments found.")
        print("   Run 'changeforge new <kind> -b \"description\"' to create fragments first.")
        return 0

    generator = ChangelogGenerator(config)
    existing = generator.read_existing_changelog()

    results = generator.generate(
        fragments=fragments,
        version=args.version,
        header=None,
        previous_entries=existing,
    )

    if args.dry_run:
        print("📋 Dry run - preview of generated changelog:")
        print("=" * 60)
        for fmt, content in results.items():
            print(f"\n--- {fmt.upper()} ---")
            print(content[:2000])
            if len(content) > 2000:
                print(f"... (truncated, {len(content)} chars total)")
        print(f"\n📊 Summary: {len(fragments)} fragments for version {args.version}")
        return 0

    # Write changelog
    if "markdown" in results:
        target = generator.write_changelog(results["markdown"])
        print(f"✅ Updated {target}")

    # Write JSON if configured
    if "json" in results:
        json_path = config.project_root / f"changelog-{args.version}.json"
        generator.write_changelog(results["json"], json_path)
        print(f"✅ Created {json_path}")

    # Write HTML if configured
    if "html" in results:
        html_path = config.project_root / f"changelog-{args.version}.html"
        generator.write_changelog(results["html"], html_path)
        print(f"✅ Created {html_path}")

    # Archive fragments
    archive_dir = manager.archive(args.version)
    print(f"✅ Archived {len(fragments)} fragments to {archive_dir.name}/")

    # Summary
    kind_counts = {}
    for f in fragments:
        kind_counts[f.kind] = kind_counts.get(f.kind, 0) + 1

    print(f"\n🎉 Release {args.version} changelog generated!")
    print(f"   📊 Changes: {len(fragments)} fragments")
    for kind, count in kind_counts.items():
        emoji = config.kinds.get(kind, {}).get("emoji", "📝")
        print(f"      {emoji} {kind}: {count}")
    return 0


def cmd_list(args, config: Config) -> int:
    """List unreleased fragments."""
    manager = FragmentManager(config)
    fragments = manager.read_all()

    if args.kind:
        fragments = [f for f in fragments if f.kind == args.kind]

    if not fragments:
        print("📭 No unreleased fragments found.")
        return 0

    if args.json:
        data = [f.to_dict() for f in fragments]
        print(json.dumps(data, indent=2, ensure_ascii=False))
        return 0

    print(f"📋 Unreleased fragments ({len(fragments)}):\n")
    for frag in fragments:
        kind_config = config.kinds.get(frag.kind, {})
        emoji = kind_config.get("emoji", "📝")
        breaking_tag = " 💥" if frag.breaking else ""
        component_tag = f" [{frag.component}]" if frag.component else ""
        print(f"  {emoji} [{frag.id}]{component_tag}{breaking_tag} {frag.body}")

    return 0


def cmd_delete(args, config: Config) -> int:
    """Delete a fragment."""
    manager = FragmentManager(config)
    fragment = manager.read(args.fragment_id)

    if not fragment:
        print(f"❌ Fragment not found: {args.fragment_id}")
        return 1

    if manager.delete(args.fragment_id):
        print(f"✅ Deleted fragment: {args.fragment_id}")
        return 0
    return 1


def cmd_merge(args, config: Config) -> int:
    """Generate changelog without archiving."""
    if not validate_version(args.version):
        print(f"❌ Invalid version format: '{args.version}'")
        return 1

    manager = FragmentManager(config)
    fragments = manager.read_all()

    if not fragments:
        print("⚠️  No unreleased fragments found.")
        return 0

    generator = ChangelogGenerator(config)
    existing = generator.read_existing_changelog()

    results = generator.generate(
        fragments=fragments,
        version=args.version,
        previous_entries=existing,
    )

    if args.dry_run:
        print("📋 Dry run preview:")
        print(results.get("markdown", ""))
        return 0

    if "markdown" in results:
        generator.write_changelog(results["markdown"])
        print(f"✅ Changelog updated for version {args.version}")

    return 0


def cmd_git_extract(args, config: Config) -> int:
    """Extract fragments from git commits."""
    git = GitIntegration(config)

    if not git.is_git_repo():
        print("❌ Not a git repository.")
        return 1

    since = args.since or git.get_latest_tag()
    commits = git.get_commits_since(since)

    if not commits:
        print("📭 No commits found since the specified ref.")
        return 0

    fragments = git.extract_fragments_from_commits(since)
    skipped = len(commits) - len(fragments)

    if args.dry_run:
        print(f"📋 Dry run - would extract {len(fragments)} fragments from {len(commits)} commits:")
        for frag in fragments:
            emoji = config.kinds.get(frag.kind, {}).get("emoji", "📝")
            print(f"  {emoji} [{frag.kind}] {frag.body}")
        if skipped > 0:
            print(f"\n⚠️  Skipped {skipped} non-conventional commits")
        return 0

    created = git.auto_create_fragments(since)
    print(f"✅ Created {len(created)} fragments from {len(commits)} commits")
    if skipped > 0:
        print(f"⚠️  Skipped {skipped} non-conventional commits")
    for frag in created:
        emoji = config.kinds.get(frag.kind, {}).get("emoji", "📝")
        print(f"  {emoji} [{frag.kind}] {frag.body}")

    return 0


def cmd_version_suggest(args, config: Config) -> int:
    """Suggest next version."""
    manager = FragmentManager(config)
    fragments = manager.read_all()

    git = GitIntegration(config)
    current = args.current
    if not current and git.is_git_repo():
        current = git.get_latest_tag()
    if not current:
        current = "0.0.0"

    has_breaking = any(f.breaking or f.kind == "breaking" for f in fragments)
    has_feature = any(f.kind == "feature" for f in fragments)
    has_fix = any(f.kind == "fix" for f in fragments)

    suggested = suggest_version_bump(has_breaking, has_feature, has_fix, current)

    print(f"📊 Version Analysis:")
    print(f"   Current version: {current}")
    print(f"   Unreleased fragments: {len(fragments)}")
    if has_breaking:
        print(f"   💥 Breaking changes: YES")
    if has_feature:
        print(f"   ✨ Features: YES")
    if has_fix:
        print(f"   🐛 Bug fixes: YES")
    print(f"\n   🎯 Suggested next version: {suggested}")
    return 0


def cmd_kinds(args, config: Config) -> int:
    """List available kinds."""
    print("📋 Available change kinds:\n")
    for kind_id, kind_config in config.kinds.items():
        emoji = kind_config.get("emoji", "📝")
        label = kind_config.get("label", kind_id.title())
        print(f"  {emoji} {kind_id:15s} {label}")
    return 0


def cmd_config(args, config: Config) -> int:
    """Manage configuration."""
    if args.show:
        print(json.dumps(config.to_dict(), indent=2, ensure_ascii=False))
        return 0

    if args.get:
        value = config.get(args.get)
        if value is not None:
            print(json.dumps(value, indent=2, ensure_ascii=False))
        else:
            print(f"❌ Config key not found: {args.get}")
            return 1
        return 0

    if args.set:
        key, value = args.set
        # Try to parse as JSON for complex values
        try:
            parsed = json.loads(value)
        except json.JSONDecodeError:
            parsed = value
        config.set(key, parsed)
        config.save()
        print(f"✅ Set {key} = {value}")
        return 0

    print("Usage: changeforge config --show | --get KEY | --set KEY VALUE")
    return 1


def cmd_template(args, config: Config) -> int:
    """Preview template rendering."""
    from datetime import datetime

    engine = TemplateEngine()
    date = args.date or datetime.now().strftime(config.date_format)

    result = engine.render_version_header(args.version, date, args.template_str)
    print(result)
    return 0


def main(argv: Optional[List[str]] = None) -> int:
    """Main entry point."""
    parser = create_parser()
    args = parser.parse_args(argv)

    if not args.command:
        parser.print_help()
        return 0

    try:
        config = Config(
            config_path=args.config,
            project_root=args.root,
        )
    except ConfigError as e:
        print(f"❌ Configuration error: {e}")
        return 1

    commands = {
        "init": cmd_init,
        "new": cmd_new,
        "batch": cmd_batch,
        "list": cmd_list,
        "ls": cmd_list,
        "delete": cmd_delete,
        "rm": cmd_delete,
        "merge": cmd_merge,
        "git-extract": cmd_git_extract,
        "version-suggest": cmd_version_suggest,
        "kinds": cmd_kinds,
        "config": cmd_config,
        "template": cmd_template,
    }

    handler = commands.get(args.command)
    if handler:
        return handler(args, config)
    else:
        parser.print_help()
        return 1


if __name__ == "__main__":
    sys.exit(main())
