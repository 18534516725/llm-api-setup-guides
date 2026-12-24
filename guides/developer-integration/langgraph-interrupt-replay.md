---
title: "LangGraph 中断恢复导致节点重跑与副作用重复的排查教程"
description: "讲解 interrupt 恢复会重跑节点开头、interrupt 前副作用必须幂等的原因，并给出纸面推演步骤与排查顺序。"
last_verified: 2026-12-24
---

# LangGraph 中断恢复导致节点重跑与副作用重复的排查教程

## 问题

图中节点调用 `interrupt()` 暂停等待审批。用户之后用 `Command(resume=...)` 恢复执行时，节点函数会从头重跑，位于 `interrupt()` 之前的代码会再次执行一次。若这些代码包含外部 API 调用、发邮件、写数据库等副作用，就会产生重复操作。

官方文档明确说明：恢复时节点从头重新开始，`interrupt()` 之前的代码会再执行一遍；同时要求 interrupt 前的副作用必须是幂等的。

## 纸面复现步骤

以下不实际运行，只推演一遍。

1. 准备一个节点 `approval_node`，顺序为：先调用 `send_email(state)`，再调用 `approved = interrupt("是否批准？")`，最后返回结果。
2. 构建图，使用 `InMemorySaver` 作 checkpointer，`config` 固定 `thread_id="thread-1"`。
3. 第一次调用 `graph.invoke({"input": ...}, config=config, version="v2")`：节点执行 `send_email`（副作用第一次），随后 `interrupt` 暂停，返回的 `result.interrupts` 中能看到审批值。
4. 调用 `graph.invoke(Command(resume=True), config=config, version="v2")`：节点从头重跑，`send_email` 再执行一次（副作用第二次），`interrupt()` 处拿到 `True` 继续返回。

预期现象：邮件发了两封。对照失败反例：若把副作用改成幂等操作（比如按业务单号先查询再创建），第二次调用应直接跳过，邮件仍只有一封。

## 排查与修复

- 先在节点内 `interrupt()` 之前打日志或加计数器，确认副作用函数被调用了几次，区分"节点重跑"与"图被重复 invoke"两种原因：重跑时同一 thread 下副作用在恢复后再次出现；重复 invoke 则 `interrupts` 又会返回一次。
- 修复方向是让 interrupt 前的副作用幂等：用业务唯一键去重、先查后写，或把副作用挪到 interrupt 之后。注意官方要求不要把 `interrupt()` 包在 try/except 里，也不要在节点内重排 interrupt 的位置。
- `response_schema`（需要 `langgraph>=1.2.12`）可以约束 resume 值的类型，但不解决副作用重复问题，两者不要混淆。

核验日期为 2026-12-24。依据公开资料编写，示例为预期结果，未做线上实测。

[官方参考](https://docs.langchain.com/oss/python/langgraph/interrupts)

[相关教程](langgraph.md) · [教程总目录](../教程总目录.md)
