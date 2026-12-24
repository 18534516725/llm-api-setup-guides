---
title: Claude Code 项目 CLAUDE.md 与 .claude/rules/ 路径核查
description: 确认 CLAUDE.md 和 .claude/rules/ 文件是否被正确加载，以及怎样用 /context all 诊断路径问题、缩减上下文负担
last_verified: 2026-12-24
---

# Claude Code 项目 CLAUDE.md 与 .claude/rules/ 路径核查

每次 Claude Code 会话开始时，上下文窗口是空的。CLAUDE.md 文件和 `.claude/rules/` 中的规则文件是跨会话传递指令的主要手段。如果文件放错了路径，Claude 不会报错，只会静默忽略——症状表现为规则被遵守时好时坏，或每次都需要重新解释同一条约定。

本文聚焦路径问题的诊断与修正，不涉及 AGENTS.md、全局用户配置或组织级策略文件。

## 路径规则概览

Claude Code 支持两种项目级指令文件位置，二者等效：

```text
<项目根目录>/CLAUDE.md
<项目根目录>/.claude/CLAUDE.md
```

路径规则中的规则文件统一放在：

```text
<项目根目录>/.claude/rules/<规则文件名>.md
```

`.claude/rules/` 中的每个文件对应一组规则。文件名自定义，扩展名必须是 `.md`。规则文件支持在 frontmatter 中声明适用的文件路径模式（见下文），未声明则对全项目生效。

## 用 /context all 确认实际加载情况

新开一个会话，在项目目录下启动 Claude Code，然后输入：

```text
/context all
```

输出中找到 **Memory files** 小节，它列出了本次会话实际加载的所有指令文件。

下面给出三种典型情形，对照自己的输出判断状态：

**情形 A：CLAUDE.md 正常加载**

```text
Memory files
  ./CLAUDE.md
  ./.claude/rules/python.md
```

这表示项目根目录的 CLAUDE.md 和一条路径规则都已加载，状态正常。

**情形 B：CLAUDE.md 未出现**

```text
Memory files
  (空)
```

说明 Claude Code 在工作目录下找不到 CLAUDE.md，原因通常是启动时的工作目录不是项目根目录，或文件名大小写有误（如写成了 `claude.md`）。

**情形 C：.claude/rules/ 中的文件未出现**

```text
Memory files
  ./CLAUDE.md
```

规则文件存在但未加载，常见原因有：文件不在 `.claude/rules/` 一级目录下（误放到了子目录），或扩展名不是 `.md`。

## 最小手工核验

不需要修改真实项目，在临时目录做一次干净的验证：

**准备文件**

```text
cc-path-test/
├── CLAUDE.md
└── .claude/
    └── rules/
        └── style.md
```

CLAUDE.md 内容示例：

```text
# 项目规则

- 使用 pnpm 安装依赖
- 注释使用中文
```

style.md 内容示例（带路径作用域的 frontmatter）：

```text
---
globs: "**/*.ts"
---

TypeScript 文件必须声明返回类型。
```

**核验步骤**

在 `cc-path-test/` 目录下启动 Claude Code，输入 `/context all`。

预期成功输出（Memory files 小节包含两个文件）：

```text
Memory files
  ./CLAUDE.md
  ./.claude/rules/style.md
```

预期失败输出（文件放错路径时，例如把规则文件放到了 `.claude/style.md`）：

```text
Memory files
  ./CLAUDE.md
```

`style.md` 消失，说明路径不对。把它移入 `.claude/rules/` 子目录，重开会话再检查。

## 路径作用域（globs）的工作方式

`.claude/rules/` 中的规则文件可以在 frontmatter 里声明 `globs` 字段，限制该规则只在处理匹配路径的文件时加入上下文。这样可以避免把所有规则都堆进主 CLAUDE.md，降低每次会话的上下文负担。

```text
---
globs: "src/backend/**/*.py"
---

Python 文件必须使用四层架构：Route → Service → DAO → Models。
```

未声明 `globs` 的规则文件对全项目生效，每次都会加载，行为与 CLAUDE.md 中的内容等效。如果某条规则只与特定语言或目录相关，优先用 `globs` 限定作用域，而不是把它放到 CLAUDE.md 里。

## 上下文负担与文件拆分

CLAUDE.md 过大会降低 Claude 对结尾内容的遵从率——官方文档也明确提到这一风险。经验规则：

- 全项目通用的命名约定、工具链命令放 CLAUDE.md
- 语言或目录专属的规则移到 `.claude/rules/` 并配 `globs`
- 多步骤操作流程考虑独立的 skill 文件，不放规则文件

每次修改 CLAUDE.md 或新增规则文件后，重开会话并跑一次 `/context all`，确认变更已被加载，这是最低成本的回归检查。

## 常见路径错误速查

| 症状 | 可能原因 | 检查方法 |
|---|---|---|
| CLAUDE.md 未出现 | 工作目录不是项目根目录 | 确认 `pwd` 输出与项目根目录一致 |
| CLAUDE.md 未出现 | 文件名大小写错误 | 确认文件名为 `CLAUDE.md`（全大写） |
| rules 文件未出现 | 文件放在 `.claude/` 而非 `.claude/rules/` | 检查目录层级 |
| rules 文件未出现 | 扩展名不是 `.md` | 确认文件名以 `.md` 结尾 |
| rules 文件未出现 | 放在了 `.claude/rules/` 的子目录下 | 规则文件必须在该目录一级，不能嵌套 |

核验日期为 2026-12-24。依据公开资料编写，示例为预期结果，未做线上实测。

[官方参考](https://code.claude.com/docs/en/memory)

[相关教程](claude-code.md) · [教程总目录](../教程总目录.md)
