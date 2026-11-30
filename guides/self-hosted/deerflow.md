---
title: DeerFlow 中文教程：Docker 部署、模型配置、沙箱与多 Agent 验收
description: 使用当前 DeerFlow 安装向导完成 Docker 启动，逐层验证模型、文件、沙箱和子任务，说明开发模式、工具审批与公网部署风险。
---

# DeerFlow 中文教程：Docker 部署、模型配置、沙箱与多 Agent 验收

> 最后核验：2026-11-30。依据 DeerFlow 当前主线 README、配置和安全指南。
> 本文未运行真实模型任务；命令与配置已按公开文档核对，不能作为生产安全实测证明。

[← 返回教程总目录](../教程总目录.md)

## 1. 不要再按早期 Deep Research 项目理解它

DeerFlow 当前定位是 Super Agent Harness：除了研究报告，还提供文件系统、记忆、技能、沙箱执行和子 Agent 等运行基础设施。

“Harness”可以理解成让 Agent 持续工作的环境和控制机制。模型负责推理，但文件、命令、状态和任务分解仍然需要系统管理。

它适合研究和构建多步骤助手，不应当作普通聊天网页直接裸露公网。官方明确提醒，Gateway 管理权限相当于获得主机代码执行能力。

## 2. Docker 与本地开发选哪条

| 路线 | 适用场景 |
|---|---|
| Docker | 首次部署、希望复用官方服务编排 |
| 本地开发 | 修改前后端代码，愿意维护运行时和依赖 |

Docker 不自动提供完整业务隔离。宿主目录挂载、Docker Socket、网络和云凭证仍然可能扩大 Agent 权限。

先确认 Git、Make 和 Docker 环境可用：

```bash
git --version
make --version
docker version
docker compose version
```

本地开发另外需要官方当前要求的 Node.js 22+、pnpm、uv、nginx。不要将“本地开发能启动”与“具备生产鉴权、备份和 TLS”混为一谈。

## 3. 下载并运行配置向导

```bash
git clone https://github.com/bytedance/deer-flow.git
cd deer-flow
git rev-parse HEAD
make setup
```

向导会生成 `config.yaml` 和 `.env`。使用当前 checkout 自带的配置示例，不复制几个月前文章里的整份 YAML：主线的配置版本和字段会变化。

配置模型时，按向导填写供应商、模型 ID 和真实凭证。OpenAI-compatible 服务也需要逐项验证工具调用、流式和图片能力，不能只看服务名称。

手动编辑时，先查看 `config.example.yaml` 的 `models` 段和官方 Configuration 指南。可通过环境变量引用 Key；不要把真实 Key 写进准备提交的配置文件。

```bash
make doctor
git status --short
```

`doctor` 通过也不代表付费模型调用一定成功。占位凭证、账单额度和模型权限仍需实际请求确认。提交前检查 `.env`、运行目录和上传文件没有误进 Git。

## 4. 启动 Docker 服务

```bash
make docker-init
make docker-start
```

按 README 打开 `http://localhost:2026`。若端口冲突，先定位占用方，按官方配置调整，不随意结束其他服务。

如明确选择本地开发路线，则是另一套流程：

```bash
make check
make install
make dev
```

这两条路线不要交叉执行后再把问题归结成模型不稳定。排错时先确认请求究竟进入哪一套前后端和数据目录。

## 5. 四层验收，不要一上来就做大型研究

### 第一步：纯文本

让模型只回复一句短文本，不启用工具。验证认证、模型路由和流式显示。

### 第二步：测试文件

上传一份无敏感信息的小文件，要求概述并引用原文。检查上传、解析和回答之间的数据链路，确认没有引用其他会话内容。

### 第三步：沙箱

在隔离的测试工作区要求生成一个简单文本文件。核对实际输出位置、下载结果和清理方式，不给宿主机根目录或生产目录的读写权限。

### 第四步：小型子任务

```text
请把当前测试文件的检查分为“目录结构”和“术语一致性”两项。
只检查我上传的资料，不联网，不修改文件。
最终分别列出两项结论和对应证据；没有发现也要说明检查范围。
```

检查是否真的创建了子任务、每项状态是否结束、失败是否被主 Agent 如实汇总。主 Agent 说“都完成了”不能替代实际子任务状态。

## 6. 沙箱、审批和成本

官方当前 README 提醒：运行时工具审批默认关闭。不要以为每次危险命令都会弹出确认；需要按 Skills & Tools 指南显式配置并验证审批行为。

上线前至少检查：

- 沙箱能否看到宿主用户目录、SSH Key 或其他项目。
- 是否挂载了 Docker Socket，是否允许任意联网。
- 上传文件名、下载路径和会话目录是否隔离。
- 子 Agent 是否继承过宽工具权限。
- MCP 服务器是否能执行高风险操作。
- 记忆是否会跨用户或项目复用。

多 Agent 会增加总调用量。记录主任务和子任务的请求次数、输入输出 Token、失败重试及沙箱费用；只看最终回答长度无法估算成本。

## 7. 排错与更新

| 现象 | 优先检查 |
|---|---|
| 页面可开，问答失败 | 模型 Key、模型 ID、服务端日志和网络 |
| 文件生成了却不能下载 | 沙箱输出目录和应用文件映射 |
| 子任务一直等待 | 模型限流、并发限制、沙箱状态和递归预算 |
| 升级后配置报错 | 当前配置版本与官方迁移流程 |
| 服务器远程访问异常 | 反向代理、认证、来源限制，而不只是开放端口 |

更新前等待任务结束，备份配置和有价值的运行状态，记录 Git 提交。再按官方部署指南升级；停止命令应以当前 `Makefile` 和运行方式为准，不用 `docker compose down -v` 充当通用排错手段，它可能删除数据卷。

## 官方资料

- [项目与启动命令](https://github.com/bytedance/deer-flow)
- [模型和配置](https://github.com/bytedance/deer-flow/blob/main/docs/guide/configuration.md)
- [部署与升级](https://github.com/bytedance/deer-flow/blob/main/docs/guide/deployment.md)
- [沙箱](https://github.com/bytedance/deer-flow/blob/main/docs/guide/sandbox.md)
- [Skills 和工具审批](https://github.com/bytedance/deer-flow/blob/main/docs/guide/skills-and-tools.md)
- [安全指南](https://github.com/bytedance/deer-flow/blob/main/docs/guide/security.md)
