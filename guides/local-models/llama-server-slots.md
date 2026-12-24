---
title: llama-server 槽位状态查询与排队行为
description: 基于官方 API，说明 /slots 端点返回的 id 与 is_processing 字段，通过虚构快照说明排队状态
last_verified: 2026-12-24
---

# llama-server 槽位状态查询与排队行为

`llama-server` 的 `/slots` 端点（需启动时加 `--slots` 参数）用于查询当前各槽位的状态。**官方 API 返回字段为 `id`（整数）和 `is_processing`（布尔值）**，不包含 `state` 或 `active` 字段。

## 槽位状态字段说明

| 字段 | 类型 | 含义 |
|------|------|------|
| `id` | integer | 槽位编号，从 0 开始 |
| `is_processing` | boolean | `true` 表示该槽位正在处理请求；`false` 表示空闲等待 |

**注意**：`/slots` 返回的是**已分配槽位的列表**，排队中的请求不会占用槽位，因此不会出现在列表中。

## 虚构快照对照：2 槽位服务的排队情形

假设服务启动参数为 `-np 2 -c 2048`，同时发出 3 个并发请求。

### 情况一：前两个请求被接受，第三个排队中

此时 `/slots` 返回两条记录（只有 2 个槽位）：

```json
[
  {
    "id": 0,
    "is_processing": true
  },
  {
    "id": 1,
    "is_processing": true
  }
]
```

**解释**：两个槽位均被占用，`is_processing` 为 `true`；第 3 个请求因无空槽而排队，不会出现在此列表中。

### 情况二：第一个请求完成，第二个仍在处理

```json
[
  {
    "id": 0,
    "is_processing": false
  },
  {
    "id": 1,
    "is_processing": true
  }
]
```

**解释**：槽位 0 已空闲（`is_processing: false`），可接受新请求；槽位 1 仍在处理。此时排队中的第 3 个请求会被分配到槽位 0。

## 正确与错误的反例

✅ **正确**：`/slots` 返回包含 `id` 和 `is_processing` 字段的 JSON 数组

❌ **错误**：返回 `state` 字段（如 `"state": "active"`）——这是非官方文档描述的字段

❌ **错误**：返回 3 条槽位记录（当 `-np 2` 时）——排队请求不占用槽位

❌ **错误**：`is_processing` 字段类型为字符串（如 `"true"`）——应为布尔值

## 常见错误现象

| 现象 | 原因 |
|------|------|
| `/slots` 返回 404 | 启动时未加 `--slots` 参数 |
| 字段名含 `state` | 使用了非官方文档描述的字段 |
| 槽位数超过 `-np` 设置 | 模型实际限制或版本差异，以启动日志为准 |

---

[教程总目录](../教程总目录.md) · [相关教程](llama-cpp-server.md) · [官方文档](https://raw.githubusercontent.com/ggml-org/llama.cpp/master/tools/server/README.md)
