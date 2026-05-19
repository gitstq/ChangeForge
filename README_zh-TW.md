<p align="center">
  <img src="https://img.shields.io/badge/版本-1.0.0-blue.svg" alt="版本" />
  <img src="https://img.shields.io/badge/python-3.9+-green.svg" alt="Python" />
  <img src="https://img.shields.io/badge/授權-MIT-orange.svg" alt="授權" />
  <img src="https://img.shields.io/badge/依賴-零依賴-red.svg" alt="零依賴" />
  <img src="https://img.shields.io/badge/測試-36%20通過-success.svg" alt="測試" />
</p>

<h1 align="center">🔥 ChangeForge</h1>

<p align="center">
  <strong>智慧變更日誌自動化引擎</strong><br/>
  零依賴 · 多格式輸出 · Git整合 · AI增強
</p>

<p align="center">
  <a href="README.md">English</a> ·
  <a href="README_zh-CN.md">简体中文</a> ·
  <a href="#-專案介紹">繁體中文</a>
</p>

---

## 🎉 專案介紹

**ChangeForge** 是一款輕量級、零依賴的智慧變更日誌自動化引擎。它採用創新的**片段式（Fragment-based）**方法，將變更日誌管理與提交訊息解耦，讓開發者在開發過程中隨時建立結構化的變更片段，發佈時一鍵批次產生專業的 Release Notes。

### 💡 為什麼選擇 ChangeForge？

傳統的變更日誌工具依賴解析 git 提交歷史，存在以下痛點：

- ❌ 提交訊息往往寫得隨意、格式不統一
- ❌ Squash merge 後丟失了 PR 中的詳細變更資訊
- ❌ 非程式碼變更（文件、配置）難以追蹤
- ❌ 不同專案的變更日誌格式不一致

**ChangeForge** 用創新的**片段式方法**解決這些問題：

- ✅ **與提交解耦** — 開發過程中隨時建立變更片段
- ✅ **結構化且一致** — 強制格式規範，可配置變更類型和範本
- ✅ **多格式輸出** — 同時產生 Markdown、JSON、HTML 三種格式
- ✅ **Git 整合** — 從 Conventional Commits 自動提取變更
- ✅ **AI 增強** — 可選 LLM 整合，智慧產生變更描述
- ✅ **零依賴** — 純 Python 標準庫，pip install 即用

---

## ✨ 核心特性

| 特性 | 描述 |
|---|---|
| 📝 **片段管理** | 建立、列表、編輯、刪除變更片段，YAML 格式儲存 |
| 🏷️ **10種變更類型** | 破壞性變更、新功能、修復、效能、重構、文件、測試、雜項、CI、建構 |
| 📦 **批次發佈** | 一條命令產生版本化變更日誌並歸檔片段 |
| 🔀 **Git 整合** | 從 Conventional Commits 自動提取變更資訊 |
| 📊 **版本建議** | 基於變更類型智慧推薦語義化版本號 |
| 🎨 **多格式輸出** | 同時產生 Markdown、JSON、HTML 三種格式 |
| 🧠 **AI 增強** | 可選 LLM 驅動的智慧變更描述產生與優化 |
| ⚙️ **範本引擎** — 內建類 Jinja2 範本渲染，完全可定制 |
| 🚀 **GitHub Actions** | 開箱即用的 CI/CD 工作流，自動化變更日誌產生 |
| 🌍 **多語言** | 完整的國際化支援，可切換語言文件 |

---

## 🚀 快速開始

### 📋 環境要求

- **Python 3.9+**（無需其他任何依賴！）

### 🔧 安裝

```bash
# 從 PyPI 安裝（推薦）
pip install changeforge

# 或從原始碼安裝
git clone https://github.com/gitstq/ChangeForge.git
cd ChangeForge
pip install .
```

### ⚡ 基本使用

```bash
# 1. 在專案中初始化 ChangeForge
changeforge init

# 2. 在開發過程中建立變更片段
changeforge new feature -b "新增使用者認證系統"
changeforge new fix -b "修復資料處理器記憶體洩漏" -C core
changeforge new docs -b "更新 API 文件"

# 3. 查看所有未發佈的變更片段
changeforge list

# 4. 批次產生版本變更日誌
changeforge batch 1.0.0

# 5. 查看產生的 CHANGELOG.md
cat CHANGELOG.md
```

### 🔀 Git 整合

```bash
# 從上次 tag 之後的提交自動提取變更片段
changeforge git-extract

# 或指定起始點
changeforge git-extract --since v0.9.0

# 根據未發佈片段取得版本建議
changeforge version-suggest
```

---

## 📖 詳細使用指南

### 📝 建立變更片段

```bash
# 基本片段
changeforge new feature -b "新增深色模式支援"

# 帶元件標籤
changeforge new fix -b "修復登入重新導向問題" -C auth

# 破壞性變更
changeforge new breaking -b "移除已廢棄的 API v1" --breaking -C api

# 列出所有未發佈片段
changeforge list

# 按類型篩選
changeforge list --kind feature

# 刪除片段
changeforge delete <片段ID>
```

### 📦 批次發佈

```bash
# 產生變更日誌（寫入 CHANGELOG.md 並歸檔片段）
changeforge batch 1.0.0

# 預覽模式 - 不寫入檔案
changeforge batch 1.0.0 --dry-run

# 自訂標題
changeforge batch 1.0.0 --header "## 我的專案變更日誌"

# 產生但不歸檔片段
changeforge merge 1.0.0
```

### ⚙️ 配置管理

ChangeForge 使用 `changeforge.json` 配置檔案。初始化時指定格式：

```bash
changeforge init --formats markdown json html
```

配置範例：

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
# 顯示完整配置
changeforge config --show

# 取得特定值
changeforge config --get kinds

# 設定值
changeforge config --set date_format "%Y/%m/%d"
```

### 🎨 可用變更類型

| 類型 | 標籤 | 表情 |
|---|---|---|
| `breaking` | 破壞性變更 | 💥 |
| `feature` | 新功能 | ✨ |
| `fix` | 錯誤修復 | 🐛 |
| `performance` | 效能優化 | ⚡ |
| `refactor` | 程式碼重構 | ♻️ |
| `docs` | 文件更新 | 📝 |
| `test` | 測試相關 | ✅ |
| `chore` | 雜項維護 | 🔧 |
| `ci` | CI/CD | 👷 |
| `build` | 建構相關 | 📦 |

### 🧠 AI 增強（可選）

ChangeForge 支援可選的 LLM 整合，用於智慧變更日誌產生：

```bash
# 設定 API 金鑰
export OPENAI_API_KEY="your-api-key"

# 可選：設定自訂 API 位址（相容 OpenAI 格式的 API）
export OPENAI_BASE_URL="https://api.openai.com/v1"
```

AI 模組可以：
- 從提交訊息產生變更日誌描述
- 優化已有的變更日誌條目
- 自動分類變更類型
- 產生版本發佈摘要

---

## 💡 設計思路與迭代規劃

### 🎯 設計理念

1. **片段優先** — 變更日誌條目是一等公民，而非事後補充
2. **零依賴** — 純 Python 標準庫，最大化可攜性
3. **約定優於配置** — 合理的預設值，同時支援完全自訂
4. **Git 無關核心** — 有無 git 都能工作，有 git 則功能更強
5. **AI 可選** — AI 功能增強但不阻塞核心功能

### 🗺️ 迭代規劃

- [ ] **v1.1.0** — 互動式 TUI 模式建立片段
- [ ] **v1.2.0** — GitHub/GitLab PR 自動連結到變更日誌
- [ ] **v1.3.0** — 版本間變更日誌差異視覺化
- [ ] **v2.0.0** — Web 儀表板管理變更日誌
- [ ] **v2.1.0** — 多專案 Monorepo 支援

---

## 🤝 貢獻指南

歡迎貢獻！請遵循以下步驟：

1. 🍴 Fork 本倉庫
2. 🌿 建立功能分支：`git checkout -b feat/my-feature`
3. 💾 提交變更：`git commit -m 'feat: 新增我的功能'`
4. 🚀 推送分支：`git push origin feat/my-feature`
5. 📝 發起 Pull Request

### 📋 提交規範

我們遵循 [Conventional Commits](https://www.conventionalcommits.org/) 規範：

```
feat: 新功能
fix: 錯誤修復
docs: 文件更新
refactor: 程式碼重構
test: 測試
chore: 維護
```

### 🐛 問題回報

請使用 [GitHub Issues](https://github.com/gitstq/ChangeForge/issues) 回報 Bug 或提出功能建議。

---

## 📄 開源協議

本專案基於 **MIT 授權條款** 開源。詳見 [LICENSE](LICENSE) 檔案。

---

<p align="center">
  用 ❤️ 製作 · <a href="https://github.com/gitstq">gitstq</a>
</p>
