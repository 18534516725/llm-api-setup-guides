---
title: "MCP stdio 服务器把日志写进 stdout 导致客户端解析失败：复现与分流做法"
description: "针对自研 MCP stdio 服务器在客户端连接时报 JSON 解析错误或静默无响应的问题，给出一组用本地管道即可复现 stdout 污染的最小脚本和对照命令，说明如何把日志切到 stderr、如何检查消息不含内嵌换行，以及失败分支与清理还原步骤。"
last_verified: 2026-12-24
---

# MCP stdio 服务器把日志写进 stdout 导致客户端解析失败：复现与分流做法

适用环境：你在自己写或改造一个走 stdio 传输的 MCP 服务器（Python 3.9 及以上即可复现本文脚本），客户端连接后立即断开、报 JSON 解析错误，或工具调用没有返回结果。最短路径：先跑本文的对照实验确认是不是 stdout 被日志污染，再把所有非 JSON-RPC 输出改到 stderr，最后用同一条管道命令验证 stdout 只剩合法消息。

## 为什么要先怀疑 stdout

MCP 规范对 stdio 传输的约定很直接：服务器从 stdin 读 JSON-RPC 消息、把消息写到 stdout，消息以换行分隔且不得包含内嵌换行；服务器可以往 stderr 写 UTF-8 字符串作为日志；服务器不得往 stdout 写任何不是合法 MCP 消息的内容。换句话说，stdout 是协议通道，stderr 是日志通道，两者混用就违反了传输层约定。最常见的肇事代码有两类：启动时往 stdout 打了一行横幅或版本号；某个依赖库没配置好，把进度条或调试输出落到了继承来的 stdout 上。子进程模式下这两类输出和 JSON-RPC 响应共用一个字节流，客户端逐行解析时遇到横幅那行就会失败。

下面这组脚本和命令只用 Python 标准库和 shell 重定向，在本地就能把两种根因区分开。

## 最小复现：同一台服务器，两种输出位置

先建一个独立目录（例如 `mcp-stdio-probe`），脚本放里面，避免和已有工程混在一起。第一份文件 `bad_server.py` 故意把日志写到 stdout：

```python
import json
import sys

def main() -> None:
    # 错误示范：把日志行写进 stdout。stdio 传输里 stdout 只允许出现合法 JSON-RPC 消息。
    sys.stdout.write("starting demo server\n")
    sys.stdout.flush()
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            request = json.loads(line)
        except ValueError:
            # 非法输入按规范不回应，写到 stderr 便于排查
            sys.stderr.write("unparseable input\n")
            continue
        response = {
            "jsonrpc": "2.0",
            "id": request.get("id"),
            "result": {"status": "ok"},
        }
        # json.dumps 默认单行输出，满足"不得包含内嵌换行"的要求
        sys.stdout.write(json.dumps(response, ensure_ascii=False) + "\n")
        sys.stdout.flush()

if __name__ == "__main__":
    main()
```

用一条管道把它当成 stdio 服务器来测，注意把两个流分别重定向，这样才能看清谁写了什么：

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"probe","version":"0"}}}' \
  | python3 bad_server.py >stdout.txt 2>stderr.txt
cat stdout.txt
cat stderr.txt
```

预期结果（示例输出，非实测结论）：`stdout.txt` 有两行，第一行是 `starting demo server`，第二行才是 JSON 响应；`stderr.txt` 为空。逐行解析 stdout 的客户端在第一行就会失败，这就是污染现场。按规范，那一行横幅本应出现在 stderr 里。

第二份文件 `good_server.py` 只改两处：删掉横幅那两行，把不可解析输入的记录仍留在 stderr，另加一条真正写到 stderr 的启动日志，用于确认日志通道可用。核心差别可以概括为一句话：业务日志一律 `sys.stderr.write(...)`，stdout 只保留 `json.dumps` 加一个换行。

再跑一次同样的管道命令，预期结果（示例输出）：`stdout.txt` 只有一行 JSON 响应；`stderr.txt` 里是启动日志和（如果构造了坏输入）相应的记录行。这一对照就把根因钉死了：同样的逻辑、同样的请求，唯一的变量是输出通道。

## 第二种根因：合法内容、非法格式

还有一种污染不引入额外文本，而是让单条消息本身跨了多行。如果响应用了带缩进的序列化，例如 `json.dumps(response, indent=2)`，内容是合法 JSON-RPC，但客户端按换行分帧，会把一条消息拆成多段，同样解析失败。检查办法很直接：

```bash
awk 'END { print NR }' stdout.txt
```

对一次单请求的会话，`good_server.py` 的输出应为一行（`NR` 等于 1）；如果大于 1，要么有多余日志混入，要么消息里带了内嵌换行。修法是去掉缩进参数，确认序列化输出为单行后再补上换行符写出。这一步能和前一种根因区分开：看 `stderr.txt` 是否同时出现了本该在 stdout 的内容，没有的话多半是格式问题。

## 失败分支与还原

如果改完后管道测试仍然没有响应，先看 `stderr.txt` 里有没有 traceback，常见情况是依赖库在导入阶段就退出，进程根本没进入读循环。如果响应缺了 `id` 字段，客户端会把请求和响应对不上号，这属于消息构造问题而非传输问题，回到生成响应的代码里核对。

实验目录里的脚本和输出文件没有任何系统级改动，不需要时直接删除 `mcp-stdio-probe` 目录即可还原。若你是在已有工程里改输出位置，改动只涉及日志调用点，回滚就是把那一处 `sys.stdout.write` 换回原来的写法；建议改前先记录该文件的原始内容。

想在带界面的环境里对同一个服务器做交互验证，可以参看 [MCP Inspector 的用法](../api-testing/mcp-inspector.md)；Inspector 同样以 stdio 方式拉起子进程，stdout 分流不对时它也会表现出解析失败，和上面的管道实验互相印证。更多篇目见 [教程总目录](../教程总目录.md)。

## 边界与来源

最后核验日期：2026-12-24。未实测范围：本文全部输出均为本地管道示例，未在任何具体 MCP 客户端或 Inspector 中实际运行；Streamable HTTP 传输、会话管理与版本协商不在本文范围内；未涉及任何真实凭证或对外端口。官方来源：

- <https://modelcontextprotocol.io/specification/2025-06-18/basic/transports>
- <https://github.com/modelcontextprotocol/python-sdk>
