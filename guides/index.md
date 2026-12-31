---
title: AI API 接入与选型教程｜Codex、Claude Code 和 OpenClaw
description: 用 220 篇中文教程核对 API 价格、缓存账单与流式稳定性。按工具查找 Codex 的 Base URL、Claude Code 认证和 OpenClaw 配置，排查 401、404 与 429。
---

# 中文 AI API 接入教程

<section class="hero" markdown>

<span class="hero__eyebrow">持续更新 · 面向中文用户</span>

## 一把 Key，接入你真正使用的 AI 工具

这里整理了 **220 篇中文实操文档**，覆盖 AI 编程工具、Agent 协议、本地模型、聊天客户端、开发框架、知识库、自动化平台、可观测性与自动化评测。每篇教程都从安装讲到首次请求，并把密钥安全、MCP 权限、401、404、429、协议不匹配和流式输出等高频问题讲清楚。

<div class="hero__actions">
  <a class="md-button md-button--primary" href="教程总目录/">浏览全部教程</a>
  <a class="md-button hero__service-button" href="https://www.nexotoken.net/?ref=github-pages-hero">获取 API Key</a>
</div>

</section>

<div class="trust-row" markdown>

**220 篇中文文档** · **112 款工具、协议与框架** · **选择、配置、安全、验证、成本、排错一页讲完**

</div>

## 用 NexoToken 接入常用客户端

先确认 Key 有目标模型的权限，再按客户端核对地址。点击工具名可查看完整配置和检查步骤。

| 客户端 | 需要填写的地址 | 首次验证 |
| --- | --- | --- |
| [Codex CLI](coding-tools/codex-cli.md) | `https://www.nexotoken.net/v1` | 只追加 `/responses` 的版本应请求 `/v1/responses` |
| [Claude Code](coding-tools/claude-code.md) | `https://www.nexotoken.net` | 检查 `/v1/messages`、认证和停止原因 |
| [OpenClaw](self-hosted/openclaw.md) | Responses 适配器使用 `https://www.nexotoken.net/v1` | 核对 Gateway 读取的凭据和带提供方的模型名 |
| [Gemini CLI](coding-tools/gemini-cli.md) | `https://www.nexotoken.net` | 列出原生模型，再验证 `generateContent` |

如果已经收到响应但任务没完成，按[流式事件](basics/sse-streaming-debug.md)、[工具回传](basics/tool-calling-compatibility.md)和[模型权限](basics/openai-model-id-404.md)逐项定位。

## 选 API 平台时，先验证这几件事

| 你要解决的问题 | 怎样验证 |
| --- | --- |
| [Codex 支持 Responses 吗？](basics/responses-vs-chat-completions.md) | 用 [Codex CLI 配置步骤](coding-tools/codex-cli.md) 核对最终请求路径，再检查流式结束事件。 |
| [Claude Code 的缓存能省多少钱？](basics/api-budget-estimation.md) | 选一次已完成任务，拆开缓存读取、写入、普通输入和输出，和账单逐项对齐。 |
| [怎样判断中转站稳定？](basics/api-health-check.md) | 在同一时段比较相同模型的成功率、首段等待和流式完成率。 |
| [每月 100 元，订阅还是按量？](basics/subscription-api-selection.md) | 先算每月任务数和可接受的单次成本，再核对订阅包含的产品范围。 |
| [OpenClaw 一次任务调用几次模型？](self-hosted/openclaw.md) | 按任务归集工具循环和重试，和 [Agent 成本拆解](basics/token-context-agent-cost.md) 对照。 |

第一次接触中转服务，可以从 [API 中转站选型与验证](basics/api-relay-guide.md) 开始。

## 2026 年 12 月 31 日更新

- [MiniCPM-o 5.5 实时音频一秒单元的字节数与帧数检查](local-models/minicpm-realtime-unit.md)
- [OpenAI Python SDK 3.77.0 中 Models 页 next_page_info() 返回 None 的排查](basics/models-cursor-pagination.md)
- [Codex 多图请求过大但上下文仍有余量的离线估算与排查](coding-tools/codex-image-payload-size.md)

## 2026 年 12 月 30 日更新

- [LiteLLM 流式工具名只剩后半截？按两层 index 还原调用](self-hosted/litellm-stream-tool-name.md)
- [MAGI-2 模型下载完整了吗？用索引检查 41 个权重分片](local-models/magi2-shard-index.md)
- [OpenClaw 缓存写入量一样，为什么费用估算会差一倍？](self-hosted/openclaw-cache-write-ttl.md)

## 2026 年 12 月 29 日更新

- [LangChain 消息还原后 usage_metadata 变成 None？对照 1.9.7 和 1.9.8](developer-integration/langchain-message-usage.md)
- [Dory2.0 从四轮改成一轮，为什么要一起检查 draft_loops？](local-models/dory2-loop-draft.md)
- [Codex 长对话压缩时报 404，怎样区分路径错误和历史项缺失？](coding-tools/codex-compaction-404.md)

## 2026 年 12 月 28 日更新

- [TinyASR 中文语音包下载后校验失败？先分清运行包和训练权重](local-models/tinyasr-zh-runtime.md)
- [Codex CLI 的 --effort 怎么用？分别检查 exec 和 review](coding-tools/codex-cli-effort.md)
- [缓存命中率从 90% 提到 95%，Agent 成本能减半吗？](basics/cache-hit-task-cost.md)

## 2026 年 12 月 27 日更新

- [Horizon 2.0 的 RSS 分错栏目，怎样设置 profile 和回退顺序？](automation-platforms/horizon-profile-routing.md)
- [Hy4.1-flash 的 no_think 没生效？检查参数层级和工具重试分支](local-models/hy41-flash-no-think.md)
- [vLLM 首字延迟怎么查？复算 TTFT 的 P99，避免混用秒和毫秒](local-models/vllm-ttft-percentiles.md)

## 2026 年 12 月 26 日更新

- [Open Code Review 的 max_retries 设为 1，为什么一次评审能发出四次请求？](coding-tools/open-code-review-max-retries.md)
- [GLM-5.4 转换后只剩一个 EOS ID？用 Python 核对三处停止标记](local-models/glm54-eos-token-audit.md)
- [Claude API 返回 HTTP 200 后仍报错，怎样判断流式响应是否完整？](basics/claude-api-error-stage.md)

## 2026 年 12 月 25 日更新

- [Codex CLI 0.180.0：TUI 实时追踪长时间运行的 MCP 工具调用](coding-tools/codex-mcp-task-progress.md)
- [LiteLLM /v1/responses 多步函数工具 Invalid signature in thinking block（v1.115.1 含修复）](self-hosted/litellm-responses-thinking.md)
- [NVIDIA Nemotron Labs Cascade 3 30B A3B 关闭思考仍出现 think 标签：只核验模板末尾](local-models/nemotron-cascade-thinking.md)

## 2026 年 12 月专题教程

- **AI 编程工具**（10 篇） · [项目指令、钩子和权限](coding-tools/codex-project-instructions.md)
- **开发集成**（10 篇） · [技能、协议与工作流](developer-integration/mcp-tool-output.md)
- **本地模型**（10 篇） · [本地推理](local-models/llama-server-template.md)
- **自托管与知识库**（10 篇） · [自托管服务](self-hosted/astrbot-docker-ollama.md)
- **文档解析**（5 篇） · [文档解析](document-processing/mineru-table-audit.md)
- **网页采集**（2 篇） · [网页采集](data-collection/crawl4ai-pruning.md)
- **API 测试**（3 篇） · [评测与观测](api-testing/structured-output-null.md)

[查看本批全部 50 篇教程](教程总目录.md)

## 2026 年 11 月更新：10 篇 Agent 与前沿技术教程

分别标明成熟度、官方来源与验证范围，不将研究原型、Beta 或草案当作普遍可用的稳定能力。

| 教程 | 内容 |
|---|---|
| [DeepSeek SuperAgent 中文教程：安装、GitHub 接单与安全验收](coding-tools/deepseek-superagent.md) | 从 DSH Bundle 安装到 GitHub Issue 接单，说明 dsh-superagent 的账号隔离、授权名单、工作目录、状态检查和研究原型边界。 |
| [OpenViking 中文教程：上下文数据库、长期记忆与 CLI 入门](developer-integration/openviking.md) | 通过官方安装向导和 ov CLI 完成资源导入、异步任务检查、目录浏览与检索，理解 L0/L1/L2 以及用户隔离边界。 |
| [PageIndex 中文教程：无向量 RAG、本地 PDF 索引与证据验证](self-hosted/pageindex.md) | 使用 PageIndexClient 完成本地 PDF 索引和问答，区分树检索、向量 RAG、云端视觉解析及引用验证，提供成本与排错清单。 |
| [Hermes Agent 中文教程：安装、自定义模型、长期记忆与安全配置](self-hosted/hermes-agent.md) | 从 Hermes CLI 安装到模型和工具配置，完成只读任务、跨会话记忆验证，并说明 Skills、消息网关、定时任务和权限风险。 |
| [DeerFlow 中文教程：Docker 部署、模型配置、沙箱与多 Agent 验收](self-hosted/deerflow.md) | 使用当前 DeerFlow 安装向导完成 Docker 启动，逐层验证模型、文件、沙箱和子任务，说明开发模式、工具审批与公网部署风险。 |
| [AG-UI 1.0 中文教程：Agent 事件流、工具进度与前端接入](developer-integration/ag-ui.md) | 理解 AG-UI 与 MCP、A2A 的分工，用无模型费用的事件示例检查文本流、工具调用、状态和结束语义，再接入真实后端。 |
| [WebMCP 中文教程：给网页注册 AI 工具与渐进增强](developer-integration/webmcp.md) | 用一个完整只读 HTML 示例理解 document.modelContext.registerTool，区分 WebMCP、后端 MCP、浏览器自动化与搜索收录，并提供安全检查。 |
| [MCP 2026 年 11 月更新：Events、Skills 与文件传输怎么跟进](basics/mcp-extensions-2026-11.md) | 区分 MCP 核心规范、Beta 扩展和草案，说明 Events、Skills over MCP 与文件传输的落地条件、兼容性检查和安全验收。 |
| [GEPA 中文教程：用评测反馈优化 Prompt 与 Agent](developer-integration/gepa.md) | 用隔离环境和小数据集学习 GEPA 的反思优化，区分任务模型、反思模型、评测预算和测试集，并说明默认评分器的局限。 |
| [Agent Lightning v1 中文教程：Agent 强化学习、Calc-X 与 Score Centering](developer-integration/agent-lightning.md) | 理解 Agent Lightning v1 的 Trainer、Gateway 和 Controller，按官方 Calc-X 路线准备 GPU 环境，并区分稳定文档与最新训练示例。 |

## 2026 年 10 月更新：18 篇工具与实战教程

从热门项目的安装入手，再完成一次可以核对的操作。下列文章分别标明版本与官方来源；选型指南提供测试方法，未使用虚构的速度、准确率或搜索量排行。

| 教程 | 主要内容 |
|---|---|
| [REA：逆向分析](coding-tools/rea.md) | 安装、MCP、静态分析与证据 |
| [Superpowers：开发工作流](coding-tools/superpowers.md) | 安装、设计、实现与验证 |
| [agent-browser：网页操作](coding-tools/agent-browser.md) | 快照、定位、截图和会话 |
| [Repomix：代码上下文](coding-tools/repomix.md) | 筛选、Token、打包与脱敏 |
| [Context7：版本文档](coding-tools/context7.md) | CLI / Skills、MCP 与库版本 |
| [FastMCP 4](developer-integration/fastmcp.md) | 工具开发、Client 与 HTTP |
| [Deep Agents](developer-integration/deepagents.md) | 规划、文件、委派与上下文 |
| [Agno 与 AgentOS](developer-integration/agno.md) | 只读工具、Session 与服务 |
| [Mem0 长期记忆](developer-integration/mem0.md) | 新增、检索、删除与隔离 |
| [E2B 代码沙箱](developer-integration/e2b.md) | 执行、文件、模板与清理 |
| [LightRAG](self-hosted/lightrag.md) | 模型、图谱、索引与查询 |
| [MinerU 4](document-processing/mineru.md) | PDF、OCR 与文档库 |
| [Docling](document-processing/docling.md) | 统一结构、解析与 Markdown |
| [MarkItDown](document-processing/markitdown.md) | Office、PDF 与格式转换 |
| [PDF 解析工具选型](document-processing/pdf-parser-comparison.md) | MinerU / Docling / MarkItDown |
| [Firecrawl](data-collection/firecrawl.md) | v2 API、Scrape 与 Crawl |
| [Crawl4AI](data-collection/crawl4ai.md) | 本地浏览器采集与正文清洗 |
| [网页采集与交互选型](data-collection/crawler-comparison.md) | Firecrawl / Crawl4AI / Browser Use |

## 本地诊断与项目证据

需要在 Codex、Claude Code 等 AI 编程客户端中核对任务进度、Token、费用精度和跨客户端交接时，可以使用 [Agent Doctor by NexoToken](https://www.nexotoken.net/official/tools/agent-doctor?ref=docs-guide)。它在本机运行并将数据保存在本地 SQLite；源码、安装包和反馈入口位于 [Agent Doctor GitHub 仓库](https://github.com/18534516725/Agent-Doctor)。

## 新手第一次接 API？

按这个顺序最省时间：

1. 不确定服务怎么选时，先看 [API 中转站是什么、怎么用、怎么选](basics/api-relay-guide.md)。
2. 阅读 [API 接入基础](basics/api-basics.md)，弄清 Base URL、API Key、模型 ID 和三类常见协议。
3. 还没决定买什么时，查看[订阅、官方 API 与兼容 API 怎么选](basics/subscription-api-selection.md)。
4. 打开 [兼容性总表](basics/compatibility-matrix.md)，确认目标工具需要 Chat Completions、Responses 还是 Messages。
5. 从下方选择工具，照着教程完成一次最小请求。
6. 长期使用前完成[兼容 API 上线验收](basics/compatible-api-evaluation.md)和[成本测算](basics/token-context-agent-cost.md)。
7. 使用工具扩展时先读 [MCP 入门与安全配置](basics/mcp-basics-security.md)；迁移新服务再看 [MCP 2026-07-28](basics/mcp-2026-07-28.md)，上线前完成 [Key 安全](basics/api-key-security-rotation.md)与[重试控制](basics/rate-limits-retries.md)。
8. 遇到状态码或流式问题，直接查 [通用排错手册](basics/troubleshooting.md)。

## 按问题快速找到教程

| 问题 | 主教程 |
|---|---|
| 服务选择、使用流程与风险检查 | [API 中转站完整指南](basics/api-relay-guide.md) |
| Base URL、Key、模型 ID 与协议 | [API 接入基础](basics/api-basics.md) |
| Codex API 配置 | [Codex CLI](coding-tools/codex-cli.md) |
| Claude Code API 配置与连接错误 | [Claude Code](coding-tools/claude-code.md) |
| Cursor 或 Cherry Studio 配置 | [Cursor](coding-tools/cursor.md) · [Cherry Studio](chat-clients/cherry-studio.md) |
| 401、404、429、5xx 与 SSE | [通用排错手册](basics/troubleshooting.md) |

## 按使用场景选择教程

<div class="guide-grid" markdown>

<a class="guide-card" href="coding-tools/claude-code/">
  <span class="guide-card__icon">⌨️</span>
  <strong>AI 编程工具</strong>
  <span>Claude Code、Qoder CLI、Antigravity、Copilot BYOK、Kiro 等</span>
</a>

<a class="guide-card" href="local-models/ollama/">
  <span class="guide-card__icon">🧠</span>
  <strong>本地模型</strong>
  <span>Ollama、llama.cpp、LocalAI、vLLM、SGLang 与本地 API</span>
</a>

<a class="guide-card" href="chat-clients/cherry-studio/">
  <span class="guide-card__icon">💬</span>
  <strong>聊天客户端</strong>
  <span>Cherry Studio、ChatWise、SillyTavern、LobeChat 等</span>
</a>

<a class="guide-card" href="developer-integration/openai-sdk/">
  <span class="guide-card__icon">🧑‍💻</span>
  <strong>SDK 与 Agent</strong>
  <span>OpenAI SDK、Google ADK、Claude Agent SDK、LangGraph、smolagents</span>
</a>

<a class="guide-card" href="self-hosted/dify/">
  <span class="guide-card__icon">🏠</span>
  <strong>自托管与知识库</strong>
  <span>Dify、OpenClaw、AstrBot、LangBot、RAGFlow、MaxKB</span>
</a>

<a class="guide-card" href="automation-platforms/n8n/">
  <span class="guide-card__icon">🔄</span>
  <strong>自动化工作流</strong>
  <span>n8n、Flowise、Langflow 与 AI 工作流连接</span>
</a>

<a class="guide-card" href="api-testing/apifox-postman/">
  <span class="guide-card__icon">🧪</span>
  <strong>API 测试与排错</strong>
  <span>Apifox、Postman、Promptfoo、Ragas、SSE 与回归评测</span>
</a>

</div>

## 最常用的教程

| 教程 | 适合谁 | 关键协议 |
|---|---|---|
| [Claude Code](coding-tools/claude-code.md) | 需要终端 Agent 写代码 | Anthropic Messages |
| [Claude Code 进阶](coding-tools/claude-code-advanced.md) | 配置项目规则、Skills、Hooks 和 Subagents | Extensions / Permissions |
| [Codex CLI](coding-tools/codex-cli.md) | 使用终端编程代理 | OpenAI Responses |
| [Qoder CLI](coding-tools/qoder-cli.md) | 使用内置或受支持的 Custom Models | Qoder Provider / MCP |
| [vLLM](local-models/vllm.md) | 在 GPU 服务器部署兼容推理服务 | Chat / Responses / Embedding |
| [Xinference](local-models/xinference.md) | 统一管理 LLM、Embedding 与 Rerank | OpenAI-compatible / Rerank |
| [LiteLLM Proxy](self-hosted/litellm-proxy.md) | 统一多个模型端点与业务 Key | OpenAI-compatible Gateway |
| [SGLang](local-models/sglang.md) | 在 GPU 服务器部署高吞吐推理 | Chat / Reasoning / Tools |
| [VS Code / GitHub Copilot BYOK](coding-tools/github-copilot-byok.md) | 在 VS Code Chat 使用自己的模型 | Chat / Responses / Messages |
| [Kiro](coding-tools/kiro.md) | 先写需求、设计与任务再编码 | Specs / Hooks / MCP |
| [Cherry Studio](chat-clients/cherry-studio.md) | 第一次配置桌面客户端 | 多 Provider |
| [Dify](self-hosted/dify.md) | 搭建知识库与工作流 | Chat / Embedding / Rerank |
| [OpenAI SDK](developer-integration/openai-sdk.md) | Python / Node.js 开发者 | Responses / Chat |
| [Google ADK](developer-integration/google-adk.md) | 构建、调试和评测工具型 Agent | Tools / Session / Eval |
| [Langfuse](developer-integration/langfuse.md) | 追踪 LLM / Agent 的延迟、成本和质量 | Tracing / Evaluation |
| [Apifox / Postman](api-testing/apifox-postman.md) | 想先验证接口是否正常 | Models / Chat / Responses |
| [Promptfoo](api-testing/promptfoo.md) | 自动比较 Prompt、模型与 Agent | Assertions / Red Team |
| [Ragas](api-testing/ragas.md) | 定位 RAG 检索与幻觉问题 | Retrieval / Faithfulness |
| [兼容 API 上线验收](basics/compatible-api-evaluation.md) | 准备长期使用或部署应用 | 协议 / 用量 / 稳定性 / 安全 |
| [流式、工具与长上下文测试](basics/streaming-tools-context-testing.md) | 普通聊天成功但 Agent 仍不可用 | SSE / Tools / Context |
| [MCP 入门与安全配置](basics/mcp-basics-security.md) | 给 AI 客户端连接外部工具与数据 | Tools / Resources / Permissions |
| [MCP 2026-07-28](basics/mcp-2026-07-28.md) | 迁移无状态 MCP 与双栈协议 | Discovery / MRTR / Extensions |
| [Agent Skills](basics/agent-skills.md) | 固化可复用 Agent 工作方法 | SKILL.md / Eval / Security |
| [ACP](basics/agent-client-protocol.md) | 连接编辑器与编程 Agent | Session / Diff / Permission |
| [A2A](basics/a2a-protocol.md) | 连接跨框架远程 Agent | Card / Task / Artifact |
| [MCP Inspector](api-testing/mcp-inspector.md) | 调试 MCP Server 和自动化冒烟 | Web / CLI / TUI |
| [Mastra](developer-integration/mastra.md) | TypeScript Agent、Tool 与 Workflow | AI SDK / MCP / Observability |
| [Browser Use](developer-integration/browser-use.md) | 构建受控浏览器 Agent | Browser / MCP / Permissions |
| [Daytona](developer-integration/daytona.md) | 隔离运行 Agent 生成的代码 | Sandbox / Snapshot / Network |
| [API Key 安全与轮换](basics/api-key-security-rotation.md) | 本地、CI 和生产环境管理凭据 | Secrets / Rotation / Incident |
| [限流、重试与并发控制](basics/rate-limits-retries.md) | 解决 429、批处理和偶发 5xx | Retry / Backoff / Idempotency |
| [AI 编程用量与成本优化](basics/ai-coding-usage-cost.md) | 分析 Agent CLI Token 与估算成本 | ccusage / Usage / Context |

## 教程内容原则

- **真实可执行：** 命令、路径和字段都尽量对照当前官方文档核验。
- **先讲兼容边界：** 不把 Chat Completions、Responses 和 Messages 混为一谈。
- **先验证再扩展：** 每篇先完成最小请求，再介绍流式、工具调用、RAG 等能力。
- **不泄露密钥：** 示例使用明显占位符，提醒读者避免把完整 Key 发到 Issue 或截图里。
- **欢迎纠错：** 发现界面或字段变化，可以直接[提交教程纠错](https://github.com/18534516725/llm-api-setup-guides/issues/new?template=guide-correction.yml)。

想一次看完全部分类？进入[中文教程总目录](教程总目录.md)。
