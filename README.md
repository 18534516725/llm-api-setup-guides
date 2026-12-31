<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=gradient&customColorList=6,11,20&height=200&section=header&text=LLM%20API%20Setup%20Guides&fontSize=48&fontColor=fff&animation=fadeIn&fontAlignY=32&desc=%E4%B8%80%E6%8A%8A%20Key%EF%BC%8C%E7%8E%A9%E8%BD%AC%E6%89%80%E6%9C%89%20AI%20%E5%B7%A5%E5%85%B7&descSize=18&descAlignY=55" alt="LLM API Setup Guides" width="100%"/>

<img src="https://readme-typing-svg.demolab.com?font=Fira+Code&size=22&duration=3000&pause=800&color=36BCF7&center=true&vCenter=true&width=760&lines=220+%E7%AF%87%E4%B8%AD%E6%96%87+AI+%E5%B7%A5%E5%85%B7%E4%BF%9D%E5%A7%86%E7%BA%A7%E6%8E%A5%E5%85%A5%E6%95%99%E7%A8%8B;%E5%AE%A2%E6%88%B7%E7%AB%AF+%2F+%E7%BC%96%E7%A8%8B%E4%BB%A3%E7%90%86+%2F+%E6%9C%AC%E5%9C%B0%E6%A8%A1%E5%9E%8B+%2F+RAG;%E6%8C%81%E7%BB%AD%E6%A0%B8%E5%AF%B9%E5%AE%98%E6%96%B9%E6%96%87%E6%A1%A3%EF%BC%8C%E6%AC%A2%E8%BF%8E+Star+⭐" alt="Typing SVG" />

<br/>

[![GitHub stars](https://img.shields.io/github/stars/18534516725/llm-api-setup-guides?style=for-the-badge&logo=github&color=FFD700)](https://github.com/18534516725/llm-api-setup-guides)
[![Last commit](https://img.shields.io/github/last-commit/18534516725/llm-api-setup-guides?style=for-the-badge&color=32CD32)](https://github.com/18534516725/llm-api-setup-guides/commits)
[![License](https://img.shields.io/badge/License-MIT-blue.svg?style=for-the-badge)](./LICENSE)
[![PRs Welcome](https://img.shields.io/badge/PRs-Welcome-brightgreen.svg?style=for-the-badge)](https://github.com/18534516725/llm-api-setup-guides/pulls)

<br/>

[🌐 在线文档站](https://docs.nexotoken.net/) &nbsp;·&nbsp; [📖 教程目录](#-教程目录) &nbsp;·&nbsp; [🔑 快速开始](#quick-start) &nbsp;·&nbsp; [❓ 常见问题](#-常见问题所有工具通用) &nbsp;·&nbsp; [💬 交流群](#-交流与反馈)

</div>

---

# AI API 中转站与自定义 API 接入教程

<div align="center">

## 教程配套 API

本仓库适用于任何符合对应协议的 API。还没有测试 Key 时，可以使用 NexoToken 完成教程中的配置与验证。

[![获取配套 API Key](https://img.shields.io/badge/%E8%8E%B7%E5%8F%96%E9%85%8D%E5%A5%97_API_Key-%E6%9F%A5%E7%9C%8B%E6%8E%A5%E5%85%A5%E4%BF%A1%E6%81%AF-6C5CE7?style=for-the-badge)](https://www.nexotoken.net/?ref=github)

</div>

---

## 💡 这个仓库解决什么问题

你是否遇到过:

- 🤔 下载了 Cherry Studio / Chatbox,打开一脸懵,不知道 API Key 往哪填
- 😤 网上教程零散过时,照着配完一堆 401 / 404 报错
- 💸 想用 Claude / GPT 写代码,却卡在海外信用卡和网络环境上
- 🔀 每个工具配置方式都不一样,换个客户端就要重新摸索一遍

**本仓库把主流 AI 工具的接入方式全部整理成统一格式的详细教程**:
每篇都包含安装、配置、首次验证、安全提醒和常见报错排查,持续更新。

> ✅ 教程全部按公开标准协议编写,覆盖 OpenAI Chat Completions、OpenAI Responses 和 Anthropic Messages。使用前请确认服务支持对应工具所需的协议,再替换 Base URL、Key 和模型 ID。

## 🔎 按问题直达

每个高频问题只由一篇主教程负责，减少重复内容，也方便搜索引擎识别页面主题。

| 你正在搜索的问题 | 直接查看 |
|---|---|
| API 中转站是什么、怎么用、怎么选 | [完整选择与使用指南](./guides/basics/api-relay-guide.md) |
| API Base URL 是什么、该填哪一段 | [API 接入基础](./guides/basics/api-basics.md) |
| Codex API Key 配置、Base URL 与 `config.toml` 怎么写 | [Codex CLI 教程](./guides/coding-tools/codex-cli.md) |
| Claude Code API Key 配置和连接失败排查 | [Claude Code 教程](./guides/coding-tools/claude-code.md) |
| Cursor API Key 与 Override Base URL 怎么设置 | [Cursor 教程](./guides/coding-tools/cursor.md) |
| Cherry Studio API 地址和密钥填在哪里 | [Cherry Studio 教程](./guides/chat-clients/cherry-studio.md) |
| 401、404、429、5xx 或流式响应异常 | [通用排错手册](./guides/basics/troubleshooting.md) |

## 常见搜索问题 FAQ

### 中转 API 和官方 API 有什么区别？

两者可能使用相同的公开协议，但服务主体、模型范围、计费、数据处理和可用能力不同。先用最小请求验证协议，再核对价格、安全政策和退出方案。

### OpenAI-compatible 是否代表所有功能都兼容？

不代表。Chat Completions 成功不等于 Responses、工具调用、图片输入或 Embedding 都可用，应按目标工具逐项测试。

### 为什么填了 Key 仍然报 401 或 404？

401 通常与认证有关；404 更常见于 Base URL 路径、接口协议或模型 ID 不匹配。不要反复更换 Key，先按状态码逐项定位。

---

## 2026 年 11 月更新：10 篇 Agent 与前沿技术教程

分别标明成熟度、官方来源与验证范围，不将研究原型、Beta 或草案当作普遍可用的稳定能力。

| 教程 | 内容 |
|---|---|
| [DeepSeek SuperAgent 中文教程：安装、GitHub 接单与安全验收](./guides/coding-tools/deepseek-superagent.md) | 从 DSH Bundle 安装到 GitHub Issue 接单，说明 dsh-superagent 的账号隔离、授权名单、工作目录、状态检查和研究原型边界。 |
| [OpenViking 中文教程：上下文数据库、长期记忆与 CLI 入门](./guides/developer-integration/openviking.md) | 通过官方安装向导和 ov CLI 完成资源导入、异步任务检查、目录浏览与检索，理解 L0/L1/L2 以及用户隔离边界。 |
| [PageIndex 中文教程：无向量 RAG、本地 PDF 索引与证据验证](./guides/self-hosted/pageindex.md) | 使用 PageIndexClient 完成本地 PDF 索引和问答，区分树检索、向量 RAG、云端视觉解析及引用验证，提供成本与排错清单。 |
| [Hermes Agent 中文教程：安装、自定义模型、长期记忆与安全配置](./guides/self-hosted/hermes-agent.md) | 从 Hermes CLI 安装到模型和工具配置，完成只读任务、跨会话记忆验证，并说明 Skills、消息网关、定时任务和权限风险。 |
| [DeerFlow 中文教程：Docker 部署、模型配置、沙箱与多 Agent 验收](./guides/self-hosted/deerflow.md) | 使用当前 DeerFlow 安装向导完成 Docker 启动，逐层验证模型、文件、沙箱和子任务，说明开发模式、工具审批与公网部署风险。 |
| [AG-UI 1.0 中文教程：Agent 事件流、工具进度与前端接入](./guides/developer-integration/ag-ui.md) | 理解 AG-UI 与 MCP、A2A 的分工，用无模型费用的事件示例检查文本流、工具调用、状态和结束语义，再接入真实后端。 |
| [WebMCP 中文教程：给网页注册 AI 工具与渐进增强](./guides/developer-integration/webmcp.md) | 用一个完整只读 HTML 示例理解 document.modelContext.registerTool，区分 WebMCP、后端 MCP、浏览器自动化与搜索收录，并提供安全检查。 |
| [MCP 2026 年 11 月更新：Events、Skills 与文件传输怎么跟进](./guides/basics/mcp-extensions-2026-11.md) | 区分 MCP 核心规范、Beta 扩展和草案，说明 Events、Skills over MCP 与文件传输的落地条件、兼容性检查和安全验收。 |
| [GEPA 中文教程：用评测反馈优化 Prompt 与 Agent](./guides/developer-integration/gepa.md) | 用隔离环境和小数据集学习 GEPA 的反思优化，区分任务模型、反思模型、评测预算和测试集，并说明默认评分器的局限。 |
| [Agent Lightning v1 中文教程：Agent 强化学习、Calc-X 与 Score Centering](./guides/developer-integration/agent-lightning.md) | 理解 Agent Lightning v1 的 Trainer、Gateway 和 Controller，按官方 Calc-X 路线准备 GPU 环境，并区分稳定文档与最新训练示例。 |

## 2026 年 10 月更新：18 篇工具与实战教程

从热门项目的安装入手，再完成一次可以核对的操作。下列文章分别标明版本与官方来源；选型指南提供测试方法，未使用虚构的速度、准确率或搜索量排行。

| 教程 | 主要内容 |
|---|---|
| [REA：逆向分析](./guides/coding-tools/rea.md) | 安装、MCP、静态分析与证据 |
| [Superpowers：开发工作流](./guides/coding-tools/superpowers.md) | 安装、设计、实现与验证 |
| [agent-browser：网页操作](./guides/coding-tools/agent-browser.md) | 快照、定位、截图和会话 |
| [Repomix：代码上下文](./guides/coding-tools/repomix.md) | 筛选、Token、打包与脱敏 |
| [Context7：版本文档](./guides/coding-tools/context7.md) | CLI / Skills、MCP 与库版本 |
| [FastMCP 4](./guides/developer-integration/fastmcp.md) | 工具开发、Client 与 HTTP |
| [Deep Agents](./guides/developer-integration/deepagents.md) | 规划、文件、委派与上下文 |
| [Agno 与 AgentOS](./guides/developer-integration/agno.md) | 只读工具、Session 与服务 |
| [Mem0 长期记忆](./guides/developer-integration/mem0.md) | 新增、检索、删除与隔离 |
| [E2B 代码沙箱](./guides/developer-integration/e2b.md) | 执行、文件、模板与清理 |
| [LightRAG](./guides/self-hosted/lightrag.md) | 模型、图谱、索引与查询 |
| [MinerU 4](./guides/document-processing/mineru.md) | PDF、OCR 与文档库 |
| [Docling](./guides/document-processing/docling.md) | 统一结构、解析与 Markdown |
| [MarkItDown](./guides/document-processing/markitdown.md) | Office、PDF 与格式转换 |
| [PDF 解析工具选型](./guides/document-processing/pdf-parser-comparison.md) | MinerU / Docling / MarkItDown |
| [Firecrawl](./guides/data-collection/firecrawl.md) | v2 API、Scrape 与 Crawl |
| [Crawl4AI](./guides/data-collection/crawl4ai.md) | 本地浏览器采集与正文清洗 |
| [网页采集与交互选型](./guides/data-collection/crawler-comparison.md) | Firecrawl / Crawl4AI / Browser Use |

## 📖 教程目录

> 当前共 **220 篇中文文档，覆盖 112 款工具、协议、平台与开发框架**。不知道选哪个？先打开支持站内搜索的 **[在线中文文档站](https://docs.nexotoken.net/)**，或查看 **[GitHub 教程总目录](./guides/教程总目录.md)** 和 **[兼容性总表](./guides/basics/compatibility-matrix.md)**。

### 2026 年 12 月 31 日更新

- [MiniCPM-o 5.5 实时音频一秒单元的字节数与帧数检查](./guides/local-models/minicpm-realtime-unit.md)
- [OpenAI Python SDK 3.77.0 中 Models 页 next_page_info() 返回 None 的排查](./guides/basics/models-cursor-pagination.md)
- [Codex 多图请求过大但上下文仍有余量的离线估算与排查](./guides/coding-tools/codex-image-payload-size.md)

### 2026 年 12 月 30 日更新

- [LiteLLM 流式工具名只剩后半截？按两层 index 还原调用](./guides/self-hosted/litellm-stream-tool-name.md)
- [MAGI-2 模型下载完整了吗？用索引检查 41 个权重分片](./guides/local-models/magi2-shard-index.md)
- [OpenClaw 缓存写入量一样，为什么费用估算会差一倍？](./guides/self-hosted/openclaw-cache-write-ttl.md)

### 2026 年 12 月 29 日更新

- [LangChain 消息还原后 usage_metadata 变成 None？对照 1.9.7 和 1.9.8](./guides/developer-integration/langchain-message-usage.md)
- [Dory2.0 从四轮改成一轮，为什么要一起检查 draft_loops？](./guides/local-models/dory2-loop-draft.md)
- [Codex 长对话压缩时报 404，怎样区分路径错误和历史项缺失？](./guides/coding-tools/codex-compaction-404.md)

### 2026 年 12 月 28 日更新

- [TinyASR 中文语音包下载后校验失败？先分清运行包和训练权重](./guides/local-models/tinyasr-zh-runtime.md)
- [Codex CLI 的 --effort 怎么用？分别检查 exec 和 review](./guides/coding-tools/codex-cli-effort.md)
- [缓存命中率从 90% 提到 95%，Agent 成本能减半吗？](./guides/basics/cache-hit-task-cost.md)

### 2026 年 12 月 27 日更新

- [Horizon 2.0 的 RSS 分错栏目，怎样设置 profile 和回退顺序？](./guides/automation-platforms/horizon-profile-routing.md)
- [Hy4.1-flash 的 no_think 没生效？检查参数层级和工具重试分支](./guides/local-models/hy41-flash-no-think.md)
- [vLLM 首字延迟怎么查？复算 TTFT 的 P99，避免混用秒和毫秒](./guides/local-models/vllm-ttft-percentiles.md)

### 2026 年 12 月 26 日更新

- [Open Code Review 的 max_retries 设为 1，为什么一次评审能发出四次请求？](./guides/coding-tools/open-code-review-max-retries.md)
- [GLM-5.4 转换后只剩一个 EOS ID？用 Python 核对三处停止标记](./guides/local-models/glm54-eos-token-audit.md)
- [Claude API 返回 HTTP 200 后仍报错，怎样判断流式响应是否完整？](./guides/basics/claude-api-error-stage.md)

### 2026 年 12 月 25 日更新

- [Codex CLI 0.180.0：TUI 实时追踪长时间运行的 MCP 工具调用](./guides/coding-tools/codex-mcp-task-progress.md)
- [LiteLLM /v1/responses 多步函数工具 Invalid signature in thinking block（v1.115.1 含修复）](./guides/self-hosted/litellm-responses-thinking.md)
- [NVIDIA Nemotron Labs Cascade 3 30B A3B 关闭思考仍出现 think 标签：只核验模板末尾](./guides/local-models/nemotron-cascade-thinking.md)

### 2026 年 12 月专题教程

- **AI 编程工具**（10 篇） · [项目指令、钩子和权限](./guides/coding-tools/codex-project-instructions.md)
- **开发集成**（10 篇） · [技能、协议与工作流](./guides/developer-integration/mcp-tool-output.md)
- **本地模型**（10 篇） · [本地推理](./guides/local-models/llama-server-template.md)
- **自托管与知识库**（10 篇） · [自托管服务](./guides/self-hosted/astrbot-docker-ollama.md)
- **文档解析**（5 篇） · [文档解析](./guides/document-processing/mineru-table-audit.md)
- **网页采集**（2 篇） · [网页采集](./guides/data-collection/crawl4ai-pruning.md)
- **API 测试**（3 篇） · [评测与观测](./guides/api-testing/structured-output-null.md)

[查看本批全部 50 篇教程](./guides/教程总目录.md)

### 💬 聊天客户端 `guides/chat-clients/`

| 工具 | 说明 | 难度 | 状态 |
|:---|:---|:---:|:---:|
| **[Cherry Studio](./guides/chat-clients/cherry-studio.md)** | 多模型桌面客户端，自定义供应商配置完整 | ⭐ | ✅ 已发布 |
| **[Chatbox](./guides/chat-clients/chatbox.md)** | 轻量、本地优先，适合第一次接 API | ⭐ | ✅ 已发布 |
| **[LobeChat](./guides/chat-clients/lobechat.md)** | Web / PWA / Docker，多服务商与扩展能力 | ⭐⭐ | ✅ 已发布 |
| **[NextChat](./guides/chat-clients/nextchat.md)** | 轻量 Web 客户端，适合快速私有部署 | ⭐⭐ | ✅ 已发布 |
| **[Jan 本地 AI 客户端](./guides/chat-clients/jan.md)** | 自定义端点、本地模型与远程兼容接口 | ⭐⭐ | ✅ 已发布 |
| **[Msty Studio AI 工作台](./guides/chat-clients/msty.md)** | 自带 Provider、多模型与知识管理 | ⭐⭐ | ✅ 已发布 |
| **[TypingMind 网页客户端](./guides/chat-clients/typingmind.md)** | 自定义完整 Endpoint 与 Web 配置 | ⭐⭐ | ✅ 已发布 |
| **[BoltAI macOS 客户端](./guides/chat-clients/boltai.md)** | 自定义 OpenAI-compatible Server | ⭐⭐ | ✅ 已发布 |
| **[ChatWise 桌面客户端](./guides/chat-clients/chatwise.md)** | OpenAI / Anthropic 兼容 Custom Provider | ⭐ | ✅ 已发布 |
| **[SillyTavern LLM 前端](./guides/chat-clients/sillytavern.md)** | 角色聊天与 Custom OpenAI-compatible Endpoint | ⭐⭐ | ✅ 已发布 |

### ⌨️ AI 编程工具 `guides/coding-tools/`

| 工具 | 说明 | 难度 | 状态 |
|:---|:---|:---:|:---:|
| **[Claude Code](./guides/coding-tools/claude-code.md)** | 终端编程代理，Anthropic Messages 兼容配置 | ⭐⭐ | ✅ 已发布 |
| **[Claude Code 进阶](./guides/coding-tools/claude-code-advanced.md)** | CLAUDE.md、Rules、Skills、Hooks 与 Subagents | ⭐⭐⭐ | ✅ 已发布 |
| **[Codex CLI](./guides/coding-tools/codex-cli.md)** | 终端编程代理，OpenAI Responses 协议 | ⭐⭐ | ✅ 已发布 |
| **[Qwen Code](./guides/coding-tools/qwen-code.md)** | OpenAI / Anthropic / Gemini 多 Provider 终端代理 | ⭐⭐ | ✅ 已发布 |
| **[Qoder CLI](./guides/coding-tools/qoder-cli.md)** | 内置模型、受控 Custom Models 与 MCP | ⭐⭐ | ✅ 已发布 |
| **[Gemini CLI](./guides/coding-tools/gemini-cli.md)** | Gemini 原生 API、自定义 Base URL 与安全配置 | ⭐⭐ | ✅ 已发布 |
| **[Google Antigravity](./guides/coding-tools/google-antigravity.md)** | Agent Manager、模型选择、MCP 与使用边界 | ⭐⭐ | ✅ 已发布 |
| **[VS Code / GitHub Copilot BYOK](./guides/coding-tools/github-copilot-byok.md)** | Custom Endpoint、三类协议与功能边界 | ⭐⭐ | ✅ 已发布 |
| **[Kiro](./guides/coding-tools/kiro.md)** | Specs、Steering、Hooks、MCP 与分阶段执行 | ⭐⭐ | ✅ 已发布 |
| **[TRAE IDE](./guides/coding-tools/trae.md)** | Custom Model、Base URL、Agent 验证与版本边界 | ⭐⭐ | ✅ 已发布 |
| **[Windsurf BYOK](./guides/coding-tools/windsurf.md)** | 官方 BYOK 范围、配置、安全与能力边界 | ⭐ | ✅ 已发布 |
| **[Cursor](./guides/coding-tools/cursor.md)** | BYOK、Override Base URL 与 Agent 限制说明 | ⭐⭐ | ✅ 已发布 |
| **[Cline](./guides/coding-tools/cline.md)** | VS Code 编程代理，OpenAI Compatible 接入 | ⭐⭐ | ✅ 已发布 |
| **[Roo Code（历史资料）](./guides/coding-tools/roo-code.md)** | 已停止运营；仅供存量用户迁移与排错 | — | ⚠️ 已停运 |
| **[Continue](./guides/coding-tools/continue.md)** | Chat、Agent、补全、Embedding 分角色配置 | ⭐⭐⭐ | ✅ 已发布 |
| **[CC Switch](./guides/coding-tools/cc-switch.md)** | Claude / Codex 等 CLI 配置管理与切换 | ⭐⭐ | ✅ 已发布 |
| **[Aider 终端编程助手](./guides/coding-tools/aider.md)** | Git 驱动的代码编辑与 Chat Completions | ⭐⭐ | ✅ 已发布 |
| **[OpenCode 终端编程代理](./guides/coding-tools/opencode.md)** | Chat Completions / Responses 分协议配置 | ⭐⭐⭐ | ✅ 已发布 |
| **[Crush 终端编程 Agent](./guides/coding-tools/crush.md)** | OpenAI / Anthropic 兼容 Provider 与工具验证 | ⭐⭐⭐ | ✅ 已发布 |
| **[OpenHands 软件工程 Agent](./guides/coding-tools/openhands.md)** | Local GUI、自定义模型、Docker 与 Base URL | ⭐⭐⭐ | ✅ 已发布 |
| **[AionUi 多 Agent 工作台](./guides/coding-tools/aionui.md)** | Custom 模型、工作区与外部 CLI 边界 | ⭐⭐ | ✅ 已发布 |
| **[Kilo Code 编程代理](./guides/coding-tools/kilo-code.md)** | VS Code、CLI 与自定义 Provider | ⭐⭐ | ✅ 已发布 |
| **[Zed 编辑器 AI 助手](./guides/coding-tools/zed.md)** | Agent、模型能力与协议切换 | ⭐⭐ | ✅ 已发布 |
| **[goose 开源编程代理](./guides/coding-tools/goose.md)** | 声明式 Provider 与完整聊天端点 | ⭐⭐⭐ | ✅ 已发布 |

### 🧠 本地模型 `guides/local-models/`

| 工具 | 说明 | 难度 | 状态 |
|:---|:---|:---:|:---:|
| **[Ollama](./guides/local-models/ollama.md)** | 本地模型、兼容 API、上下文与局域网安全 | ⭐⭐ | ✅ 已发布 |
| **[LM Studio](./guides/local-models/lm-studio.md)** | 图形化模型管理、API Server、认证与 JIT | ⭐⭐ | ✅ 已发布 |
| **[vLLM](./guides/local-models/vllm.md)** | GPU 推理、OpenAI 兼容接口、工具与安全 | ⭐⭐⭐ | ✅ 已发布 |
| **[Xinference](./guides/local-models/xinference.md)** | LLM、Embedding、Rerank 与统一管理 | ⭐⭐⭐ | ✅ 已发布 |
| **[llama.cpp / llama-server](./guides/local-models/llama-cpp-server.md)** | GGUF、本地兼容 API、工具、Embedding 与监控 | ⭐⭐⭐ | ✅ 已发布 |
| **[LocalAI](./guides/local-models/localai.md)** | 多后端、多模态、WebUI 与本地兼容 API | ⭐⭐⭐ | ✅ 已发布 |
| **[SGLang](./guides/local-models/sglang.md)** | GPU 高吞吐推理、Reasoning、工具与生产监控 | ⭐⭐⭐ | ✅ 已发布 |

### 🏠 自部署与知识库 `guides/self-hosted/`

| 工具 | 说明 | 难度 | 状态 |
|:---|:---|:---:|:---:|
| **[Open WebUI](./guides/self-hosted/open-webui.md)** | Docker 多用户聊天、连接与反向代理 | ⭐⭐⭐ | ✅ 已发布 |
| **[LibreChat](./guides/self-hosted/librechat.md)** | Custom Endpoints、YAML 与 Docker 部署 | ⭐⭐⭐ | ✅ 已发布 |
| **[AnythingLLM](./guides/self-hosted/anythingllm.md)** | 本地文档、工作区与 RAG 完整链路 | ⭐⭐ | ✅ 已发布 |
| **[Dify](./guides/self-hosted/dify.md)** | 模型插件、知识库、工作流与应用发布 | ⭐⭐⭐ | ✅ 已发布 |
| **[FastGPT](./guides/self-hosted/fastgpt.md)** | 模型渠道、Embedding、知识库与应用 API | ⭐⭐⭐ | ✅ 已发布 |
| **[RAGFlow 文档知识库](./guides/self-hosted/ragflow.md)** | 模型、数据集、检索与 Agent | ⭐⭐⭐ | ✅ 已发布 |
| **[MaxKB 企业知识库](./guides/self-hosted/maxkb.md)** | 模型、知识库、智能体与应用发布 | ⭐⭐⭐ | ✅ 已发布 |
| **[OpenClaw](./guides/self-hosted/openclaw.md)** | 自托管助手、Custom Provider、渠道与 Gateway | ⭐⭐⭐ | ✅ 已发布 |
| **[AstrBot](./guides/self-hosted/astrbot.md)** | 多平台机器人、模型 Provider 与插件 | ⭐⭐⭐ | ✅ 已发布 |
| **[LangBot](./guides/self-hosted/langbot.md)** | 机器人、Pipeline、知识库与 Rerank | ⭐⭐⭐ | ✅ 已发布 |
| **[LiteLLM Proxy](./guides/self-hosted/litellm-proxy.md)** | 统一模型网关、别名、认证、预算与回退 | ⭐⭐⭐ | ✅ 已发布 |

### 🔄 自动化与工作流 `guides/automation-platforms/`

| 工具 | 中文用途 | 难度 | 状态 |
|:---|:---|:---:|:---:|
| **[n8n 自动化工作流](./guides/automation-platforms/n8n.md)** | AI 节点、RAG、Webhook 与凭据管理 | ⭐⭐⭐ | ✅ 已发布 |
| **[Flowise 可视化 AI 编排](./guides/automation-platforms/flowise.md)** | Chatflow、Agentflow、RAG 与 API 发布 | ⭐⭐⭐ | ✅ 已发布 |
| **[Langflow 可视化工作流](./guides/automation-platforms/langflow.md)** | Flow、组件、RAG 与 Webhook | ⭐⭐⭐ | ✅ 已发布 |

### 🧩 效率工具 `guides/productivity-tools/`

| 工具 | 说明 | 难度 | 状态 |
|:---|:---|:---:|:---:|
| **[沉浸式翻译](./guides/productivity-tools/immersive-translate.md)** | 网页、PDF、字幕翻译与自定义 API | ⭐ | ✅ 已发布 |
| **[Pot 划词翻译](./guides/productivity-tools/pot.md)** | 全系统划词、截图 OCR 与 OpenAI 服务 | ⭐ | ✅ 已发布 |
| **[Obsidian Copilot 知识库助手](./guides/productivity-tools/obsidian-copilot.md)** | 自定义模型、Vault QA 与 CORS | ⭐⭐ | ✅ 已发布 |

### 🧑‍💻 SDK 与开发框架 `guides/developer-integration/`

| 文档 | 中文用途 | 难度 | 状态 |
|:---|:---|:---:|:---:|
| **[OpenAI Python / Node.js SDK](./guides/developer-integration/openai-sdk.md)** | Responses、Chat、流式、重试与错误处理 | ⭐⭐ | ✅ 已发布 |
| **[LangChain 开发框架](./guides/developer-integration/langchain.md)** | Python / TypeScript、Tool Calling 与 Embedding | ⭐⭐⭐ | ✅ 已发布 |
| **[LlamaIndex RAG 框架](./guides/developer-integration/llamaindex.md)** | OpenAILike、向量索引与来源验证 | ⭐⭐⭐ | ✅ 已发布 |
| **[Vercel AI SDK](./guides/developer-integration/vercel-ai-sdk.md)** | Next.js 流式聊天、工具调用与 Provider | ⭐⭐⭐ | ✅ 已发布 |
| **[Spring AI Java 框架](./guides/developer-integration/spring-ai.md)** | Spring Boot、ChatClient 与生产部署 | ⭐⭐⭐ | ✅ 已发布 |
| **[OpenAI Agents SDK](./guides/developer-integration/openai-agents-sdk.md)** | Responses / Chat、自定义 Provider 与多 Agent | ⭐⭐⭐ | ✅ 已发布 |
| **[PydanticAI](./guides/developer-integration/pydantic-ai.md)** | 结构化输出、工具调用与 OpenAI-compatible API | ⭐⭐⭐ | ✅ 已发布 |
| **[CrewAI](./guides/developer-integration/crewai.md)** | 多 Agent、任务协作与自定义 LLM | ⭐⭐⭐ | ✅ 已发布 |
| **[LangGraph](./guides/developer-integration/langgraph.md)** | Agent 状态图、工具、记忆与持久化 | ⭐⭐⭐ | ✅ 已发布 |
| **[Google ADK](./guides/developer-integration/google-adk.md)** | 工具、Session、多模型、评测与部署边界 | ⭐⭐⭐ | ✅ 已发布 |
| **[Claude Agent SDK](./guides/developer-integration/claude-agent-sdk.md)** | Agent 循环、工具权限、Session 与安全部署 | ⭐⭐⭐ | ✅ 已发布 |
| **[Hugging Face smolagents](./guides/developer-integration/smolagents.md)** | CodeAgent、工具、自定义模型与执行隔离 | ⭐⭐⭐ | ✅ 已发布 |
| **[Langfuse](./guides/developer-integration/langfuse.md)** | LLM / Agent Trace、成本、评测与数据脱敏 | ⭐⭐⭐ | ✅ 已发布 |
| **[MCP Apps](./guides/developer-integration/mcp-apps.md)** | 交互式 MCP UI、资源、iframe 与 CSP | ⭐⭐⭐ | ✅ 已发布 |
| **[Microsoft Agent Framework](./guides/developer-integration/microsoft-agent-framework.md)** | Python Agent、Workflow、Harness 与 A2A | ⭐⭐⭐ | ✅ 已发布 |
| **[Mastra](./guides/developer-integration/mastra.md)** | TypeScript Agent、Tools、Memory 与 Workflow | ⭐⭐⭐ | ✅ 已发布 |
| **[Browser Use](./guides/developer-integration/browser-use.md)** | 浏览器自动化 Agent、CLI、MCP 与权限 | ⭐⭐⭐ | ✅ 已发布 |
| **[Daytona](./guides/developer-integration/daytona.md)** | AI 代码 Sandbox、Snapshot、网络限制与回收 | ⭐⭐⭐ | ✅ 已发布 |

### 🧪 API 测试与调试 `guides/api-testing/`

| 文档 | 解决什么问题 | 难度 | 状态 |
|:---|:---|:---:|:---:|
| **[Apifox / Postman 测试 AI API](./guides/api-testing/apifox-postman.md)** | Models、Chat、Responses、SSE 与状态码排查 | ⭐⭐ | ✅ 已发布 |
| **[MCP Inspector](./guides/api-testing/mcp-inspector.md)** | MCP Server Web / CLI / TUI 调试与 CI 冒烟 | ⭐⭐⭐ | ✅ 已发布 |
| **[Promptfoo 自动化评测](./guides/api-testing/promptfoo.md)** | Prompt、模型、Agent 回归测试与 Red Team | ⭐⭐⭐ | ✅ 已发布 |
| **[Ragas RAG 评测](./guides/api-testing/ragas.md)** | 检索、忠实度、回答质量与实验方法 | ⭐⭐⭐ | ✅ 已发布 |
| **[OrcaReplay 录制与离线重放](./guides/api-testing/orcareplay.md)** | 录下 Agent 与模型服务之间的请求，断网重放；含各框架读哪个 Base URL 变量的实测对照 | ⭐⭐⭐ | ✅ 已发布 |

### 📚 基础与排错 `guides/basics/`

| 文档 | 解决什么问题 |
|:---|:---|
| **[API 中转站选择与使用](./guides/basics/api-relay-guide.md)** | 是什么、怎么用、怎么选、最小验证、安全检查与常见错误 |
| **[API 接入基础](./guides/basics/api-basics.md)** | Base URL、Key、模型 ID、Chat Completions、Responses、Messages |
| **[Embedding 与 Rerank](./guides/basics/embedding-rerank.md)** | 模型选型、向量维度、两阶段检索、评测与迁移 |
| **[订阅、官方 API 与兼容 API 怎么选](./guides/basics/subscription-api-selection.md)** | 分清聊天订阅与 API，按聊天、开发、Agent 和私有部署场景决策 |
| **[兼容 API 上线验收](./guides/basics/compatible-api-evaluation.md)** | 协议、能力、账单、稳定性、密钥和数据安全评分 |
| **[Token、上下文与 Agent 成本](./guides/basics/token-context-agent-cost.md)** | 计算多轮对话、工具循环、RAG 与缓存的真实消耗 |
| **[流式、工具与长上下文测试](./guides/basics/streaming-tools-context-testing.md)** | SSE、Function Calling、上下文截断、Usage 与 Agent 完整测试 |
| **[MCP 入门与安全配置](./guides/basics/mcp-basics-security.md)** | Tools、Resources、Prompts、最小权限、审批和越界测试 |
| **[MCP 2026-07-28](./guides/basics/mcp-2026-07-28.md)** | 无状态核心、Discovery、MRTR、Extensions 与迁移 |
| **[Agent Skills](./guides/basics/agent-skills.md)** | SKILL.md、渐进加载、触发评测与脚本安全 |
| **[ACP](./guides/basics/agent-client-protocol.md)** | 编辑器与编程 Agent 的会话、流式事件和权限 |
| **[A2A](./guides/basics/a2a-protocol.md)** | Agent Card、Task、Artifact 与跨 Agent 协作 |
| **[API Key 安全与轮换](./guides/basics/api-key-security-rotation.md)** | 环境变量、CI、容器、无中断轮换和泄露处置 |
| **[限流、重试与并发控制](./guides/basics/rate-limits-retries.md)** | 429、退避、队列、幂等、流式中断和重试预算 |
| **[AI 编程用量与成本优化](./guides/basics/ai-coding-usage-cost.md)** | ccusage、多工具报表、估算边界、上下文与成本优化 |
| **[兼容性总表](./guides/basics/compatibility-matrix.md)** | 按场景选工具，判断聊天、Agent、Embedding 和部署要求 |
| **[通用排错手册](./guides/basics/troubleshooting.md)** | 400 / 401 / 403 / 404 / 429 / 5xx、SSE、Docker、RAG 排错 |

> 📌 想要的工具不在列表里？[提交教程需求](https://github.com/18534516725/llm-api-setup-guides/issues/new)，请写明工具版本、官网地址和你希望配置的协议。

---

<a id="quick-start"></a>

## 🔑 开始之前:你需要一把 API Key

所有教程都需要 **Base URL + API Key + 准确的模型 ID**。不同工具使用的协议可能是 OpenAI Chat Completions、OpenAI Responses 或 Anthropic Messages,请以具体教程为准。获取途径任选:

| 途径 | 优点 | 门槛 |
|:---|:---|:---|
| **官方 API**<br>(OpenAI / Anthropic / Google) | 功能最全,第一手 | 海外信用卡 + 网络环境 |
| **聚合 / 中转服务** | 支付宝微信付款,国内直连,一把 Key 调多家模型 | 邮箱注册即可 |

本仓库教程示例使用 **[纽智中转站](https://www.nexotoken.net/?ref=github)** 演示。以下活动信息核验于 2026-07-14,后续规则以注册页和控制台实时展示为准:

- 🆓 新注册、未充值账户当前有每日 20 次免费额度,每日北京时间 00:00 重置
- 🧪 未充值账号当前可 **¥1 购买 300 积分**体验付费线路,适合低成本走完教程
- 📊 模型广场展示当前可用模型、价格与运行状态,并提供 Claude Code / Codex 兼容模型

> 💡 同一协议下的核心配置相近,但 Base URL、认证方式和模型能力仍可能不同。多比价、小额试用、按需选择,是这个领域的通用生存法则。

---

## ❓ 常见问题(所有工具通用)

<details>
<summary><b>🔴 报错 401 Unauthorized</b></summary>
<br/>

Key 复制不完整或已删除。回服务商后台重新复制完整 Key,注意首尾不要带空格。
</details>

<details>
<summary><b>🔴 报错 404 Not Found</b></summary>
<br/>

Base URL 填错。注意有的工具要填到 `/v1` 结尾,有的会自动补全,详见各工具教程中的填写说明。
</details>

<details>
<summary><b>🔴 提示"余额不足"但明明有免费额度</b></summary>
<br/>

部分服务的免费额度只在特定分组/模型生效。确认调用的模型在免费池内,或检查是否选对了分组。
</details>

<details>
<summary><b>🟡 响应很慢</b></summary>
<br/>

先换一个可用模型或稍后重试。若模型与服务商明确支持 prompt caching,长对话中的缓存读取通常比普通输入便宜,具体折扣与生效条件以当前价格文档为准。
</details>

---

## 💬 交流与反馈

- 🐛 教程有错、步骤过时 → [提 Issue](https://github.com/18534516725/llm-api-setup-guides/issues)
- ➕ 想补充其他工具的教程 → 欢迎 PR
- 💬 配置卡住了想找人问 → QQ 群 **822274386**,在线必回

## ⭐ 收藏这个仓库

如果这些教程帮到了你,点个 **Star** ⭐ 是最大的支持——也方便你下次换工具时找回这里。

[![Star this repository](https://img.shields.io/badge/Star-%E6%94%B6%E8%97%8F%E6%95%99%E7%A8%8B-FFD700?style=for-the-badge&logo=github)](https://github.com/18534516725/llm-api-setup-guides)

## 📄 License

MIT · 教程可自由转载,注明出处即可

<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=gradient&customColorList=6,11,20&height=120&section=footer" alt="页面底部装饰" width="100%"/>

**由 [纽智中转站](https://www.nexotoken.net/?ref=github) 维护 · 持续更新中**

</div>
