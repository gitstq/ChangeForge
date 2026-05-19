<p align="center">
  <img src="https://img.shields.io/badge/version-1.0.0-blue.svg" alt="Version" />
  <img src="https://img.shields.io/badge/python-3.9+-green.svg" alt="Python" />
  <img src="https://img.shields.io/badge/license-MIT-orange.svg" alt="License" />
  <img src="https://img.shields.io/badge/dependencies-zero-red.svg" alt="Zero Dependencies" />
  <img src="https://img.shields.io/badge/tests-36%20passed-success.svg" alt="Tests" />
</p>

<h1 align="center">🔥 ChangeForge</h1>

<p align="center">
  <strong>Intelligent Changelog Automation Engine</strong><br/>
  Zero dependencies · Multi-format output · Git integration · AI-enhanced
</p>

<p align="center">
  <a href="#-project-introduction">English</a> ·
  <a href="README_zh-CN.md">简体中文</a> ·
  <a href="README_zh-TW.md">繁體中文</a>
</p>

---

## 🎉 Project Introduction

**ChangeForge** is a lightweight, zero-dependency intelligent changelog automation engine. It decouples changelog management from commit messages, allowing developers to create structured change fragments during development and batch-generate professional release notes with a single command.

### 💡 Why ChangeForge?

Traditional changelog tools rely on parsing git commit history, which has several pain points:

- ❌ Commit messages are often poorly written or inconsistent
- ❌ Squash merges lose detailed PR change information
- ❌ Non-code changes (docs, config) are hard to track
- ❌ Changelog format is inconsistent across projects

**ChangeForge** solves these problems with an innovative **fragment-based** approach:

- ✅ **Decoupled from commits** — Create change fragments anytime during development
- ✅ **Structured & consistent** — Enforced format with configurable kinds and templates
- ✅ **Multi-format output** — Generate Markdown, JSON, and HTML simultaneously
- ✅ **Git integration** — Auto-extract fragments from conventional commits
- ✅ **AI-enhanced** — Optional LLM integration for intelligent body generation
- ✅ **Zero dependencies** — Pure Python standard library, pip install and go

---

## ✨ Core Features

| Feature | Description |
|---|---|
| 📝 **Fragment Management** | Create, list, edit, and delete change fragments with YAML format |
| 🏷️ **10 Change Kinds** | Breaking, Feature, Fix, Performance, Refactor, Docs, Test, Chore, CI, Build |
| 📦 **Batch Release** | One command to generate versioned changelog and archive fragments |
| 🔀 **Git Integration** | Auto-extract changes from conventional commits since last tag |
| 📊 **Version Suggestion** | Smart semantic versioning suggestions based on change types |
| 🎨 **Multi-Format Output** | Simultaneously generate Markdown, JSON, and HTML changelogs |
| 🧠 **AI Enhancement** | Optional LLM-powered body generation and improvement |
| ⚙️ **Template Engine** | Built-in Jinja2-like template rendering for full customization |
| 🚀 **GitHub Actions** | Ready-to-use CI/CD workflow for automated changelog generation |
| 🌍 **Multi-Language** | Full i18n support with language switchable documentation |

---

## 🚀 Quick Start

### 📋 Prerequisites

- **Python 3.9+** (no other dependencies required!)

### 🔧 Installation

```bash
# Install from PyPI (recommended)
pip install changeforge

# Or install from source
git clone https://github.com/gitstq/ChangeForge.git
cd ChangeForge
pip install .
```

### ⚡ Basic Usage

```bash
# 1. Initialize ChangeForge in your project
changeforge init

# 2. Create change fragments during development
changeforge new feature -b "Add user authentication system"
changeforge new fix -b "Fix memory leak in data processor" -C core
changeforge new docs -b "Update API documentation"

# 3. List all unreleased fragments
changeforge list

# 4. Batch generate changelog for release
changeforge batch 1.0.0

# 5. View the generated CHANGELOG.md
cat CHANGELOG.md
```

### 🔀 Git Integration

```bash
# Auto-extract fragments from git commits since last tag
changeforge git-extract

# Or specify a custom starting point
changeforge git-extract --since v0.9.0

# Get version suggestion based on unreleased fragments
changeforge version-suggest
```

---

## 📖 Detailed Usage Guide

### 📝 Creating Fragments

```bash
# Basic fragment
changeforge new feature -b "Add dark mode support"

# With component label
changeforge new fix -b "Fix login redirect" -C auth

# Breaking change
changeforge new breaking -b "Remove deprecated API v1" --breaking -C api

# List all unreleased fragments
changeforge list

# List filtered by kind
changeforge list --kind feature

# Delete a fragment
changeforge delete <fragment-id>
```

### 📦 Batch Release

```bash
# Generate changelog (writes CHANGELOG.md and archives fragments)
changeforge batch 1.0.0

# Dry run - preview without writing
changeforge batch 1.0.0 --dry-run

# With custom header
changeforge batch 1.0.0 --header "## My Project Changelog"

# Generate without archiving fragments
changeforge merge 1.0.0
```

### ⚙️ Configuration

ChangeForge uses a `changeforge.json` configuration file. Initialize with:

```bash
changeforge init --formats markdown json html
```

Example configuration:

```json
{
  "changes_dir": ".changes",
  "changelog_file": "CHANGELOG.md",
  "version_format": "## {{version}} - {{date}}",
  "kind_order": ["breaking", "feature", "fix", "docs"],
  "output_formats": ["markdown", "json", "html"],
  "include_date": true,
  "date_format": "%Y-%m-%d"
}
```

View and modify configuration:

```bash
# Show full configuration
changeforge config --show

# Get a specific value
changeforge config --get kinds

# Set a value
changeforge config --set date_format "%Y/%m/%d"
```

### 🎨 Available Change Kinds

| Kind | Label | Emoji |
|---|---|---|
| `breaking` | Breaking Changes | 💥 |
| `feature` | Features | ✨ |
| `fix` | Bug Fixes | 🐛 |
| `performance` | Performance | ⚡ |
| `refactor` | Refactoring | ♻️ |
| `docs` | Documentation | 📝 |
| `test` | Tests | ✅ |
| `chore` | Miscellaneous | 🔧 |
| `ci` | CI/CD | 👷 |
| `build` | Build | 📦 |

### 🧠 AI Enhancement (Optional)

ChangeForge supports optional LLM integration for intelligent changelog generation:

```bash
# Set your API key
export OPENAI_API_KEY="your-api-key"

# Optionally set a custom base URL (for compatible APIs)
export OPENAI_BASE_URL="https://api.openai.com/v1"
```

The AI module can:
- Generate changelog bodies from commit messages
- Improve existing changelog entries
- Auto-categorize changes by kind
- Generate release summaries

---

## 💡 Design Philosophy & Roadmap

### 🎯 Design Philosophy

1. **Fragment-First** — Changelog entries are first-class citizens, not afterthoughts
2. **Zero Dependencies** — Pure Python standard library, maximum portability
3. **Convention over Configuration** — Sensible defaults, full customization available
4. **Git-Agnostic Core** — Works with or without git, but enhances with git integration
5. **AI-Optional** — AI features enhance but never block core functionality

### 🗺️ Roadmap

- [ ] **v1.1.0** — Interactive TUI mode for fragment creation
- [ ] **v1.2.0** — GitHub/GitLab PR auto-linking in changelogs
- [ ] **v1.3.0** — Changelog diff visualization between versions
- [ ] **v2.0.0** — Web dashboard for changelog management
- [ ] **v2.1.0** — Multi-project monorepo support

---

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. 🍴 Fork the repository
2. 🌿 Create your feature branch: `git checkout -b feat/my-feature`
3. 💾 Commit your changes: `git commit -m 'feat: add my feature'`
4. 🚀 Push to the branch: `git push origin feat/my-feature`
5. 📝 Open a Pull Request

### 📋 Commit Convention

We follow [Conventional Commits](https://www.conventionalcommits.org/):

```
feat: new feature
fix: bug fix
docs: documentation
refactor: code refactoring
test: tests
chore: maintenance
```

### 🐛 Issue Reporting

Please use [GitHub Issues](https://github.com/gitstq/ChangeForge/issues) to report bugs or request features.

---

## 📄 License

This project is licensed under the **MIT License**. See the [LICENSE](LICENSE) file for details.

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/gitstq">gitstq</a>
</p>
