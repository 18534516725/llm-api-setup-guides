---
title: "LangChain 消息还原后 usage_metadata 变成 None？对照 1.9.7 和 1.9.8"
description: "用隔离环境复现 AIMessage 字典还原时用量字段错位，区分原始响应缺值、消息转换和历史记录问题。"
last_verified: 2026-12-29
---

# LangChain 消息还原后 usage_metadata 变成 None？对照 1.9.7 和 1.9.8

同一条消息，写入前能读到 17 个 Token，转成字典再还原后却读到 `None`。如果你在保存对话、恢复线程或汇总用量时遇到这个现象，先检查 `additional_kwargs`。在下面的 1.9.7 样例中，计数还在，只是落到了另一个位置。

## 用一条消息隔离问题

把以下内容保存为 `roundtrip.py`。这里手工构造输入 12、输出 5 的消息，无需模型、密钥或数据库。先对序列化结果做断言，再将同一份字典交回 LangChain，便于判断变化发生在哪一步。

```python
from importlib.metadata import version
from langchain_core.messages import AIMessage, convert_to_messages

usage = {"input_tokens": 12, "output_tokens": 5, "total_tokens": 17}
before = AIMessage(content="ok", usage_metadata=usage)
payload = before.model_dump()
assert payload["usage_metadata"] == usage
after = convert_to_messages([payload])[0]
print(version("langchain-core"))
print("field:", after.usage_metadata)
print("nested:", after.additional_kwargs.get("usage_metadata"))
```

在已安装 uv 和 Python 3.12 的环境里，从脚本目录运行这两条命令。首次执行可能需要下载依赖。两个版本分别装在隔离环境里，不用改业务项目的依赖文件。

```bash
uv run --isolated --no-project --python 3.12 --with "langchain-core==1.9.7" python roundtrip.py
uv run --isolated --no-project --python 3.12 --with "langchain-core==1.9.8" python roundtrip.py
```

## 实际运行结果

下表把完整计数字典简写为“12 入、5 出、共 17”。两轮的输入断言都通过了。

| langchain-core | field，即消息的直接属性 | nested，即附加字段中的同名值 |
|---|---|---|
| 1.9.7 | None | 12 入、5 出、共 17 |
| 1.9.8 | 12 入、5 出、共 17 | None |

1.9.8 在转换时先确定消息类型，再把该类型已声明的字段交给构造函数。这个变化可以解释为什么相同的顶层字典在两版里读出了不同结果。检查部署版本时请看 `langchain-core`，只记录外层应用版本不够。

## 旧记录该怎么核对

1. 如果第一条断言就失败，先看持久化前的消息是否有用量。原始记录没有计数时，更新转换函数无法补出实际消耗。
2. 如果顶层有值，转换后却只有嵌套位置有值，在测试环境对照这两个版本，再检查实际运行进程加载的包。
3. 如果历史数据写入时就只有嵌套值，另取脱敏副本回放。上面的实验从顶层字段开始，不能据此推断升级会自动迁移历史数据。

汇总时不要把两个位置的数字相加。同一条消息若两处同时有值，先比对是否相同，遇到冲突就保留原记录并单独标记。缺值与零消耗也应分开统计。排查字段位置只需保留字段名和模拟计数，无需导出用户对话。

## 核对来源与延伸阅读

- [langchain-core 1.9.8 发布记录](https://github.com/langchain-ai/langchain/releases/tag/langchain-core%3D%3D1.9.8)
- [消息字段修复与测试](https://github.com/langchain-ai/langchain/pull/42696)
- [1.9.8 消息转换源码](https://github.com/langchain-ai/langchain/blob/langchain-core%3D%3D1.9.8/libs/core/langchain_core/messages/utils.py)
- [LangChain 接入教程](langchain.md) · [教程总目录](../教程总目录.md)
