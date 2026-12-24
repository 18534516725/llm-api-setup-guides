---
title: "git worktree list --porcelain 状态识别指南"
description: "纯手工判读 git worktree list --porcelain 输出中的 branch、detached、locked 状态，无需删除或修改命令"
last_verified: 2026-12-24
---

# git worktree list --porcelain 状态识别指南

[教程总目录](../教程总目录.md) · [相关教程](codex-cli.md) · [官方依据](https://git-scm.com/docs/git-worktree)

`git worktree list --porcelain` 的输出格式固定，适合脚本解析，但人工判读时容易混淆各种状态标记。本文只教你怎么**看**，不涉及任何修改操作。

## 输出结构

每份 worktree 占用一个块，以空行分隔。每个块包含：

| 字段 | 含义 |
|------|------|
| `worktree` | 工作目录绝对路径 |
| `HEAD` | 当前提交哈希 |
| `branch` | 分支名（仅主工作树有）或 `(head detached)` |
| `detached` | 存在此字段表示分离 HEAD 状态 |
| `locked` | 存在此字段表示被锁定 |
| `reason` | 锁定原因（跟在 `locked` 后） |

## 正确示例：两个典型工作树

```text
/worktrees/feature-branch
HEAD 4a7d2e1b3c8f9a0e1d2c3b4a5f6e7d8c9b0a1f2e
branch refs/heads/feature-branch

/worktrees/release-v2
HEAD a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0
detached
locked
reason user locked this worktree for safety
```

**判读：**

1. **第一个工作树**（`/worktrees/feature-branch`）
   - `HEAD` 指向 `4a7d...`
   - `branch` 字段存在且值为 `refs/heads/feature-branch`
   - **结论**：这是 `feature-branch` 分支的普通工作树

2. **第二个工作树**（`/worktrees/release-v2`）
   - `HEAD` 指向 `a1b2...`
   - 有 `detached` 字段（无值）
   - 有 `locked` 字段及 `reason` 行
   - **结论**：这是 HEAD 分离状态 + 被锁定的工作树

## 常见歧义与错误判读

### 反例：把 `branch` 字段当作普通文本

错误做法：看到 `branch` 字段就认为是主工作树

```text
/worktrees/some-dir
HEAD 1234567890abcdef1234567890abcdef12345678
branch refs/heads/main
detached
```

**正确判读**：即使有 `branch` 字段，只要同时出现 `detached` 字段，就是**分离 HEAD 状态**。`branch` 字段在此处是历史遗留，实际状态以 `detached` 为准。

### 反例：忽略空行分隔符

`--porcelain` 输出中，**空行是块边界**。如果跳过空行，会把下一个 worktree 的 `HEAD` 误认为是上一个的。

## 未实测范围

- `--porcelain -z`（以 null 分隔）格式未验证
- 多级嵌套符号引用（如 `refs/heads/feature/xxx`）的显示细节
- 3.0+ 版本新增字段兼容性

> 核验日期：2026-12-24
