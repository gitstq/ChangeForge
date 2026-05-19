<p align="center">
  <img src="https://img.shields.io/badge/版本-1.0.0-blue.svg" alt="版本" />
  <img src="https://img.shields.io/badge/python-3.9+-green.svg" alt="Python" />
  <img src="https://img.shields.io/badge/许可证-MIT-orange.svg" alt="许可证" />
  <img src="https://img.shields.io/badge/依赖-零依赖-red.svg" alt="零依赖" />
  <img src="https://img.shields.io/badge/测试-36%20通过-success.svg" alt="测试" />
</p>

<h1 align="center">🔥 ChangeForge</h1>

<p align="center">
  <strong>智能变更日志自动化引擎</strong><br/>
  零依赖 · 多格式输出 · Git集成 · AI增强
</p>

<p align="center">
  <a href="README.md">English</a> ·
  <a href="#-项目介绍">简体中文</a> ·
  <a href="README_zh-TW.md">繁體中文</a>
</p>

---

## 🎉 项目介绍

**ChangeForge** 是一款轻量级、零依赖的智能变更日志自动化引擎。它采用创新的**片段式（Fragment-based）**方法，将变更日志管理与提交消息解耦，让开发者在开发过程中随时创建结构化的变更片段，发布时一键批量生成专业的 Release Notes。

### 💡 为什么选择 ChangeForge？

传统的变更日志工具依赖解析 git 提交历史，存在以下痛点：

- ❌ 提交消息往往写得随意、格式不统一
- ❌ Squash merge 后丢失了 PR 中的详细变更信息
- ❌ 非代码变更（文档、配置）难以追踪
- ❌ 不同项目的变更日志格式不一致

**ChangeForge** 用创新的**片段式方法**解决这些问题：

- ✅ **与提交解耦** — 开发过程中随时创建变更片段
- ✅ **结构化且一致** — 强制格式规范，可配置变更类型和模板
- ✅ **多格式输出** — 同时生成 Markdown、JSON、HTML 三种格式
- ✅ **Git 集成** — 从 Conventional Commits 自动提取变更
- ✅ **AI 增强** — 可选 LLM 集成，智能生成变更描述
- ✅ **零依赖** — 纯 Python 标准库，pip install 即用

---

## ✨ 核心特性

| 特性 | 描述 |
|---|---|
| 📝 **片段管理** | 创建、列表、编辑、删除变更片段，YAML 格式存储 |
| 🏷️ **10种变更类型** | 破坏性变更、新功能、修复、性能、重构、文档、测试、杂项、CI、构建 |
| 📦 **批量发布** | 一条命令生成版本化变更日志并归档片段 |
| 🔀 **Git 集成** | 从 Conventional Commits 自动提取变更信息 |
| 📊 **版本建议** | 基于变更类型智能推荐语义化版本号 |
| 🎨 **多格式输出** | 同时生成 Markdown、JSON、HTML 三种格式 |
| 🧠 **AI 增强** | 可选 LLM 驱动的智能变更描述生成与优化 |
| ⚙️ **模板引擎** | 内置类 Jinja2 模板渲染，完全可定制 |
| 🚀 **GitHub Actions** | 开箱即用的 CI/CD 工作流，自动化变更日志生成 |
| 🌍 **多语言** | 完整的国际化支持，可切换语言文档 |

---

## 🚀 快速开始

### 📋 环境要求

- **Python 3.9+**（无需其他任何依赖！）

### 🔧 安装

```bash
# 从 PyPI 安装（推荐）
pip install changeforge

# 或从源码安装
git clone https://github.com/gitstq/ChangeForge.git
cd ChangeForge
pip install .
```

### ⚡ 基本使用

```bash
# 1. 在项目中初始化 ChangeForge
changeforge init

# 2. 在开发过程中创建变更片段
changeforge new feature -b "添加用户认证系统"
changeforge new fix -b "修复数据处理器内存泄漏" -C core
changeforge new docs -b "更新 API 文档"

# 3. 查看所有未发布的变更片段
changeforge list

# 4. 批量生成版本变更日志
changeforge batch 1.0.0

# 5. 查看生成的 CHANGELOG.md
cat CHANGELOG.md
```

### 🔀 Git 集成

```bash
# 从上次 tag 之后的提交自动提取变更片段
changeforge git-extract

# 或指定起始点
changeforge git-extract --since v0.9.0

# 根据未发布片段获取版本建议
changeforge version-suggest
```

---

## 📖 详细使用指南

### 📝 创建变更片段

```bash
# 基本片段
changeforge new feature -b "添加暗黑模式支持"

# 带组件标签
changeforge new fix -b "修复登录重定向问题" -C auth

# 破坏性变更
changeforge new breaking -b "移除已废弃的 API v1" --breaking -C api

# 列出所有未发布片段
changeforge list

# 按类型筛选
changeforge list --kind feature

# 删除片段
changeforge delete <片段ID>
```

### 📦 批量发布

```bash
# 生成变更日志（写入 CHANGELOG.md 并归档片段）
changeforge batch 1.0.0

# 预览模式 - 不写入文件
changeforge batch 1.0.0 --dry-run

# 自定义头部
changeforge batch 1.0.0 --header "## 我的项目变更日志"

# 生成但不归档片段
changeforge merge 1.0.0
```

### ⚙️ 配置管理

ChangeForge 使用 `changeforge.json` 配置文件。初始化时指定格式：

```bash
changeforge init --formats markdown json html
```

配置示例：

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

查看和修改配置：

```bash
# 显示完整配置
changeforge config --show

# 获取特定值
changeforge config --get kinds

# 设置值
changeforge config --set date_format "%Y/%m/%d"
```

### 🎨 可用变更类型

| 类型 | 标签 | 表情 |
|---|---|---|
| `breaking` | 破坏性变更 | 💥 |
| `feature` | 新功能 | ✨ |
| `fix` | 错误修复 | 🐛 |
| `performance` | 性能优化 | ⚡ |
| `refactor` | 代码重构 | ♻️ |
| `docs` | 文档更新 | 📝 |
| `test` | 测试相关 | ✅ |
| `chore` | 杂项维护 | 🔧 |
| `ci` | CI/CD | 👷 |
| `build` | 构建相关 | 📦 |

### 🧠 AI 增强（可选）

ChangeForge 支持可选的 LLM 集成，用于智能变更日志生成：

```bash
# 设置 API 密钥
export OPENAI_API_KEY="your-api-key"

# 可选：设置自定义 API 地址（兼容 OpenAI 格式的 API）
export OPENAI_BASE_URL="https://api.openai.com/v1"
```

AI 模块可以：
- 从提交消息生成变更日志描述
- 优化已有的变更日志条目
- 自动分类变更类型
- 生成版本发布摘要

---

## 💡 设计思路与迭代规划

### 🎯 设计理念

1. **片段优先** — 变更日志条目是一等公民，而非事后补充
2. **零依赖** — 纯 Python 标准库，最大化可移植性
3. **约定优于配置** — 合理的默认值，同时支持完全自定义
4. **Git 无关核心** — 有无 git 都能工作，有 git 则功能更强
5. **AI 可选** — AI 功能增强但不阻塞核心功能

### 🗺️ 迭代规划

- [ ] **v1.1.0** — 交互式 TUI 模式创建片段
- [ ] **v1.2.0** — GitHub/GitLab PR 自动链接到变更日志
- [ ] **v1.3.0** — 版本间变更日志差异可视化
- [ ] **v2.0.0** — Web 仪表板管理变更日志
- [ ] **v2.1.0** — 多项目 Monorepo 支持

---

## 🤝 贡献指南

欢迎贡献！请遵循以下步骤：

1. 🍴 Fork 本仓库
2. 🌿 创建功能分支：`git checkout -b feat/my-feature`
3. 💾 提交变更：`git commit -m 'feat: 添加我的功能'`
4. 🚀 推送分支：`git push origin feat/my-feature`
5. 📝 发起 Pull Request

### 📋 提交规范

我们遵循 [Conventional Commits](https://www.conventionalcommits.org/zh-hans/) 规范：

```
feat: 新功能
fix: 错误修复
docs: 文档更新
refactor: 代码重构
test: 测试
chore: 维护
```

### 🐛 问题反馈

请使用 [GitHub Issues](https://github.com/gitstq/ChangeForge/issues) 报告 Bug 或提出功能建议。

---

## 📄 开源协议

本项目基于 **MIT 许可证** 开源。详见 [LICENSE](LICENSE) 文件。

---

<p align="center">
  用 ❤️ 制作 · <a href="https://github.com/gitstq">gitstq</a>
</p>
