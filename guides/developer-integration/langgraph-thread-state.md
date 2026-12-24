---
title: "LangGraph 同一 thread_id 串话排查：检查点隔离最小实验"
description: "针对多轮对话互相带入别的会话上下文的症状，用 InMemorySaver 和两个不同 thread_id 做离线对照实验，验证检查点按线程隔离与续接的边界，并给出未传 thread_id 报错、进程重启丢检查点、PostgresSaver 超长 thread_id 等分支的判断依据与还原办法。"
last_verified: 2026-12-24
---

# LangGraph 同一 thread_id 串话排查：检查点隔离最小实验

症状通常长这样：两个用户各自和同一个编译好的图对话，第二轮开始，A 的回答里冒出了 B 上一轮说过的内容；或者反过来，你期望图记得上一轮，它却每次都从空状态开始。前者是多个会话共用了同一个 `thread_id`，后者是没配 checkpointer 或每次都换了新 `thread_id`。适用环境是已安装 `langgraph`（`pip install -U langgraph`）的 Python 项目，下面的实验不调用任何模型，离线即可跑。

原理一句话：checkpointer 按 thread 保存图状态的快照，`thread_id` 就是隔离边界。同一 `thread_id` 的多次 `invoke` 会读到之前的检查点并续接状态；换一个 `thread_id`，对图来说就是一条全新线程，看不到别的线程的状态。跨线程要共享的偏好、事实这类数据不属于检查点，官方把它归到 store 一侧，读写走 store 而不是 state。

下面的最小实验把这两件事分开验证。图只做一件事：把本轮输入追加进 `notes` 列表。状态通道用 `operator.add` 做归并，这样每次节点返回的增量会和检查点里的历史合并，能直接看出续接是否发生。

```python
"""离线对照实验：thread_id 是否隔离、是否续接检查点。"""
import operator
from typing import Annotated, TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph


class State(TypedDict):
    user: str
    notes: Annotated[list[str], operator.add]


def remember(state: State) -> dict:
    return {"notes": [state["user"]]}


builder = StateGraph(State)
builder.add_node("remember", remember)
builder.add_edge(START, "remember")
builder.add_edge("remember", END)
graph = builder.compile(checkpointer=InMemorySaver())


def run(thread_id: str, text: str) -> None:
    cfg = {"configurable": {"thread_id": thread_id}}
    graph.invoke({"user": text}, cfg)
    snapshot = graph.get_state(cfg)
    print(thread_id, "->", snapshot.values["notes"])


run("thread-a", "张三说数据库用 PostgreSQL")
run("thread-a", "第二轮追问连接池配置")
run("thread-b", "李四的会话从零开始")
```

预期结果（示例输出，字段顺序与文案以你安装的版本为准）：

```text
thread-a -> ['张三说数据库用 PostgreSQL', '第二轮追问连接池配置']
thread-b -> ['李四的会话从零开始']
```

这份输出就是排查结论的判据：`thread-a` 两次调用合出一个列表，说明检查点在同一线程内续接；`thread-b` 只剩自己那一轮，说明线程之间没有串数据。如果你的服务里两个用户的会话都落进了同一个列表，问题几乎一定在 `thread_id` 的生成逻辑上，比如把应用级常量当成了线程标识，或者从请求里透传的用户字段没有参与拼接。修法是让每个会话持有独立且稳定的 ID，切换会话即切换 `thread_id`。

如果症状是“完全不记得上一轮”，先看编译时有没有传 checkpointer。不配 checkpointer 的图不持久化任何状态，`thread_id` 也不会被使用。传了 checkpointer 但调用时没带 `thread_id`，运行时会报缺少线程标识的错误，报错文本随版本变化，不必逐字比对，确认它是配置缺失即可。还有一个容易误判的点：换用持久化后端（如 PostgresSaver、SqliteSaver）时，漏掉库的初始化建表步骤也会在第一次写检查点时失败，这类报错发生在存储层，先排查连接与建表，再回到 `thread_id` 本身。

另外几个分支值得放进排查清单。其一，`InMemorySaver`（以及文档中提到的 MemorySaver）把检查点放在进程内存里，进程重启即清空，这是设计行为而不是泄漏；需要跨重启续接时改用持久化后端，本地开发可以用文件型 SqliteSaver。其二，用 PostgresSaver 或 AsyncPostgresSaver 时 `thread_id` 存在限长列里，超长会触发数据库错误，官方建议控制在 255 字符以内，需要确定性 ID 时用 UUID 一类生成器再截断。其三，长对话的检查点会持续累积，拉高延迟和存储成本，官方的建议是定期清理旧检查点或设保留策略。其四，子图有独立的检查点命名空间，子图更新状态后父图未必立刻可见，需要跨图边界共享的数据官方建议走 store。

还原方法随实验成本递增：上面的内存实验不落盘，结束进程即恢复原状，重复执行没有残留；改用文件或数据库后端做同类实验时，给实验单独一个临时路径或临时库，出问题直接删文件或删库即可，不要拿生产连接串做实验。生产库里的历史检查点属于用户数据，清理前先确认保留策略，不建议直接删表。

判定串话根因时，只用同一份对照实验下结论：固定输入，分别只改 `thread_id` 的取值和 checkpointer 的有无，两个变量不同时动。输出里线程列表的成员就是全部证据，不涉及模型生成的文本，因此不存在把模型表现和持久化行为混为一谈的问题。

检查点之外的跨线程记忆、Agent Server 自动托管持久化这些场景本文未展开，可先看 [LangGraph 持久化与检查点](langgraph.md) 的相关章节再决定是否引入 store。本篇属于系列中的一篇，其余篇目见[教程总目录](../教程总目录.md)。

最后核验日期：2026-12-24。未实测范围：文中预期输出为示例，未在本机对具体版本逐项运行；PostgresSaver 的列长限制、SqliteSaver 的文件行为、子图命名空间的表现均依据官方文档转述，未做本地复现。官方来源：

- <https://docs.langchain.com/oss/python/langgraph/persistence>
- <https://github.com/langchain-ai/langgraph>
