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
- **代码质量** — 评估复杂度、命名规范、文档覆盖率
- **多语言支持** — Python、JavaScript/TypeScript、Go、Java、Rust、Ruby
- **修复建议** — 生成可直接采纳的修复 Diff，按严重等级排列

## 系统架构

```
┌─────────────┐     ┌──────────────┐     ┌─────────────────────┐     ┌──────────────┐
│   用户输入    │────▶│  FastAPI 后端  │────▶│   CodeReviewAgent   │────▶│  审查报告输出  │
│  (代码/Diff) │     │  (main.py)   │     │                     │     │  (JSON/MD)   │
└─────────────┘     └──────────────┘     │  ┌───────────────┐  │     └──────────────┘
                                          │  │ 模式匹配分析    │  │
                                          │  │ - 安全模式检测  │  │
                                          │  │ - 性能模式检测  │  │
                                          │  └───────────────┘  │
                                          │         │            │
                                          │         ▼            │
                                          │  ┌───────────────┐  │
                                          │  │ LLM 深度审查   │◀─┼──── Tool Calling
                                          │  │ - 语言类型检测  │  │     (语言检测→策略路由→结果验证)
                                          │  │ - 语义级分析    │  │
                                          │  └───────────────┘  │
                                          └─────────────────────┘
```

## 界面预览

> 工作流程图截图保存在 [`demos/images/`](../demos/images/orbit-code-review.png)

| 区域 | 说明 |
|------|------|
| **输入区** | 文件名输入框 + 代码输入区（支持代码高亮），支持标准/流式审查模式切换 |
| **审查结果** | 模型名称、Token 消耗、发现数量统计，按严重等级 (Critical → Info) 排列 |
| **每条发现** | 文件名、行号、描述、修复建议、可直接采纳的修复 Diff |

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
│   ├── main.py              # FastAPI 入口
│   ├── client.py            # MiMo API 客户端（支持 Mock 模式）
│   ├── agent.py             # 核心 Agent（模式匹配 + LLM 双引擎）
│   ├── parsers/             # Diff 解析器
│   ├── analyzers/           # 安全/性能/质量分析器
│   ├── prompts/             # Prompt 模板
│   ├── formatters/          # Markdown 报告生成
│   └── models.py            # Pydantic 数据模型
├── web/                     # Next.js 前端
├── tests/                   # 单元测试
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
