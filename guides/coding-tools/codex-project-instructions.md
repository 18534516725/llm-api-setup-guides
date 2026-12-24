---
title: "Codex AGENTS.md 加载路径验证"
description: "验证 Codex 从全局到项目级 AGENTS.md 文件的加载路径与合并顺序"
last_verified: 2026-12-24
---

# Codex AGENTS.md 加载路径验证

Codex 启动时按从项目根目录到当前工作目录的顺序，逐级检查 `AGENTS.override.md`、`AGENTS.md` 及配置中指定的备用文件名。后加载的文件内容追加到指令链末尾，因此更接近当前目录的文件具有更高优先级。

本文聚焦一个明确可复现的症状：**从子目录启动时，该目录的 `AGENTS.override.md` 是否被加载**。

## 验证步骤

在临时目录创建测试结构：

```bash
mkdir -p ~/test-codex-agents/{services/payments,search}
cd ~/test-codex-agents
```

创建项目根指令文件：

```bash
cat > AGENTS.md << 'EOF'
## 项目约定
- PR 前运行 `npm run lint`
EOF
```

在 `services/payments` 创建覆盖文件：

```bash
mkdir -p services/payments
cat > services/payments/AGENTS.override.md << 'EOF'
## Payments 规则
- 使用 `make test-payments` 替代 `npm test`
EOF
```

执行验证命令：

```bash
codex --ask-for-approval never "Summarize the current instructions."
```

**预期行为（在 `~/test-codex-agents/services/payments` 目录下）：**
- 输出应包含 `项目约定` 和 `Payments 规则` 两段内容
- 顺序应为：先项目根 `AGENTS.md`，再当前目录 `AGENTS.override.md`

**对照组（在 `~/test-codex-agents/search` 目录下）：**
- 仅包含 `项目约定`，因为该目录既无 `AGENTS.md` 也无 `AGENTS.override.md`

## 常见故障

**症状：** 从 `services/payments` 启动时，输出缺少 `Payments 规则`。

**排查命令：**

```bash
cd services/payments
ls -la
cat AGENTS.override.md
```

确认文件存在且非空。Codex 不加载空文件（0 字节）。若文件内容正确但仍不生效，检查 Codex 是否运行在正确的项目根目录（通常为 Git 仓库根目录）。

## 官方说明

Codex 指令文件发现机制：<https://developers.openai.com/codex/guides/agents-md/><br>
官方仓库：<https://github.com/openai/codex><br>
相关教程：[codex-cli.md](./codex-cli.md)<br>
[教程总目录](../教程总目录.md)
