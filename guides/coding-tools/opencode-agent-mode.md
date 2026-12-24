---
title: OpenCode 中 Plan 与 Build 的协作指南
description: 手动检查 Plan 与 Build 阶段职责边界与协作流程
last_verified: 2026-12-24
---

[教程总目录](../教程总目录.md) · [相关教程](opencode.md) · [官方依据](https://opencode.ai/docs/agents/)

# OpenCode 中 Plan 与 Build 的协作指南

在 OpenCode 中，Plan 与 Build 是两个职责分离的阶段。Plan 负责分析需求、制定计划，Build 负责具体实施。读者可依据本指南在纸面上复核协作流程是否合规。

## 协作原则

Plan 与 Build 的分工取决于用户设置，且 Plan 阶段**不会自动执行代码修改**。Build 阶段也不会跳过 Plan 直接行动。

### Plan 阶段动作

Plan 阶段应完成：
- 阅读需求文档与上下文
- 列出功能点与验收条件
- 制定实施步骤
- 输出可检查的清单

Plan 阶段禁止：
- 修改任何源文件
- 添加或删除依赖
- 执行构建命令
- 假设性实现细节（如"我猜应该加缓存"）

### Build 阶段动作

Build 阶段应完成：
- 依据 Plan 的清单逐项实施
- 检查每一项是否达成
- 验证边界条件与异常场景
- 输出可复现的验证结果

## 示例场景

**假设**：用户需要为前端项目添加"空状态"组件。Plan 阶段输出如下：

1. **验收清单**
   - 组件接收 `title` 与 `description` 两个必填 props
   - 默认显示占位图标，支持 `iconType` 自定义
   - 有 `onAction` 回调，点击按钮时触发
   - 适配暗色主题

2. **实施步骤**
   - 创建 `EmptyState.tsx` 组件文件
   - 定义 `EmptyStateProps` 接口
   - 使用 Ant Design 的 `Empty` 组件作为基础
   - 添加自定义样式类 `empty-state-wrapper`

3. **避免过度改动**
   - 不修改现有组件结构
   - 不引入新状态管理逻辑
   - 不添加未声明的 props（如 `onRefresh`）

**关键检查点**：Plan 阶段若提出"建议同时重构所有页面的空状态使用方式"，属于过度改动；应限定在本次需求范围内。

## 反例说明

**反例一**：Plan 阶段直接修改样式文件<br>
Plan 阶段输出："已在 `global.css` 添加 `.empty-state` 样式"——这属于违规，Plan 阶段不得修改任何文件。

**反例二**：Build 阶段跳过验收<br>
Build 阶段直接创建组件，未对照 Plan 的清单逐项检查。正确做法是：实施前确认清单中的每项是否已覆盖。

## 验收检查表

执行完 Build 后，纸面复核 checklist：
- [ ] Plan 的每一项功能点已实现
- [ ] 没有 Plan 阶段未说明的额外改动
- [ ] 所有 Props 有类型定义
- [ ] 注释说明"为什么"而非"是什么"
- [ ] 未修改未涉及的现有功能

> 本指南基于 OpenCode 的假设性说明，所有示例未经实测。
