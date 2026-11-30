---
title: Agent Lightning v1 中文教程：Agent 强化学习、Calc-X 与 Score Centering
description: 理解 Agent Lightning v1 的 Trainer、Gateway 和 Controller，按官方 Calc-X 路线准备 GPU 环境，并区分稳定文档与最新训练示例。
---

# Agent Lightning v1 中文教程：Agent 强化学习、Calc-X 与 Score Centering

> 最后核验：2026-11-30。面向 Agent Lightning v1；v0.x 的旧接口不能直接混用。
> 这是环境准备、执行路线与验收指南，未实际启动 GPU 训练，也不提供虚构的训练结果或收益保证。

[← 返回教程总目录](../教程总目录.md)

## 1. 它与普通 Agent 框架有什么不同

普通框架主要组织工具、记忆和流程；Agent Lightning 则提供训练基础设施，让真实 Agent Harness 产生 rollout，再将交互数据用于策略优化。

如果你只有第三方闭源 API Key、不能访问或更新模型权重，不能据此假设可通过它对该模型做强化学习。接入 OpenAI-compatible 端点与拥有可训练模型是两回事。

### v1 的三个关键组件

| 组件 | 职责 |
|---|---|
| Trainer | 连接训练和推理栈，构造样本并更新策略 |
| API Gateway | 代理模型请求，收集用于训练的交互数据 |
| Rollout Controller | 在本地或 Kubernetes 等受支持环境运行 Agent |

Agent 的工具、环境和控制流程仍参与任务。只训练一段脱离真实工具环境的最终回答，不等于复现了完整 Agent 行为。

## 2. 先判断你需要哪种优化

| 当前条件 | 更合理的起点 |
|---|---|
| 只有 API，暂无训练资源 | 先做固定评测、Prompt 和工具描述优化 |
| 有可训练模型、GPU、任务和奖励 | 评估 Agent Lightning 的 rollout 训练 |
| 任务还不能稳定运行 | 先修环境和任务链，不急着训练 |
| 没有可靠奖励函数 | 先建立奖励和独立测试集 |

可以先读本仓库 [GEPA 教程](gepa.md)，理解文本优化与权重训练的区别。二者不是互相替代的产品版本。

## 3. 环境准备和版本固定

官方 Quick Start 的最短 Calc-X 路线以一台 A100 GPU 机器和 `verl` GPU 栈为前提。本地 runner 不支持原生 Windows；Windows 用户应按官方限制使用 Linux 环境，不能保证任意 WSL GPU 配置都可用。

```bash
nvidia-smi
git --version
uv --version
git clone https://github.com/microsoft/agent-lightning.git
cd agent-lightning
git rev-parse HEAD
```

选择与准备使用的文档相匹配的发布标签或提交，记录 Git SHA、GPU 型号、显存、驱动和 CUDA 版本。不要一边使用 `stable` 文档，一边照抄 `latest` 才有的字段。

安装基础环境：

```bash
uv sync
```

GPU 训练栈需要单独安装。README 给出的 CUDA 13.0 示例是：

```bash
bash scripts/setup_verl.sh 0.8.0 cu130
```

这不是所有显卡和驱动的通用命令。先按官方 Installation 确认兼容组合；不要为试验直接升级正在提供线上服务的 GPU 主机驱动。

## 4. 跟着 Calc-X 做第一轮

从官方 Quick Start 指向的数据地址获取 Calc-X 数据，放到：

```text
examples/calc_x/data/
  train.parquet
  test.parquet
  test_mini.parquet
  sample.jsonl
```

先检查文件是否完整、训练和测试是否分离，再按当前官方示例安装依赖：

```bash
source .venv/bin/activate
uv pip install openai httpx sympy \
  "autogen-agentchat" "autogen-ext[openai]" \
  "mcp>=1.11.0,<2" mcp-server-calculator
```

运行前阅读 `examples/calc_x/run_local.sh` 及其引用配置，核对模型、下载位置、服务端口、输出目录和实验跟踪方式。准备好所需凭证，但不要把它们放进脚本提交。

```bash
examples/calc_x/run_local.sh
```

根据官方说明，该启动器会组织 Ray、`verl`/vLLM 后端、`agl-server` 和本地 Controller，再启动训练入口。网关示例端口是 8181；端口监听应按你的环境限制在受控网络。

第一次不要直接扩大数据量、并发和训练步数。先使用官方示例支持的小规模设置，观察完整 rollout 和奖励链路能否闭环。

## 5. 训练开始不等于训练有效

至少查看以下证据：

1. Controller 确实启动了 Agent，而不是空跑队列。
2. Gateway 收到了预期模型请求，训练数据能关联到对应 rollout。
3. 工具执行和最终答案正常结束，超时没有被伪装成正确结果。
4. 奖励来自可核对任务结果，而不是 Agent 自己声称成功。
5. Trainer 确实进行更新，并保存可恢复的 checkpoint。
6. 独立测试集使用相同环境和固定预算比较训练前后。

记录奖励分布、成功率、截断比例、工具错误、GPU 利用率和样本数量。训练损失下降或训练奖励上升，都不能单独证明真实任务能力提升。

## 6. 11 月的 Score Centering 示例怎么看

官方 11 月更新提供了数学推理的 Score Centering 示例，并包含 GRPO 和相关预设、低精度推理与 KV Cache 配置。这是具体实验流程，不是所有 Agent 训练默认开启的万能加速选项。

准备复现时，应按该示例单独核对模型、数据、精度、硬件、训练配置和版本。不要把示例中低精度支持概括成任意 GPU 都能运行，也不要未经对照试验就承诺更快或更准。

稳定版入门先以 Calc-X 为主；追新实验可看 `latest` 的 Score Centering 文档，但需要固定对应代码提交，并清楚标注实验条件。

## 7. 停止、清理和安全

官方 Quick Start 提示按一次 `Ctrl+C` 后等待清理完成，不要反复中断。停止后检查本次 Ray、推理、Gateway 和 Controller 进程是否退出，避免持续占用 GPU 或继续计费。

训练 Agent 可能执行代码和访问网络。使用专用训练用户、受控数据目录和资源配额；禁止带入生产 Key，也不应把全部工具轨迹、用户文档或模型输入公开上传到实验跟踪平台。

| 问题 | 先检查什么 |
|---|---|
| CUDA/算子报错 | 驱动、CUDA、PyTorch、vLLM 和 verl 组合 |
| GPU 有占用但无 rollout | Controller、任务队列和 Agent 依赖 |
| 请求成功但无训练数据 | Gateway 地址、请求路径和任务关联 |
| 奖励突然全满分 | 奖励泄漏、样本污染、评分逻辑和 reward hacking |
| 训练变好，测试变差 | 过拟合、环境差异、预算与数据泄漏 |

## 官方资料

- [Agent Lightning v1 项目](https://github.com/microsoft/agent-lightning)
- [稳定版安装](https://microsoft.github.io/agent-lightning/stable/00-installation/)
- [稳定版 Quick Start](https://microsoft.github.io/agent-lightning/stable/01-quick-start/)
- [架构与基础概念](https://microsoft.github.io/agent-lightning/stable/05-basics/)
- [最新 Score Centering 示例](https://microsoft.github.io/agent-lightning/latest/85-example-score-centering/)
