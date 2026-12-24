---
title: "Pydantic AI 单元测试：TestModel 不会自动隔离外部工具调用"
description: "订单工具回归测试计划：模型替身与网络工具替身必须分开 mock，TestModel 只替换 LLM 不阻止 HTTP"
last_verified: 2026-12-24
---

# Pydantic AI 单元测试：TestModel 不会自动隔离外部工具调用

[教程总目录](../教程总目录.md) · [相关教程](pydantic-ai.md) · [官方依据](https://ai.pydantic.dev/testing/)

Pydantic AI 的 `TestModel` 和 `FunctionModel` 是为单元测试设计的模型替身，它们让你无需真实 LLM 调用就能测试 agent 逻辑。但很多开发者会误认为使用 `TestModel` 后，agent 的所有外部依赖（如 HTTP 请求、数据库查询）都会被自动隔离。**实际上 TestModel 只替换模型响应，不会阻止工具函数中的真实网络请求。**

## 为什么需要分别处理模型替身和工具替身

假设你有一个订单查询 agent，它注册了 `get_order_status` 工具，该工具会向真实 API 发送 HTTP 请求。当你用 `TestModel` 测试时：

```python
from pydantic_ai import Agent
from pydantic_ai.models.test import TestModel

agent = Agent('openai:gpt-4', tools=[get_order_status])

# 使用 TestModel 替换模型
test_model = TestModel()
result = agent.run_sync('查询订单 12345', model=test_model)
```

此时 `TestModel` 会返回预设的模型响应（如 "正在查询订单 12345"），但如果模型决定调用 `get_order_status` 工具，**该工具仍会向真实 API 发送请求**。这违背了单元测试的隔离原则，会导致：

- 测试依赖外部服务可用性，不稳定
- 可能产生真实副作用（如创建订单、扣费）
- 测试速度慢，无法离线运行

**正确做法**是同时 mock 模型和工具的外部依赖：

```python
from unittest.mock import patch
from pydantic_ai.models.test import TestModel

# 1. 替换模型
test_model = TestModel()

# 2. 替换工具中的网络请求
with patch('requests.get') as mock_get:
    mock_get.return_value.json.return_value = {
        'order_id': '12345',
        'status': 'shipped'
    }
    result = agent.run_sync('查询订单 12345', model=test_model)
```

## 订单工具回归测试计划

假设我们有一个订单 agent，注册了三个工具：`get_order_status`（HTTP 查询）、`cancel_order`（HTTP POST）、`calculate_refund`（本地计算）。以下是完整的测试矩阵：

| 测试场景 | TestModel 行为 | 需要额外 mock 的内容 | 验证点 |
|---------|---------------|-------------------|-------|
| 查询成功 | 返回 "订单已发货" | `requests.get` 返回 `{"status": "shipped"}` | agent 解析并返回友好文案 |
| 查询失败（404） | 返回 "订单不存在" | `requests.get` 抛出 `HTTPError(404)` | agent 捕获异常并提示用户 |
| 取消成功 | 返回 "已提交取消" | `requests.post` 返回 `{"success": True}` | agent 确认取消并记录日志 |
| 取消失败（已发货） | 返回 "无法取消" | `requests.post` 返回 `{"error": "shipped"}` | agent 拒绝操作并说明原因 |
| 退款计算（纯本地） | 返回 "退款 50 元" | 无需 mock（无外部依赖） | 验证 `calculate_refund` 逻辑正确 |
| 工具调用顺序 | 先查询后取消 | mock 两个 HTTP 请求的调用顺序 | 确保 agent 先确认状态再取消 |

## 失败案例：只用 TestModel 不 mock 工具

```python
# ❌ 错误：TestModel 不会阻止真实请求
def test_query_order_wrong():
    test_model = TestModel()
    # 假设 get_order_status 内部调用 requests.get('https://api.example.com/orders/12345')
    result = agent.run_sync('查询订单 12345', model=test_model)
    # 此时会发送真实 HTTP 请求！
    # 如果 API 不可用，测试会失败
    # 如果 API 返回意外数据，断言会失败
```

**为什么会失败？**

1. `TestModel` 只控制 LLM 的文本输出，不控制工具执行
2. 当模型决定调用工具时，Pydantic AI 会执行真实的 Python 函数
3. 函数内的 `requests.get` 是真实调用，没有被拦截

**如何判断需要 mock？**

- 工具函数有 `import requests` / `import httpx`：必须 mock HTTP
- 工具函数有 `db.query()` / `session.execute()`：必须 mock 数据库
- 工具函数只做计算（如 `sum()` / `datetime.now()`）：通常不需要 mock

## 正确案例：分别替换模型和工具

```python
from unittest.mock import patch, MagicMock
from pydantic_ai.models.test import TestModel

def test_query_order_correct():
    # 1. 替换模型
    test_model = TestModel(
        custom_result_text='订单 12345 状态：已发货'
    )

    # 2. 替换工具中的 HTTP 请求
    with patch('your_module.requests.get') as mock_get:
        # 模拟成功响应
        mock_response = MagicMock()
        mock_response.json.return_value = {
            'order_id': '12345',
            'status': 'shipped',
            'tracking': 'SF123456'
        }
        mock_response.status_code = 200
        mock_get.return_value = mock_response

        # 3. 执行测试
        result = agent.run_sync('查询订单 12345', model=test_model)

        # 4. 验证
        assert 'shipped' in result.data or '已发货' in result.data
        mock_get.assert_called_once_with(
            'https://api.example.com/orders/12345',
            headers={'Authorization': 'Bearer token'}
        )
```

这个测试完全离线运行，快速且可重复。

## 下一步建议

1. **区分测试层级**：单元测试用 `TestModel` + mock，集成测试用真实模型和测试环境 API
2. **封装工具依赖**：将 HTTP 客户端作为依赖注入，方便测试时替换
3. **使用 pytest-mock**：比 `unittest.mock` 更简洁的 pytest fixture
4. **记录工具调用**：在测试中验证模型是否按预期调用了正确的工具和参数

**未实测范围**：本文案例基于 Pydantic AI 文档和通用 Python mock 模式编写，具体项目中的工具实现可能不同。核验日期：2026-12-24。
