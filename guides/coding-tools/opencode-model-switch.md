---
title: "OpenCode 中模型选择器 /models 的可见性规则"
description: "说明 /models 列表的可见性判定逻辑，以及为何某些模型不会出现在选择器中。"
last_verified: 2026-12-24
---

# OpenCode 中模型选择器 /models 的可见性规则

[教程总目录](../教程总目录.md) · [相关教程](opencode.md)

## 核心规则

`/models` 选择器只显示同时满足以下两个条件的模型：

1. 模型未被禁用（配置中无 `disabled: true`）。
2. 模型所属 Provider 在当前项目中可用（凭证有效且已连接）。

模型在目录中存在，不代表它一定出现在选择器里。选择器的显示结果取决于运行时的 Provider 状态，而非模型本身是否被配置。

## 可复现示例

以下操作不修改任何真实配置，仅作纸面演示。

假设存在两个 Provider：`provider-a` 和 `provider-b`，它们都支持同一名为 `claude-sonnet-5-5` 的模型。

**情形一：Provider 可用，模型可见**

在 `opencode.jsonc` 中指定：

```jsonc
{
  "model": "provider-a/claude-sonnet-5-5"
}
```

若 `provider-a` 已连接且凭证有效，则 `/models` 中会显示 `provider-a/claude-sonnet-5-5` 和 `provider-b/claude-sonnet-5-5`（如果 `provider-b` 也可用）。

**情形二：Provider 不可用，模型隐藏**

若 `provider-a` 未连接（缺少 API Key 或未授权），则 `provider-a/claude-sonnet-5-5` 不会出现在 `/models` 中，即使配置文件中明确指定了它。

**验证步骤：**

```bash
# 单次运行指定模型（不改变配置）
opencode run --model provider-a/claude-sonnet-5-5 "echo hello"

# 切换另一 Provider 的同名模型
opencode run --model provider-b/claude-sonnet-5-5 "echo hello"
```

`--model` 参数仅对当次运行生效，不修改持久配置。

## 模型消失的排查步骤

1. **检查 Provider 状态**<br>
   进入 Providers 界面，确认对应 Provider 是否显示"已连接"。Provider 不可用是模型消失的最常见原因。

2. **检查禁用配置**<br>
   在 `opencode.jsonc` 中查找类似配置：
   ```jsonc
   {
     "providers": {
       "provider-a": {
         "models": {
           "claude-sonnet-5-5": {
             "disabled": true
           }
         }
       }
     }
   }
   ```
   若存在 `"disabled": true`，该模型将从选择器中隐藏。

3. **检查环境变量**<br>
   `OPENCODE_DISABLE_FREE_MODELS=1` 仅影响 ID 以 `opencode` 或 `opencode-go` 开头的免费模型，不影响 `provider-a/` 或 `provider-b/` 前缀的模型。

4. **核对模型 ID 格式**<br>
   选择器使用 `provider_id/model_id` 格式。ID 中的大小写、连字符和版本号必须与目录完全一致。建议从 `/models` 列表中直接选取，而非手动输入。

## 注意事项

- 模型配置和 Provider 凭证是项目级的，每个项目需单独配置。
- `/models` 选定的模型只影响当前会话，不写入 `opencode.jsonc`。
- 默认模型通过 `opencode.jsonc` 中的 `model` 字段设置，但前提是该模型在当前项目中可见。

[教程总目录](../教程总目录.md) · [相关教程](opencode.md) · [官方文档](https://opencode.ai/docs/models/)
