---
title: "Codex config.toml 中 model_provider 与 model_providers 键名必须一致"
description: "核验日期 2026-12-24。讲解 Codex 配置里 model_provider 字符串值与 [model_providers.xxx] 表名的对应关系，含对照表、正例与反例，并标注未实测范围。"
last_verified: 2026-12-24
---

# Codex config.toml 中 model_provider 与 model_providers 键名必须一致

[教程总目录](../教程总目录.md) · [相关教程](codex-cli.md) · [官方依据](https://developers.openai.com/codex/config-reference/)

Codex 的 `config.toml` 中，`model_provider` 决定当前使用哪一套模型提供方的连接配置，而 `[model_providers.<名称>]` 表则定义了这些提供方的具体参数。二者之间靠**名称字符串精确匹配**关联：`model_provider` 写什么，`model_providers` 下面就必须有一张同名的表。

本文只讨论你自定义的 provider，配置里只涉及 `model_provider` 和 `model_providers` 两个字段，不涉及 `service_id` 或 `apps`。

## 匹配规则

```toml
# 示例：匹配的写法
model_provider = "myapi"

[model_providers.myapi]
base_url = "https://api.example.com/v1"
env_key = "MY_API_KEY"
```

`model_provider = "myapi"` 是一个字符串值，TOML 解析后得到 `myapi`；`[model_providers.myapi]` 中的 `myapi` 是表名。两者完全相等时才构成引用关系。

常见的失配类型：

| model_provider 值 | model_providers 表名 | 是否匹配 | 说明 |
|---|---|---|---|
| `"myapi"` | `myapi` | ✅ 匹配 | 精确相等 |
| `"myapi"` | `my_api` | ❌ 不匹配 | 下划线 vs 无下划线 |
| `"myapi"` | `MyApi` | ❌ 不匹配 | 大小写敏感，TOML 键名区分大小写 |
| `"myapi"` | `"myapi"`（带引号表名） | ✅ 匹配 | 引号只影响 TOML 写法，键值仍是 `myapi` |
| `"my_api"` | `myapi` | ❌ 不匹配 | 值与表名互换位置同样不匹配 |

## 反例：典型的不匹配写法

```toml
# 反例：值与键名不一致
model_provider = "myapi"

[model_providers.my_api]
base_url = "https://api.example.com/v1"
env_key = "MY_API_KEY"
```

这里 `model_provider` 引用的是 `myapi`，但实际定义的表叫 `my_api`。按名称匹配规则，这个引用找不到对应的提供方配置。本文**不推断**未匹配时 Codex 的具体运行行为（是报错、回退默认，还是静默失败），仅确认一件事：配置关系本身不成立，Codex 无法从这两处拿到一致的配对。

注意 TOML 里没有任何机制会自动做大小写折叠或下划线归一化，`myapi`、`my_api`、`MyApi` 是三个不同的键。

## 手工排查步骤

1. 用文本编辑器打开 `config.toml`，先确认你只关心自定义 provider。
2. 找到 `model_provider` 行，复制它的字符串值（不含引号）。
3. 向下找 `[model_providers.<名称>]`，逐字比对 `<名称>` 与第 2 步的值。
4. 检查三类常见差异：大小写、下划线/连字符、空格（`"myapi "` 这类尾随空格也会导致不匹配）。
5. 确认 `[model_providers.myapi]` 表体内确实写了你需要的字段（如 `base_url`、`env_key`），避免"表名对了但配置不全"的另一种失配。

## 核验范围说明

- **核验日期**：2026-12-24，以上 TOML 语法与匹配规则为文档描述性内容。
- **未实测范围**：本文未在本地运行 Codex 验证未匹配时的报错文案或行为；示例仅为 TOML 片段，非完整配置文件。
- 对概念性说明（`model_provider` 与 `model_providers` 的作用），建议结合[官方配置参考](https://developers.openai.com/codex/config-reference/)与配置基础、进阶配置文档交叉确认。

**下一步**：修正不匹配后，可用 `codex --config` 或对应配置检查方式确认加载结果；若仍有疑问，回到[相关教程](codex-cli.md)查看 CLI 侧的配置加载路径。
