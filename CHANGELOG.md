# 更新记录

本项目使用日期记录文档批次。产品界面和 API 能力变化很快，具体教程中的“最后核验”日期比本页更重要。

## 2027-01-02

新增 3 篇教程，现有 210 篇中文分类文档。本批覆盖模型下载前的容量决策、技能提交前检查和知识库资料更新。

- [用 llmfit 在下载前做 Qwen4-35B-A3B 与 Qwen3-8B 容量选型并生成 2x2 CSV 表](./guides/local-models/llmfit-qwen-capacity.md)
- [用 NVIDIA SkillEvaluator 1.5.0 建立 Codex CLI 与 Claude Code 技能提交前两道静态检查](./guides/developer-integration/skillevaluator-preflight.md)
- [用 Firecrawl Local 0.1.1 构建可校验的 RAG 文档采集包与差异比对](./guides/data-collection/firecrawl-local-rag.md)

## 2027-01-01

新增 3 篇教程，现有 207 篇中文分类文档。可跟随示例生成用量卡、核验 Word 批次和渲染产品短片。

- [用 UI UX Pro Max 固化 API 用量仪表盘设计规范与 CSS 交付](./guides/coding-tools/ui-ux-pro-max-dashboard.md)
- [MinerU 4.5.8 批量把 Word 接口变更记录整理为可追溯 Markdown](./guides/document-processing/mineru-docx-batch.md)
- [用 Codex 与 Render Anything 在本机制作产品更新短视频](./guides/coding-tools/raea-product-video.md)

## 2026-12-31

复核 12 月 25 日至 30 日的 18 篇教程，撤下 13 篇，原址重写以下 5 篇。现有 204 篇中文分类文档。下方六天的批次标题保留为历史记录。

- [macOS 下使用 TinyASR 与 Python ctypes 实现中文会议录音离线转写](./guides/local-models/tinyasr-zh-runtime.md)
- [使用 Open Code Review v1.15.2 对 Git 变更执行提交前 AI 代码评审](./guides/coding-tools/open-code-review-max-retries.md)
- [从零搭建 Horizon v2.0.0 本地中文 AI 技术日报与验收调优教程](./guides/automation-platforms/horizon-profile-routing.md)
- [LangChain 工单多轮对话 Token 用量对账与单文件 JSONL 审计](./guides/developer-integration/langchain-message-usage.md)
- [自部署 vLLM 压测流式服务：确定并发上限与 TTFT P99 门槛](./guides/local-models/vllm-ttft-percentiles.md)

## 2026-12-30

新增 3 篇教程，现有 204 篇中文分类文档。

- LiteLLM 流式工具名只剩后半截？按两层 index 还原调用
- MAGI-2 模型下载完整了吗？用索引检查 41 个权重分片
- OpenClaw 缓存写入量一样，为什么费用估算会差一倍？

## 2026-12-29

新增 3 篇教程，现有 214 篇中文分类文档。

- LangChain 消息还原后 usage_metadata 变成 None？对照 1.9.7 和 1.9.8
- Dory2.0 从四轮改成一轮，为什么要一起检查 draft_loops？
- Codex 长对话压缩时报 404，怎样区分路径错误和历史项缺失？

## 2026-12-28

- 首页增加按选型问题直达的入口。补充 Codex 协议验证、Claude Code 缓存分项、预算算例和流式完成率口径。算例均为假设数据。

新增 3 篇教程，现有 211 篇中文分类文档。

- TinyASR 中文语音包下载后校验失败？先分清运行包和训练权重
- Codex CLI 的 --effort 怎么用？分别检查 exec 和 review
- 缓存命中率从 90% 提到 95%，Agent 成本能减半吗？

## 2026-12-27

新增 3 篇教程，现有 208 篇中文分类文档。

- Horizon 2.0 的 RSS 分错栏目，怎样设置 profile 和回退顺序？
- Hy4.1-flash 的 no_think 没生效？检查参数层级和工具重试分支
- vLLM 首字延迟怎么查？复算 TTFT 的 P99，避免混用秒和毫秒

## 2026-12-26

新增 3 篇教程，现有 205 篇中文分类文档。

- Open Code Review 的 max_retries 设为 1，为什么一次评审能发出四次请求？
- GLM-5.4 转换后只剩一个 EOS ID？用 Python 核对三处停止标记
- Claude API 返回 HTTP 200 后仍报错，怎样判断流式响应是否完整？

## 2026-12-25

新增 3 篇教程，现有 202 篇中文分类文档。

- Codex CLI 0.180.0：TUI 实时追踪长时间运行的 MCP 工具调用
- LiteLLM /v1/responses 多步函数工具 Invalid signature in thinking block（v1.115.1 含修复）
- NVIDIA Nemotron Labs Cascade 3 30B A3B 关闭思考仍出现 think 标签：只核验模板末尾

## 2026-12-24

- 增加 50 篇专项教程，现有 199 篇中文分类文档。首页、总目录、兼容性表和侧栏同步更新。
- 新增教程依据公开资料编写，文中的示例和预期结果不代表生产环境实测。

## 2026-11-30

- 新增 10 篇：DeepSeek SuperAgent、OpenViking、PageIndex、Hermes Agent、DeerFlow、AG-UI 1.0、WebMCP、MCP 11 月扩展、GEPA、Agent Lightning；
- 同步导航、首页、README、总目录与兼容性表，当前共 149 篇中文文档，覆盖 108 款工具、协议、平台与框架；
- 区分研究原型、Beta、草案、稳定规范与开发文档，不编造性能、搜索量或付费实测结果；
- 本批按用户要求由 Codex 直接撰写，核对官方资料并执行静态检查及严格构建；未执行真实账号、付费模型或 GPU 训练的端到端测试。

## 2026-11-19

- 修复 Chat 冒烟示例将 MODEL_ID 当作字面量发送的问题，使用 Python 安全生成 JSON，新增替身 curl 离线回归并纳入文档质量检查；

- 增补既有 curl 冒烟教程的离线 JSON 生成、可选 Responses 流式与工具参数检查，明确真实调用费用及验收边界；
- 增补 Codex 401 与重连的配置、认证、网关分层诊断，链接已有协议与冒烟教程；
- 本批只核对公开协议文档并执行本地文档检查，未使用真实 Key 调用模型，不宣称服务实测通过。

## 2026-10-21

### 第十五阶段：热门 GitHub 工具、文档解析与 Agent 实战

- 新增 REA、Superpowers、agent-browser、Repomix、Context7，覆盖逆向证据、编程工作流、浏览器操作、源码上下文和版本匹配文档；
- 新增 FastMCP 4、Deep Agents、Agno、Mem0 和 E2B，覆盖工具服务、Agent 运行、长期记忆与沙箱生命周期；
- 新增 MinerU 4、Docling、MarkItDown、Firecrawl、Crawl4AI 和 LightRAG 的中文安装与使用教程；
- 新增 PDF 解析工具、网页采集与浏览器工具两篇选型指南，提供可复现评价方法，不编造性能或搜索量排名；
- 依据官方 README、同版本源码及 PyPI 元数据核对命令、版本和关键 API；明确文档核验与端到端实测的区别；
- 新增“文档解析”“网页采集”分类，同步首页、README、教程总目录、兼容矩阵和站点导航；
- 新增 18 篇，当前共 139 篇中文文档，覆盖 99 款工具、协议、平台与开发框架。

## 2026-09-02

### 第十三阶段：Agent 协议、交互式 MCP、框架与安全执行环境

- 新增 MCP `2026-07-28` 迁移指南，覆盖无状态核心、`server/discover`、MRTR、列表缓存、OAuth、双栈协商和多实例验证；
- 新增 MCP Inspector v2 与 MCP Apps 教程，覆盖 Web / CLI / TUI、CI 冒烟、协议 era、UI Resource、沙箱 iframe、CSP 和文本降级；
- 新增 Agent Skills 教程，覆盖 `SKILL.md`、渐进加载、触发评测、脚本审查、跨客户端兼容和供应链安全；
- 新增 ACP 与 A2A 教程，区分编辑器到编程 Agent、Agent 到远程 Agent、Agent 到工具三类协议边界；
- 新增 Microsoft Agent Framework 与 Mastra 教程，覆盖 Tool、Session、Memory、Workflow、Harness、MCP、A2A 和可观测性；
- 新增 Browser Use 与 Daytona 教程，覆盖浏览器 Profile、域名和高风险动作边界，以及代码 Sandbox、Snapshot、网络、Secret 和资源回收；
- 全部版本、命令、稳定性标签和安全边界均依据项目官方规范、官方文档或官方仓库重新核验；
- 同步更新 README、在线首页、教程总目录、API 测试分类、兼容性矩阵和站点导航；
- 当前共 98 篇中文文档，覆盖 83 款工具、协议、平台与开发框架。

## 2026-09-21

### 第十四阶段：高意图 API 配置与验证教程

- 新增 20 篇围绕 Base URL、协议、错误、成本、Agent、SDK 和契约测试的高意图教程；
- 修正文档数量口径，当前共 121 篇中文文档；
- 从公开文档构建中排除 404 页面和贡献者模板，避免进入 sitemap；
- 更新 Codex、Claude Code、Cursor、Cherry Studio 和 API 基础页的核验日期。

## 2026-08-12

### 第十二阶段：搜索意图与 API 中转选择指南

- 新增“API 中转站是什么、怎么用、怎么选”支柱指南，覆盖协议、Base URL、API Key、模型 ID、计费、安全、稳定性、最小请求和退出方案；
- 按当前搜索需求重新组织 Codex、Claude Code、Cursor、Cherry Studio、OpenAI-compatible API 与 401 / 404 / 429 排错入口；
- 统一 README、文档站、导航和仓库元信息，避免重复页面和机械关键词堆砌；
- 当前共 88 篇中文文档，继续覆盖 74 款工具、平台与开发框架。

## 2026-08-10

### 第十一阶段：模型网关、高性能推理、Agent 与自动化评测

- 新增 LiteLLM Proxy 统一模型网关教程，覆盖模型别名、环境变量、认证、虚拟 Key、预算、回退与生产安全；
- 新增 llama.cpp / llama-server、LocalAI 与 SGLang 教程，覆盖 GGUF、本地多模态 API、Reasoning、工具解析、Embedding、监控与 GPU 调优；
- 新增 Google ADK、Claude Agent SDK 与 Hugging Face smolagents 教程，覆盖工具、Session、多模型接入、权限求值、执行隔离与评测；
- 新增 Langfuse 可观测性教程，覆盖 Trace 设计、成本与延迟、环境隔离、客户端脱敏、自托管与事件 flush；
- 新增 Promptfoo 与 Ragas 教程，覆盖自动化断言、模型 / Prompt 对比、Red Team、RAG 检索与忠实度评测；
- 所有关键命令、兼容入口和安全边界均依据项目官方文档或官方仓库重新核验；
- 同步更新 README、在线首页、教程总目录、API 测试分类、站点导航和兼容性矩阵；
- 中文文档达到 87 篇，覆盖 74 款工具、平台与开发框架。

## 2026-07-24

### 第十阶段：本地推理、Agent 框架与多平台机器人

- 新增 Qoder CLI 教程，纠正“完全不支持自定义模型”的旧结论，说明受控 Custom Models、Credits 与 Teams 边界；
- 新增 Google Antigravity 教程，覆盖 Agent Manager、模型选择、MCP、安全审核和当前自定义主模型边界；
- 新增 OpenClaw、AstrBot 与 LangBot 教程，覆盖模型 Provider、Gateway、聊天平台、Pipeline、Docker 网络与权限；
- 新增 Pot 划词翻译与 OCR 教程，覆盖 OpenAI 服务、快捷键、多服务并行和本地 HTTP 调用；
- 新增 vLLM 与 Xinference 本地推理教程，覆盖 Chat、Embedding、Rerank、工具调用、显存和生产安全；
- 新增 LangGraph 1.x 教程，使用当前 `create_agent`、StateGraph、InMemorySaver 与 PostgreSQL checkpointer；
- 新增 Embedding 与 Rerank 指南，覆盖向量维度、切块、两阶段检索、评测和无中断索引迁移；
- 同步更新 README、在线首页、教程总目录、站点导航和兼容性矩阵；
- 中文文档达到 77 篇，覆盖 64 款工具、平台与开发框架。

### 第九阶段：本地模型与新一代 AI 编辑器

- 新增 Ollama 本地模型教程，覆盖安装、模型管理、OpenAI / Anthropic 兼容接口、Responses、Embedding、上下文和局域网安全；
- 新增 LM Studio 教程，覆盖图形化模型管理、原生 REST API、OpenAI / Anthropic 兼容端点、API Token、JIT 加载和 Docker 连接；
- 新增 TRAE 自定义模型教程，明确 v3.5.51 版本边界、Base URL 与完整 Endpoint 的区别、Agent 分层验证和 Key 轮换；
- 新增 Windsurf BYOK 教程，依据官方资料明确个人用户、受支持模型与“非通用自定义 Base URL”的限制；
- 新增 Kiro 规范驱动开发教程，覆盖 Specs、Steering、Hooks、MCP、任务审核，并移除无官方依据的通用自定义端点说法；
- 新增 VS Code / GitHub Copilot BYOK 教程，区分 BYOK Chat 与 Copilot 订阅，覆盖 Custom Endpoint 的 Chat、Responses 和 Messages；
- 新增 Claude Code 进阶教程，按当前官方机制重写 CLAUDE.md、Rules、Auto Memory、Skills、Hooks 和 Subagents；
- 新增 AI 编程用量与成本优化，覆盖 ccusage 多数据源、报表、估算边界、上下文与缓存优化；
- 同步更新 README、在线首页、教程总目录、站点导航和兼容性矩阵；
- 中文文档达到 67 篇，覆盖 55 款工具、平台与开发框架。

## 2026-07-23

### 第八阶段：MCP、安全与稳定性基础

- 新增 MCP 入门与安全配置，解释 Tools、Resources、Prompts、stdio、远程连接、最小权限和审批边界；
- 新增 API Key 安全与轮换，覆盖本地、CI、容器、无中断轮换、Git 泄露和应急处置；
- 新增 AI API 限流、重试与并发控制，覆盖 429、指数退避、抖动、队列、幂等、流中错误和重试预算；
- 依据 MCP、OpenAI、Anthropic 与 GitHub 官方资料重新组织全部内容；
- 同步更新 README、在线首页、教程总目录、站点导航和基础教程交叉链接；
- 中文文档达到 59 篇，继续覆盖 49 款工具、平台与开发框架。

## 2026-07-19

### 第七阶段：选择、成本与兼容性验收体系

- 新增“AI 订阅、官方 API 与兼容 API 怎么选”，明确聊天产品、开发接口、兼容服务和本地模型的适用边界；
- 新增兼容 API 上线验收清单，覆盖协议、流式、工具调用、账单、稳定性、密钥、数据和退出方案；
- 新增 Token、上下文与 Agent 成本教程，补齐多轮对话、工具循环、RAG、缓存和预算计算；
- 新增流式输出、工具调用与长上下文完整测试，提供 Chat Completions、Responses、Messages 和编程 Agent 的分层测试方法；
- 全部内容依据官方文档重新组织，不包含账号共享、会话令牌提取或平台规则绕过步骤；
- 同步更新 README、在线首页、教程总目录、站点导航和兼容性矩阵；
- 中文文档达到 56 篇，继续覆盖 49 款工具、平台与开发框架。

## 2026-07-15

### 第六阶段：新一代桌面客户端与软件工程 Agent

- 新增 ChatWise 与 SillyTavern 自定义兼容 API 教程；
- 新增 Crush、OpenHands 与 AionUi 编程 Agent 配置、安全和工具调用验证教程；
- 同步更新 README、在线首页、教程总目录、站点导航和兼容性矩阵；
- 中文文档达到 52 篇，覆盖 49 款工具、平台与开发框架。

### 第五阶段：在线文档站与长期维护体系

- 使用 MkDocs Material 建设 GitHub Pages 中文文档站，增加站内搜索、中文导航、深浅色主题、移动端布局、站点地图和社交分享元信息；
- 新增文档站首页、404 页面、教程模板、SEO robots 文件和 2:1 社交预览封面；
- 增加文档站严格构建、Pages 自动部署、每周外链巡检和 Dependabot；
- 补齐 Pull Request 模板、Issue 配置、社区行为准则与长期维护手册；
- 将教程总目录改为中文文件名，并统一各教程的返回入口。

### 第四阶段：终端 Agent、Agent 框架与 API 调试

- 新增 Qwen Code 与 Gemini CLI 自定义 API 教程，明确 OpenAI、Anthropic、Gemini 原生协议边界；
- 新增 OpenAI Agents SDK、PydanticAI 与 CrewAI 开发指南；
- 新建 API 测试与调试分类，加入 Apifox / Postman 的 Models、Chat、Responses、SSE 和 Function Calling 测试流程；
- 同步更新首页、总目录与兼容性矩阵；
- 中文文档达到 47 篇，覆盖 44 款工具、平台与开发框架。

## 2026-07-14

### 第一阶段：建立完整教程框架

- 发布 Cherry Studio、Chatbox、Claude Code、Codex CLI 和 Open WebUI 完整教程；
- 增加 README 快速开始、通用问题和 NexoToken 配套入口；
- 添加 MIT License。

### 第二阶段：分类与主流工具覆盖

- 按聊天客户端、编程工具、自部署平台、效率工具和基础知识重构目录；
- 新增 LobeChat、NextChat、Cursor、Cline、Continue、CC Switch、LibreChat、AnythingLLM、Dify、FastGPT、沉浸式翻译；
- 将停止运营的 Roo Code 标记为历史迁移资料；
- 新增 API 基础、17 款工具兼容性总表和通用排错手册；
- 更新 GitHub About、Homepage 和 Topics。

### 第三阶段：生态扩充

- 新增 Jan、Msty Studio、TypingMind、BoltAI 和 Obsidian Copilot；
- 新增 Aider、OpenCode、Kilo Code、Zed 和 goose 编程工具教程；
- 新增 n8n、Flowise、Langflow、RAGFlow 和 MaxKB 平台教程；
- 新增 OpenAI Python/Node SDK、LangChain、LlamaIndex、Vercel AI SDK 和 Spring AI 开发指南；
- 新增分类总索引、贡献规范、安全说明和结构化 Issue 模板；
- 教程正文达到 40 篇、覆盖 37 款工具/平台/框架，合计超过 10,000 行；
- 所有新增教程继续以官方资料为依据，并统一执行链接、敏感信息和 Markdown 校验。
