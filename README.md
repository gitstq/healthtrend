<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8+-blue.svg" alt="Python Version">
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="License">
  <img src="https://img.shields.io/badge/Zero%20Dependencies-✓-brightgreen.svg" alt="Zero Dependencies">
</p>

<p align="center">
  <a href="#english">English</a> | 
  <a href="#简体中文">简体中文</a> | 
  <a href="#繁體中文">繁體中文</a>
</p>

---

<a name="english"></a>
# 🏥 HealthTrend

> **Lightweight Terminal Repository Health Trend Tracking Engine**

A zero-dependency CLI tool for tracking repository health metrics over time, identifying degradation patterns, and generating beautiful trend reports.

## 🎉 Project Introduction

HealthTrend is designed for developers who want to **monitor the long-term health** of their codebases. Unlike one-time health checkers, HealthTrend tracks your repository's health **over time**, helping you:

- 📈 **Identify Trends**: See if your codebase is improving or declining
- 🚨 **Get Alerts**: Receive warnings about significant health degradation
- 📊 **Compare Projects**: Benchmark multiple repositories against each other
- 📋 **Generate Reports**: Beautiful terminal, JSON, Markdown, and HTML reports

**Inspired by**: The need for continuous code quality monitoring without complex CI/CD integrations.

## ✨ Core Features

- 🔍 **Comprehensive Health Metrics**
  - Code complexity analysis
  - Documentation coverage
  - Git activity tracking
  - Security vulnerability detection
  - Dependency health checks

- 📈 **Trend Analysis**
  - Historical data tracking with SQLite storage
  - Linear regression-based trend detection
  - Score prediction for next week

- 🚨 **Smart Alerts**
  - Configurable alert thresholds
  - Critical issue detection
  - Degradation pattern recognition

- 📊 **Multi-Format Reports**
  - **Terminal**: Beautiful colored output
  - **JSON**: Machine-readable format
  - **Markdown**: Documentation-friendly
  - **HTML**: Interactive charts with Chart.js

- 🎯 **Zero Dependencies**
  - Pure Python 3.8+ implementation
  - No external packages required
  - SQLite built-in for data storage

## 🚀 Quick Start

### Requirements

- Python 3.8 or higher
- Git (optional, for Git metrics)

### Installation

```bash
# Clone the repository
git clone https://github.com/gitstq/healthtrend.git
cd healthtrend

# Install
pip install -e .

# Or use directly
python -m healthtrend --help
```

### Basic Usage

```bash
# Add a project to track
healthtrend add myproject /path/to/repo

# Perform a health check
healthtrend track myproject

# Generate a trend report
healthtrend report myproject

# List all tracked projects
healthtrend list

# Get alerts
healthtrend alerts myproject
```

## 📖 Detailed Usage Guide

### Adding Projects

```bash
# Add with default settings (daily schedule, 10% alert threshold)
healthtrend add myproject /path/to/repo

# Add with custom settings
healthtrend add myproject /path/to/repo --schedule weekly --threshold 15
```

### Tracking Health

```bash
# Track a specific project
healthtrend track myproject

# Track all projects
healthtrend track --all
```

### Generating Reports

```bash
# Terminal report (default)
healthtrend report myproject

# JSON format
healthtrend report myproject --format json

# Markdown format
healthtrend report myproject --format markdown --output report.md

# HTML report with charts
healthtrend report myproject --format html --output report.html

# Specify time period
healthtrend report myproject --days 90
```

### Comparing Projects

```bash
# Compare multiple projects
healthtrend compare project1 project2 project3

# Compare with custom time period
healthtrend compare project1 project2 --days 60
```

### Managing Data

```bash
# Export data
healthtrend export myproject --format json --output data.json

# Clean old data (older than 365 days)
healthtrend clean --days 365
```

## 💡 Design Philosophy

### Why HealthTrend?

Most code quality tools provide **snapshots** - a single point-in-time view. HealthTrend focuses on **trends over time**, answering questions like:

- "Is my codebase getting better or worse?"
- "When did the quality start declining?"
- "Which areas need immediate attention?"

### Architecture

```
healthtrend/
├── core.py          # Main orchestration engine
├── tracker.py       # Health check implementation
├── analyzer.py      # Trend analysis algorithms
├── reporter.py      # Multi-format report generation
├── storage.py       # SQLite data persistence
├── models.py        # Data models
└── cli.py           # Command-line interface
```

### Future Plans

- [ ] GitHub Actions integration
- [ ] Web dashboard
- [ ] Slack/Discord notifications
- [ ] More language support (JavaScript, Go, Rust)
- [ ] Custom metric plugins

## 📦 Deployment

### Local Installation

```bash
pip install -e .
```

### Docker (Coming Soon)

```bash
docker run -v /path/to/repos:/repos gitstq/healthtrend track myproject
```

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'feat: Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

<a name="简体中文"></a>
# 🏥 HealthTrend

> **轻量级终端代码库健康度趋势追踪引擎**

一个零依赖的CLI工具，用于追踪代码库健康指标随时间的变化，识别退化模式，并生成精美的趋势报告。

## 🎉 项目介绍

HealthTrend 专为希望**长期监控代码库健康**的开发者设计。与一次性健康检查工具不同，HealthTrend **持续追踪**您的代码库健康状况，帮助您：

- 📈 **识别趋势**：了解代码库是在改善还是退化
- 🚨 **获取预警**：在健康度显著下降时收到警告
- 📊 **对比项目**：多个代码库之间的基准对比
- 📋 **生成报告**：精美的终端、JSON、Markdown 和 HTML 报告

**灵感来源**：无需复杂的 CI/CD 集成即可实现持续的代码质量监控需求。

## ✨ 核心特性

- 🔍 **全面的健康指标**
  - 代码复杂度分析
  - 文档覆盖率检查
  - Git 活跃度追踪
  - 安全漏洞检测
  - 依赖健康检查

- 📈 **趋势分析**
  - SQLite 存储的历史数据追踪
  - 基于线性回归的趋势检测
  - 下周分数预测

- 🚨 **智能预警**
  - 可配置的预警阈值
  - 关键问题检测
  - 退化模式识别

- 📊 **多格式报告**
  - **终端**：精美的彩色输出
  - **JSON**：机器可读格式
  - **Markdown**：文档友好格式
  - **HTML**：带 Chart.js 的交互式图表

- 🎯 **零依赖**
  - 纯 Python 3.8+ 实现
  - 无需外部依赖包
  - 内置 SQLite 数据存储

## 🚀 快速开始

### 环境要求

- Python 3.8 或更高版本
- Git（可选，用于 Git 指标）

### 安装

```bash
# 克隆仓库
git clone https://github.com/gitstq/healthtrend.git
cd healthtrend

# 安装
pip install -e .

# 或直接使用
python -m healthtrend --help
```

### 基本用法

```bash
# 添加要追踪的项目
healthtrend add myproject /path/to/repo

# 执行健康检查
healthtrend track myproject

# 生成趋势报告
healthtrend report myproject

# 列出所有追踪的项目
healthtrend list

# 获取预警
healthtrend alerts myproject
```

## 📖 详细使用指南

### 添加项目

```bash
# 使用默认设置添加（每日检查，10% 预警阈值）
healthtrend add myproject /path/to/repo

# 使用自定义设置添加
healthtrend add myproject /path/to/repo --schedule weekly --threshold 15
```

### 追踪健康度

```bash
# 追踪特定项目
healthtrend track myproject

# 追踪所有项目
healthtrend track --all
```

### 生成报告

```bash
# 终端报告（默认）
healthtrend report myproject

# JSON 格式
healthtrend report myproject --format json

# Markdown 格式
healthtrend report myproject --format markdown --output report.md

# 带 charts 的 HTML 报告
healthtrend report myproject --format html --output report.html

# 指定时间范围
healthtrend report myproject --days 90
```

### 对比项目

```bash
# 对比多个项目
healthtrend compare project1 project2 project3

# 使用自定义时间范围对比
healthtrend compare project1 project2 --days 60
```

### 数据管理

```bash
# 导出数据
healthtrend export myproject --format json --output data.json

# 清理旧数据（超过365天）
healthtrend clean --days 365
```

## 💡 设计思路

### 为什么选择 HealthTrend？

大多数代码质量工具提供的是**快照**——单一时间点的视图。HealthTrend 专注于**时间趋势**，回答以下问题：

- "我的代码库是在变好还是变差？"
- "质量是从什么时候开始下降的？"
- "哪些领域需要立即关注？"

### 架构设计

```
healthtrend/
├── core.py          # 主编排引擎
├── tracker.py       # 健康检查实现
├── analyzer.py      # 趋势分析算法
├── reporter.py      # 多格式报告生成
├── storage.py       # SQLite 数据持久化
├── models.py        # 数据模型
└── cli.py           # 命令行界面
```

### 迭代规划

- [ ] GitHub Actions 集成
- [ ] Web 仪表盘
- [ ] Slack/Discord 通知
- [ ] 更多语言支持（JavaScript、Go、Rust）
- [ ] 自定义指标插件

## 📦 部署指南

### 本地安装

```bash
pip install -e .
```

### Docker（即将推出）

```bash
docker run -v /path/to/repos:/repos gitstq/healthtrend track myproject
```

## 🤝 贡献指南

欢迎贡献代码！请随时提交 Pull Request。

1. Fork 本仓库
2. 创建功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'feat: Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 打开 Pull Request

## 📄 开源协议

本项目采用 MIT 协议开源 - 详情请查看 [LICENSE](LICENSE) 文件。

---

<a name="繁體中文"></a>
# 🏥 HealthTrend

> **輕量級終端程式庫健康度趨勢追蹤引擎**

一個零依賴的 CLI 工具，用於追蹤程式庫健康指標隨時間的變化，識別退化模式，並產生精美的趨勢報告。

## 🎉 專案介紹

HealthTrend 專為希望**長期監控程式庫健康**的開發者設計。與一次性健康檢查工具不同，HealthTrend **持續追蹤**您的程式庫健康狀況，幫助您：

- 📈 **識別趨勢**：了解程式庫是在改善還是退化
- 🚨 **獲取預警**：在健康度顯著下降時收到警告
- 📊 **對比專案**：多個程式庫之間的基準對比
- 📋 **產生報告**：精美的終端、JSON、Markdown 和 HTML 報告

**靈感來源**：無需複雜的 CI/CD 整合即可實現持續的程式碼品質監控需求。

## ✨ 核心特性

- 🔍 **全面的健康指標**
  - 程式碼複雜度分析
  - 文件覆蓋率檢查
  - Git 活躍度追蹤
  - 安全漏洞檢測
  - 依賴健康檢查

- 📈 **趨勢分析**
  - SQLite 儲存的歷史資料追蹤
  - 基於線性回歸的趨勢檢測
  - 下週分數預測

- 🚨 **智慧預警**
  - 可配置的預警閾值
  - 關鍵問題檢測
  - 退化模式識別

- 📊 **多格式報告**
  - **終端**：精美的彩色輸出
  - **JSON**：機器可讀格式
  - **Markdown**：文件友善格式
  - **HTML**：帶 Chart.js 的互動式圖表

- 🎯 **零依賴**
  - 純 Python 3.8+ 實現
  - 無需外部依賴套件
  - 內建 SQLite 資料儲存

## 🚀 快速開始

### 環境要求

- Python 3.8 或更高版本
- Git（可選，用於 Git 指標）

### 安裝

```bash
# 複製儲存庫
git clone https://github.com/gitstq/healthtrend.git
cd healthtrend

# 安裝
pip install -e .

# 或直接使用
python -m healthtrend --help
```

### 基本用法

```bash
# 新增要追蹤的專案
healthtrend add myproject /path/to/repo

# 執行健康檢查
healthtrend track myproject

# 產生趨勢報告
healthtrend report myproject

# 列出所有追蹤的專案
healthtrend list

# 獲取預警
healthtrend alerts myproject
```

## 📖 詳細使用指南

### 新增專案

```bash
# 使用預設設定新增（每日檢查，10% 預警閾值）
healthtrend add myproject /path/to/repo

# 使用自訂設定新增
healthtrend add myproject /path/to/repo --schedule weekly --threshold 15
```

### 追蹤健康度

```bash
# 追蹤特定專案
healthtrend track myproject

# 追蹤所有專案
healthtrend track --all
```

### 產生報告

```bash
# 終端報告（預設）
healthtrend report myproject

# JSON 格式
healthtrend report myproject --format json

# Markdown 格式
healthtrend report myproject --format markdown --output report.md

# 帶圖表的 HTML 報告
healthtrend report myproject --format html --output report.html

# 指定時間範圍
healthtrend report myproject --days 90
```

### 對比專案

```bash
# 對比多個專案
healthtrend compare project1 project2 project3

# 使用自訂時間範圍對比
healthtrend compare project1 project2 --days 60
```

### 資料管理

```bash
# 匯出資料
healthtrend export myproject --format json --output data.json

# 清理舊資料（超過365天）
healthtrend clean --days 365
```

## 💡 設計思路

### 為什麼選擇 HealthTrend？

大多數程式碼品質工具提供的是**快照**——單一時間點的視圖。HealthTrend 專注於**時間趨勢**，回答以下問題：

- "我的程式庫是在變好還是變差？"
- "品質是從什麼時候開始下降的？"
- "哪些領域需要立即關注？"

### 架構設計

```
healthtrend/
├── core.py          # 主編排引擎
├── tracker.py       # 健康檢查實現
├── analyzer.py      # 趨勢分析演算法
├── reporter.py      # 多格式報告產生
├── storage.py       # SQLite 資料持久化
├── models.py        # 資料模型
└── cli.py           # 命令列介面
```

### 迭代規劃

- [ ] GitHub Actions 整合
- [ ] Web 儀表板
- [ ] Slack/Discord 通知
- [ ] 更多語言支援（JavaScript、Go、Rust）
- [ ] 自訂指標外掛

## 📦 部署指南

### 本地安裝

```bash
pip install -e .
```

### Docker（即將推出）

```bash
docker run -v /path/to/repos:/repos gitstq/healthtrend track myproject
```

## 🤝 貢獻指南

歡迎貢獻程式碼！請隨時提交 Pull Request。

1. Fork 本儲存庫
2. 建立功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交變更 (`git commit -m 'feat: Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 開啟 Pull Request

## 📄 開源協議

本專案採用 MIT 協議開源 - 詳情請查看 [LICENSE](LICENSE) 檔案。

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/gitstq">gitstq</a>
</p>
