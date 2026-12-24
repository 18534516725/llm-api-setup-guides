---
title: "JSON 对象中字段缺失、null、空字符串、零值的区别与验收"
description: "理解 JSON 结构化数据中字段缺失、null、空字符串、数值零的语义差异，掌握 JSON Schema 验收方法"
last_verified: 2026-12-24
---

# JSON 对象中字段缺失、null、空字符串、零值的区别与验收

[教程总目录](../教程总目录.md) · [相关教程](api-contract-smoke-test.md) · [官方依据](https://json-schema.org/understanding-json-schema/reference/object)

## 问题背景

在处理 JSON 数据时，开发者常混淆四种看似相似的"无值"状态。这四种状态在数据库、API 契约、数据验证中有完全不同的含义，错误的处理会导致数据丢失或业务逻辑错误。本文通过对比和实例，帮助你精准识别和验收这些差异。

## 四种状态的定义与差异

### 1. 字段缺失（key absent）
对象中**根本不存在**该键。

```json
{
  "name": "Alice",
  "age": 30
}
```
上例中不存在 `email` 字段。在 Python 中访问会抛出 `KeyError`，在 JavaScript 中得到 `undefined`。

**含义**：该属性未被定义，调用方需要有默认处理逻辑。

---

### 2. null 值
键存在，但值明确设为 `null`。

```json
{
  "name": "Alice",
  "age": 30,
  "email": null
}
```
上例中 `email` 存在但为 `null`。这是有意的"空值表达"，表示该字段**已被考虑但无值**。

**含义**：属性被明确赋予"无值"状态，通常表示用户未填或数据不适用。

---

### 3. 空字符串（empty string）
键存在，值是 `""` 长度为零的字符串。

```json
{
  "name": "Alice",
  "age": 30,
  "email": ""
}
```
这是一个**有效的字符串值**，只是长度为零。在数据库中占用存储空间，程序可以安全访问。

**含义**：用户输入了空值或系统生成了空字符串（如未初始化的字符串字段）。

---

### 4. 数值零（numeric zero）
键存在，值是数字 `0`。

```json
{
  "name": "Alice",
  "age": 0,
  "balance": 0
}
```
这是一个**有效的数值**，在逻辑判断中为假但完全有效。

**含义**：属性有实际的零值，通常表示计数、金额或年龄的真实零状态。

---

## 核心区别总结表

| 状态 | 对象结构 | Python 访问 | JavaScript 访问 | 数据库存储 | 业务含义 |
|------|--------|-----------|--------------|---------|--------|
| 字段缺失 | 无键 | KeyError | undefined | （无列值） | 属性未定义 |
| null | 有键 | None | null | NULL | 明确无值 |
| 空字符串 | 有键 | "" | "" | 空字符串 | 字符串为空 |
| 零值 | 有键 | 0 | 0 | 0 | 数字零 |

---

## 实战示例

### 正确示例：API 响应

一个用户创建 API，返回用户对象。后端根据不同场景返回结构化响应：

```json
{
  "user_id": 123,
  "name": "Bob",
  "email": "bob@example.com",
  "phone": null,
  "bio": "",
  "followers_count": 0,
  "subscription_tier": "free"
}
```

**验收标准**：
- `user_id`、`name`：必须存在且有值
- `phone`：用户未提供电话，返回 `null` 而非缺失（表示已被考虑）
- `bio`：用户主动清空个人介绍，返回 `""` 而非 `null`（表示字符串为空）
- `followers_count`：确实有零个粉丝，返回 `0` 而非 `null`（真实的零）
- `subscription_tier`：存在且有值

前端解析时的正确逻辑：
```json
{
  "phone_display": "电话未设置",
  "bio_display": "用户清空了个人介绍",
  "followers_badge": "0 位粉丝",
  "subscription_info": "免费用户"
}
```

---

### 反例：常见的错误处理

```json
{
  "user_id": 123,
  "name": "Charlie",
  "email": "",
  "phone": 0,
  "bio": null,
  "followers_count": null
}
```

**问题分析**：
- `email` 用 `""` 表示，但本意是"未提供"，应该用 `null`
- `phone` 用 `0` 表示，但 `0` 是数字，不能表示"未提供"的电话号码，应该用 `null`
- `bio` 用 `null` 表示，但本意可能是"用户主动清空"，应该用 `""` 以区分（null 表示从未填写）
- `followers_count` 用 `null` 表示，但这是计数字段，应该是 `0`（表示零个粉丝）

这样混乱的设计会导致前端无法准确判断字段含义，增加 bug 风险。

---

## JSON Schema 验收清单

使用 JSON Schema 定义契约，确保数据的一致性：

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "type": "object",
  "properties": {
    "user_id": {
      "type": "integer",
      "description": "用户 ID，必须存在"
    },
    "name": {
      "type": "string",
      "description": "用户名，必须存在且非空"
    },
    "email": {
      "type": ["string", "null"],
      "description": "邮箱，可以是字符串或 null（表示未提供）"
    },
    "phone": {
      "type": ["string", "null"],
      "description": "电话，可以是字符串或 null"
    },
    "bio": {
      "type": "string",
      "description": "个人简介，必须是字符串（可为空字符串）"
    },
    "followers_count": {
      "type": "integer",
      "minimum": 0,
      "description": "粉丝数，必须是非负整数"
    }
  },
  "required": ["user_id", "name", "followers_count"],
  "additionalProperties": false
}
```

**验收步骤**：
1. 检查必需字段（`required`）是否存在
2. 检查允许 null 的字段是否只用 `null` 或字符串，不混淆
3. 检查字符串字段是否允许空字符串（若不允许，应添加 `"minLength": 1`）
4. 检查数字字段的范围约束（如 `"minimum": 0`）
5. 验证实际数据与 schema 契约的一致性

---

## 未实测范围

本文基于 JSON 规范和 JSON Schema Draft-7 标准，未实际测试具体编程语言（如 Python `json` 模块、Node.js `JSON` 对象）在处理这些边界情况的性能或异常行为。建议在集成前用目标语言验证解析行为。

---

## 相关资源

- [JSON 官方规范](https://www.json.org/)
- [JSON Schema 官方文档](https://json-schema.org/understanding-json-schema/reference/object)
- [数据验证最佳实践](https://github.com/json-schema-org/json-schema-spec)
