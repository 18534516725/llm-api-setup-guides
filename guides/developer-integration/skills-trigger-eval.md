---
title: Agent Skills SKILL.md 手动检查指南
description: 验收 GitHub 中文开发手册中 SKILL.md 文件格式与内容的完整指南
last_verified: 2026-12-24
---

[教程总目录](../教程总目录.md) · [相关教程](../basics/agent-skills.md) · [官方依据](https://agentskills.io/specification)

# Agent Skills SKILL.md 手动检查指南

本指南用于手动核查 Agent Skills 的 SKILL.md 文件是否符合官方规范。检查分为名称规范、文件位置、内容结构三部分。

## 一、name 字段与目录名一致性检查

SKILL.md 中 `name` 字段的值必须与所在目录名完全一致。格式要求为：长度 1 至 64 个字符，仅允许小写英文字母、数字和单连字符 `-`，不可首尾使用连字符，也不可出现连续连字符。

**正确示例（假设目录名为 `pdf-parse`）：**
```
name: pdf-parse
```

**错误示例 1（大写字母）：**
```
name: PDF-Parse
```
> 假设该写法大小写混用，不符合仅小写规则。

**错误示例 2（连字符位置错误）：**
```
name: -pdf-parse
```
> 假设该写法以连字符开头，违反不可首尾连字符规则。

**错误示例 3（连续连字符）：**
```
name: pdf--parse
```
> 假设该写法包含连续两个连字符，违反单连字符规则。

**错误示例 4（与目录名不一致）：**
```
name: pdf-parse-  # 目录名为 pdf-parse
```
> 假设该写法末尾多了一个连字符，与目录名不匹配。

## 二、文件位置验证

SKILL.md 必须位于技能对应的子目录中，且目录名需与 name 字段值相同。例如：

- 目录 `pdf-parse/` 内必须包含 `SKILL.md`
- 目录 `PDF-Parse/` 内的 `SKILL.md` 无效（目录名本身已违规）

## 三、内容结构检查

SKILL.md 无需特定的 YAML 头部格式，但内容应准确描述技能用途。语法合规不等于技能一定能被成功触发，具体能否生效取决于调用方实现。

---

所有检查项均基于官方规范，示例均为假设性说明，未经实测验证。
