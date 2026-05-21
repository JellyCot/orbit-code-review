# orbit-code-review

[![Python 3.11+](https://img.shields.io/badge/Python-3.11+-blue?logo=python&logoColor=white)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Framework](https://img.shields.io/badge/Framework-OpenClaw-purple)](#)
[![API](https://img.shields.io/badge/API-MiMo_OpenAI Compatible-red)](#)

> 基于 OpenClaw 的智能代码审查 Agent — 自动检测安全漏洞、性能问题和代码质量缺陷

## 目录

- [核心功能](#核心功能)
- [系统架构](#系统架构)
- [界面预览](#界面预览)
- [快速启动](#快速启动)
- [API 端点](#api-端点)
- [环境变量](#环境变量)
- [项目结构](#项目结构)
- [技术栈](#技术栈)
- [贡献指南](#贡献指南)
- [License](#license)

## 核心功能

- **安全审查** — 检测 SQL 注入、XSS、硬编码密钥、不安全反序列化等 OWASP Top 10 漏洞
- **性能分析** — 识别 O(n²) 嵌套循环、N+1 数据库查询、内存泄漏等反模式
- **代码质量** — 评估圈复杂度、命名规范、SOLID 原则、文档覆盖率、代码重复
- **多语言支持** — Python、JavaScript/TypeScript、Go、Java、Rust、Ruby
- **修复建议** — 生成可直接采纳的修复 Diff，按严重等级排列
- **Diff 感知** — 支持输入 Git Diff 格式，自动解析变更行并针对性分析
- **智能提示路由** — 根据代码内容自动选择最合适的审查 Prompt（安全/性能/质量）

## 系统架构

系统采用**双引擎架构**：模式匹配引擎负责快速静态扫描，LLM 引擎负责语义级深度分析。

```
                           ┌──────────────────────────────────────────────────┐
                           │              CodeReviewAgent                     │
                           │                                                  │
┌──────────┐  ┌─────────┐  │  ┌───────────────────┐                          │
│ 用户输入  │─▶│ FastAPI │─▶│  │  Diff Parser      │  解析 Git Diff 格式     │
│ 代码/Diff │  │ 后端    │  │  │  (parsers/)       │  提取变更行 & 文件信息  │
└──────────┘  └─────────┘  │  └────────┬──────────┘                          │
                           │           │                                      │
                           │           ▼                                      │
                           │  ┌─────────────────────────────────────────┐    │
                           │  │     双引擎分析流水线                      │    │
                           │  │                                         │    │
                           │  │  ┌─────────────────┐ ┌──────────────┐  │    │
                           │  │  │ 引擎一：模式匹配  │ │ 引擎二：LLM  │  │    │
                           │  │  │  (静态分析)      │ │  (语义分析)  │  │    │
                           │  │  │                 │ │              │  │    │
                           │  │  │ ┌─────────────┐ │ │ ┌──────────┐│  │    │
                           │  │  │ │Security     │ │ │ │Prompt    ││  │    │
                           │  │  │ │Analyzer     │ │ │ │Router    ││  │    │
                           │  │  │ ├─────────────┤ │ │ │          ││  │    │
                           │  │  │ │Performance  │ │ │ │ 安全Prompt ││  │    │
                           │  │  │ │Analyzer     │ │ │ │ 性能Prompt ││  │    │
                           │  │  │ ├─────────────┤ │ │ │ 质量Prompt ││  │    │
                           │  │  │ │Quality      │ │ │ │ 通用Prompt ││  │    │
                           │  │  │ │Analyzer     │ │ │ └─────┬────┘│  │    │
                           │  │  │ └─────────────┘ │ │       ▼     │  │    │
                           │  │  │                 │ │ Structured   │  │    │
                           │  │  │ 快速 · 无 API    │ │ Output      │  │    │
                           │  │  │ 调用 · 正则匹配  │ │              │  │    │
                           │  │  └────────┬────────┘ └──────┬──────┘  │    │
                           │  │           │                  │         │    │
                           │  │           └────────┬─────────┘         │    │
                           │  │                    ▼                   │    │
                           │  │           ┌──────────────┐            │    │
                           │  │           │ 结果合并 & 排序│            │    │
                           │  │           │ 去重 · 严重性  │            │    │
                           │  │           └───────┬──────┘            │    │
                           │  └───────────────────┼──────────────────┘    │
                           │                      ▼                       │
                           │              ┌──────────────┐                │
                           │              │ Markdown 报告 │                │
                           │              │ (formatters/) │                │
                           │              └───────┬──────┘                │
                           └──────────────────────┼───────────────────────┘
                                                  ▼
                                        ┌──────────────────┐
                                        │  审查报告输出      │
                                        │  JSON / Markdown  │
                                        └──────────────────┘
```

### Prompt 路由策略

Agent 根据文件名和代码内容自动匹配最合适的系统 Prompt：

| 关键词 | 路由目标 | 说明 |
|--------|----------|------|
| `sql`, `auth`, `password`, `token`, `secret`, `eval`, `exec` | `SECURITY_PROMPT` | 安全专家角色，聚焦 OWASP Top 10 |
| `loop`, `query`, `cache`, `async`, `await`, `performance` | `PERFORMANCE_PROMPT` | 性能工程专家角色，聚焦算法与资源 |
| `class`, `function`, `def`, `complex`, `refactor` | `QUALITY_PROMPT` | 代码质量专家角色，聚焦可维护性 |
| 其他 | `SYSTEM_PROMPT` | 通用高级审查者角色 |

## 界面预览

> 工作流程图截图保存在 [`demos/images/`](../demos/images/orbit-code-review.png)

| 区域 | 说明 |
|------|------|
| **输入区** | 文件名输入框 + 代码输入区（支持行号显示与代码高亮），支持标准/流式审查模式切换 |
| **审查结果** | 模型名称、Token 消耗、发现数量统计，按严重等级 (Critical → Info) 排列 |
| **每条发现** | 文件名、行号、描述、修复建议、可直接采纳的修复 Diff |
| **交互增强** | 结果卡片支持折叠/展开，可按严重等级筛选过滤 |

## 快速启动

### 环境要求

- Python 3.11+
- Node.js 18+
- npm 9+

### 后端

```bash
cd orbit-code-review
pip install -e .
cp .env.example .env   # 填写 MIMO_API_KEY（留空则使用 Mock 模式）
uvicorn src.code_review.main:app --reload
```

### 前端

```bash
cd orbit-code-review/web
npm install
npm run dev
```

访问 <http://localhost:3001>

## API 端点

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/review` | 标准代码审查 |
| POST | `/api/review/stream` | 流式代码审查（SSE） |
| GET | `/api/stats` | Token 消耗统计 |
| GET | `/health` | 健康检查 |

## 环境变量

```bash
# .env
MIMO_API_KEY=your-api-key       # 留空则使用 Mock 模式
MIMO_BASE_URL=https://api.xiaomimimo.com/v1
MIMO_MODEL=mimo-v2.5-pro
```

## 项目结构

```
orbit-code-review/
├── src/code_review/
│   ├── __init__.py            # 包导出（Agent、Models、Client）
│   ├── main.py                # FastAPI 入口
│   ├── client.py              # MiMo API 客户端（支持 Mock 模式）
│   ├── agent.py               # 核心 Agent（双引擎 + Diff 解析 + Prompt 路由）
│   ├── models.py              # Pydantic 数据模型
│   ├── parsers/
│   │   └── diff_parser.py     # Git Diff 解析器（提取变更行 & 文件信息）
│   ├── analyzers/
│   │   ├── __init__.py        # 分析器统一导出
│   │   ├── security.py        # 安全漏洞模式匹配
│   │   ├── performance.py     # 性能反模式检测
│   │   └── quality.py         # 代码质量检测（复杂度/命名/SOLID）
│   ├── prompts/
│   │   └── system.py          # 系统 Prompt 模板（含 4 种角色）
│   └── formatters/
│       └── markdown.py        # Markdown 报告生成
├── web/                       # Next.js 前端
│   └── src/components/
│       ├── CodeInput.tsx      # 代码输入组件（行号 + 高亮）
│       └── ReviewResults.tsx  # 结果展示组件（折叠/展开 + 严重性筛选）
├── tests/
│   ├── test_agent.py          # Agent 核心逻辑测试
│   ├── test_diff_parser.py    # Diff 解析器测试
│   └── test_quality.py        # 代码质量分析器测试
├── pyproject.toml
├── .env.example
└── LICENSE
```

## 技术栈

| 层级 | 技术 |
|------|------|
| **后端** | Python 3.11+、FastAPI、httpx、Pydantic v2 |
| **前端** | Next.js 15、React 19、TypeScript |
| **AI** | MiMo API（OpenAI 兼容协议）、Tool Calling、Structured Output |

## 贡献指南

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'feat: add amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 创建 Pull Request

## License

[MIT](LICENSE)
