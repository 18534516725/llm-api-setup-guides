---
title: "llama-server 工具调用输出成纯文本时的聊天模板排查"
description: "针对 OpenAI 兼容接口返回的 tool_calls 变成 message.content 纯文本的问题，给出用 /props 读模板能力、用 --skip-chat-parsing 与 --chat-template 做对照的排查路径、失败分支与还原方法。"
last_verified: 2026-12-24
---

# llama-server 工具调用输出成纯文本时的聊天模板排查

症状通常是这样出现的：客户端按 OpenAI 聊天补全格式把 `tools` 数组发给 `llama-server`，模型明明给出了调用意图，返回的 JSON 里却没有 `tool_calls` 字段，调用内容以 `<tool_call>` 之类的文本原样躺在 `message.content` 里，客户端的函数分发逻辑因此拿不到任何东西。

适用环境：通过 `llama-server` 以 OpenAI 兼容接口提供推理，且请求中携带 `tools`。本文只讨论模板与解析层面的原因，不涉及量化精度或显存问题，也不与其它推理后端比较。所有命令与输出均为按官方文档构造的示例，本文未做实测。

## 最短路径

先启动服务：

```bash
llama serve -hf ggml-org/Qwen3.5-0.8B-GGUF
```

然后读模板能力。GET `/props` 返回对象里带有 `chat_template`（模型自带的 Jinja2 模板原文）和 `chat_template_caps`（模板能力集）。用下面这条命令确认服务端实际加载的模板是什么：

```bash
curl -s http://127.0.0.1:8080/props | python3 -c "import sys,json; p=json.load(sys.stdin); print(p.get('chat_template')); print(p.get('chat_template_caps'))"
```

预期输出是模板源码片段与能力字段。如果 `chat_template` 为空，或者换成了与模型不匹配的模板，这就是第一个嫌疑点：请求里的工具定义没有被渲染进提示词，模型只能自由发挥，输出自然落到普通文本里。

## 用一条 Python 程序固化对照

把判断写成可重复运行的程序，比肉眼盯着响应可靠。程序只做两件事：发一次带 `tools` 的请求，打印响应里是否出现 `tool_calls`，同时打印 `content` 的前若干字符。

```python
import json
import urllib.request

payload = {
    "model": "default",
    "messages": [{"role": "user", "content": "查一下北京现在的气温"}],
    "tools": [{
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "查询指定城市的实时气温",
            "parameters": {
                "type": "object",
                "properties": {"city": {"type": "string"}},
                "required": ["city"],
            },
        },
    }],
    "tool_choice": "auto",
}

req = urllib.request.Request(
    "http://127.0.0.1:8080/v1/chat/completions",
    data=json.dumps(payload).encode("utf-8"),
    headers={"Content-Type": "application/json"},
)
with urllib.request.urlopen(req, timeout=120) as resp:
    body = json.load(resp)

msg = body["choices"][0]["message"]
print("has_tool_calls:", bool(msg.get("tool_calls")))
print("content_head:", (msg.get("content") or "")[:200])
```

`has_tool_calls` 为 False 且 `content_head` 里出现工具调用语法，就是本文讨论的故障。前提是客户端确实走了 `/v1/chat/completions`，而不是把工具定义拼进 user 消息再走原始补全接口，后一种用法服务端不会做工具解析。

## 三种根因的区分办法

第一，模板本身不支持工具。`--jinja` 默认开启，服务端默认从模型元数据取 Jinja 模板。如果 GGUF 元数据缺失或被转换工具剥离，可以用 `--chat-template` 显式指定内置模板名（如 `chatml`），或用 `--chat-template-file` 指向从模型仓库取回的模板文件。注意文档写明的限制：不启用 `--jinja` 时，`--chat-template` 只接受常用内置模板名；指定前缀或后缀参数会使模板被禁用。换用一个与模型训练格式不符的内置模板，可能让症状从“文本泄漏”变成“答非所问”，所以模板名要与模型家族的官方格式对应。

第二，解析器被显式关掉。`--skip-chat-parsing` 会强制使用纯内容解析器，文档原文说明其后果：模型的一切输出都进入 content 区，包括推理与工具调用。如果你接手的是一份带历史参数的启动脚本，先在进程命令行里搜这个开关。对照方法是去掉它重启，再跑上面的 Python 程序。

第三，提示词缺了工具选择的引导。`--prompt-hints` 默认为 `on`，作用是向聊天提示加入工具选择的提示。如果有人为了缩短提示把它关成 `off`，小参数模型更容易把调用写成文本。把它恢复为默认后再对照一次。

三种根因的区分依据分别是 `/props` 的模板字段、启动参数里是否出现 `--skip-chat-parsing`、以及 `--prompt-hints` 的取值，互不重叠，逐项排除即可，不需要猜。

## 失败分支与还原

如果换模板后接口直接报错，先看 `/props` 里的 `chat_template_caps`：其中 `reasoning_effort_rejected` 列出模板会拒绝的取值，这类拒绝以 400 响应返回。`--chat-template-kwargs` 要求传入合法 JSON 对象字符串，格式不对会在模板解析阶段出错。

还原方法很简单：上述所有开关都可以从启动命令中删除，不落盘、不改模型文件。唯一会留下痕迹的是 `--chat-template-file` 指向的外部模板文件，删除该文件路径引用即可回到默认行为。

若全部排查后 `tool_calls` 仍然缺失，收窄结论的边界：这可能是该量化模型在本地硬件上的能力问题，而不是服务端配置问题，此时应换模型验证而不是继续堆参数。服务器的路由、接口清单与更多模板参数，见站内 [llama-cpp-server](llama-cpp-server.md) 一文，教程系列入口在 [教程总目录](../教程总目录.md)。

最后核验日期：2026-12-24。未实测范围：本文未运行任何服务或请求，所有命令、响应字段含义均转述自官方文档；具体模型在各硬件上的工具调用成功率、量化影响与性能数据未做验证。

官方来源：

- <https://github.com/ggml-org/llama.cpp>
- <https://raw.githubusercontent.com/ggml-org/llama.cpp/master/tools/server/README.md>
