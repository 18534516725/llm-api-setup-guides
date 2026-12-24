---
title: "Claude Code 钩子 matcher 匹配的是工具名，不是文件路径"
description: "用 Python re.search 离线模拟 Claude Code PreToolUse 钩子 matcher 与 Bash 命令匹配逻辑，演示工具名命中、路径不参与匹配，以及命令匹配中的误报反例。"
last_verified: 2026-12-24
---

# Claude Code 钩子 matcher 匹配的是工具名，不是文件路径

写钩子配置时最容易踩的坑，是把 `matcher` 当成文件名过滤器。它不是。`matcher` 收到的匹配目标只有工具名字符串，例如 `Write`、`Edit`、`Bash`；文件路径、命令参数、工具输出都不参与这一步匹配。路径出现在钩子 stdin 的 JSON 里（`tool_input.file_path`），要由钩子脚本自己去读。Bash 命令正文则是另一层：先由 matcher 选中 `Bash` 这个工具，再对命令文本做模式匹配，官方参考里"How if patterns match Bash commands"一节描述的就是这一层。两层语义都接近 `re.search`：不锚定，找子串命中。

下面用一个 illustrative（示意）配置说明结构，本文不会把它写进任何设置文件：

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Edit|Write",
        "hooks": [
          { "type": "command", "command": "python check.py" }
        ]
      }
    ]
  }
}
```

### 离线模拟脚本

这个脚本只模拟匹配逻辑本身，不调用任何 Claude Code 配置。运行方式是普通本地执行 `python simulate_matcher.py`：

```python
import re

def name_hit(matcher: str, tool_name: str) -> bool:
    # matcher 的匹配目标是工具名，行为对应未锚定的 re.search
    return re.search(matcher, tool_name) is not None

def cmd_hit(pattern: str, command: str) -> bool:
    # 命令条件匹配 Bash 命令文本，同样是不锚定的子串搜索
    return re.search(pattern, command) is not None

# 正例一：工具名为 Edit，模式 Edit|Write 命中
print(name_hit("Edit|Write", "Edit"))
# 正例二：工具名为 WebFetch，不命中
print(name_hit("Edit|Write", "WebFetch"))
# 路径不参与 matcher：文件名里出现 edit 也不算工具名命中
print(name_hit("Edit|Write", "src/edit_config.py"))
# 命令匹配的正例：rm 命中删除类命令
print(cmd_hit("rm", "rm -rf build"))
# 反例：farm 里含有 rm 子串，未锚定搜索产生误报
print(cmd_hit("rm", "python farm.py"))
# 加词边界后，误报消失，目标命令仍然命中
print(cmd_hit(r"\brm\b", "python farm.py"))
print(cmd_hit(r"\brm\b", "rm -rf build"))
```

### 预期输出与判断步骤

依据 `re.search` 的语义逐行推断，预期输出依次为 `True`、`False`、`False`、`True`、`True`、`False`、`True`。注意第五行是反例所在：命令 `python farm.py` 并没有删除动作，但 `rm` 作为普通子串出现在 `farm` 内部，未锚定的搜索照样命中。如果你据此在钩子里拦截"危险删除命令"，会误伤一个运行脚本的正常调用。修复方式是像后两行那样加词边界 `\b`，或者用 `^rm\b` 锚定命令开头。

判断一个 matcher 问题时分三步走：先问匹配目标是不是工具名，如果是路径或参数需求，matcher 这层就帮不上忙；再问 Bash 场景下模式要作用于命令正文，此时按 `re.search` 心算一遍有没有子串误报；最后写一个临时钩子把 stdin JSON 落盘，用真实的 `tool_name` 和 `tool_input` 对照本文脚本验证。

### 核验范围与下一步

本文核验日期为 2026-12-24。脚本与输出均为按正则语义推断的示例，未在本环境实际执行，也未接入真实 Claude Code 会话验证；matcher 的具体字段名、大小写处理和命令条件的完整语法以官方参考为准，Windows 下的行为本文未涉及。下一步建议通读官方 hooks 参考中"Matcher patterns"与"How if patterns match Bash commands"两节，再用落盘 stdin 的方式做一次端到端确认。

[教程总目录](../教程总目录.md) · [相关教程](claude-code-permissions.md) · [官方依据](https://code.claude.com/docs/en/hooks)
