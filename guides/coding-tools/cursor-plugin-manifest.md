---
title: "Cursor 插件目录启用前的只读清单核对"
description: "团队要把 cursor/plugins 目录里的插件发给成员启用前，如何不改任何文件地核对每个插件声明了什么、哪些需要管理员单独审批，以及清单核对时最常见的三个误读。"
last_verified: 2026-12-24
---

# Cursor 插件目录启用前的只读清单核对

症状很常见：团队管理员在 Cursor 插件市场里看到一排插件，想把几个开发工具类的发给全员，但不确定每个插件到底会向 agent 暴露什么——哪些只是提示词技能，哪些会挂上真实的 MCP 连接，哪些声明了可以读写仓库文件的命令。盲目全开等于把集成凭据和执行面一起交出去；一个一个手动点开页面又太慢，也没有留下核对记录。

适用环境：你手头已有 `cursor/plugins` 仓库的本地克隆（或能 `git clone` 一份），目标是做一份"启用前清单"，不需要先在任何成员机器上安装插件。最短路径是三步：拿到目录 → 逐插件读 `.cursor-plugin/plugin.json` 清单 → 用一段只读脚本汇总出"类型、声明的工具面、需要审批的项"。

## 先确认仓库结构

每个插件是仓库根目录下的一个独立目录，自带 `.cursor-plugin/plugin.json` 清单文件。先做一次目录盘点：

```bash
git clone --depth 1 https://github.com/cursor/plugins.git
cd plugins
ls -d */ | head -30
```

预期结果：能看到 `github`、`gmail`、`thermos`、`orchestrate` 等插件目录，每个目录下有 `.cursor-plugin/` 子目录。失败分支：如果某个目录下没有 `.cursor-plugin/plugin.json`，说明它不是按插件格式组织的，清单核对应标记为"结构不符"，不要跳过——结构不符的目录通常意味着版本较旧或只是示例代码。

## 写一段只读核对脚本

核对的核心是"读清单，不安装"。下面的脚本遍历所有插件目录，提取 `plugin.json` 里的关键字段，并对常见的风险信号打标。注意它只做 `json.load`，不写文件、不联网、不执行插件目录里的任何脚本：

```python
#!/usr/bin/env python3
"""只读核对 cursor/plugins 目录清单：不写文件、不执行插件内容。"""
import json
from pathlib import Path

ROOT = Path("plugins")

def main() -> None:
    rows = []
    for manifest in sorted(ROOT.glob("*/.cursor-plugin/plugin.json")):
        plugin_dir = manifest.parent.parent
        try:
            data = json.loads(manifest.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            rows.append((plugin_dir.name, "清单解析失败", str(exc)))
            continue

        name = data.get("name", "?")
        desc = (data.get("description") or "")[:40]
        # 只统计清单里实际声明的内容；字段缺失时标 unknown，不臆造
        keys = ", ".join(sorted(data.keys()))
        flags = []
        raw = manifest.read_text(encoding="utf-8").lower()
        for needle, label in [
            ("mcp", "声明 MCP 连接"),
            ("command", "声明命令执行"),
            ("write", "含写入相关声明"),
            ("token", "清单中出现 token 字样"),
        ]:
            if needle in raw:
                flags.append(label)
        rows.append((name, keys or "无字段", desc,
                     "；".join(flags) if flags else "未见明显风险字样"))

    for name, keys, desc, flags in rows:
        print(f"{name:<28} 字段:{keys[:60]}")
        print(f"{'':<28} 摘要:{desc} | 标记:{flags}")
        print()

if __name__ == "__main__":
    main()
```

运行 `python3 check_plugins.py`（脚本放在 `plugins/` 的上一级目录），预期输出是每个插件一行字段清单加一行摘要标记。两个必须说明的边界：一是"标记"只是关键词命中，不等于插件危险——`token` 字样可能只是描述里写了"API token 管理"；二是脚本看不到清单之外的内容，插件目录里如果还有 `skills/`、`agents/` 等附属目录，需要另外 `ls` 一遍人工确认。

## 三个最常见的误读

第一，把"市场里能搜到"当成"已审过"。`cursor/plugins` 是官方插件仓库，但目录里同时包含 Cursor 自研插件和第三方作者的插件（如 `continual-learning`、`pstack` 作者署名分别是 Eric Zakariasson 和 Lauren Tan），作者不同意味着信任边界不同，团队启用前应按作者分组分别决定。

第二，把"只读核对"做成"试着启用看看"。有些插件启用后会在本机留下 MCP 配置或凭据请求，撤销不等于清理干净。如果你的核对目标是"能不能给全员开"，正确顺序是先读清单、再在单个测试账号上启用一个低风险插件（比如纯提示词类的 `teaching`）观察行为，而不是直接全员推送。

第三，忽略清单版本漂移。插件目录更新很快，清单里的 `description` 和实际能力可能不同步。核对时记下仓库的 commit 号（`git rev-parse HEAD`），把清单快照和 commit 一起存档，出问题时能回溯"当时看到的版本"。

## 还原与回滚

这套流程本身是只读的：没有安装、没有改配置，"还原"就是删除本地克隆。真正的风险点在后续启用环节——如果团队已经把某插件推送给成员，回滚方式是让管理员在插件设置里关闭该插件，并检查成员机器的 MCP 配置文件是否残留该插件写入的条目。建议在启用清单里给每个插件标注"可回滚等级"：纯 skills 类通常关闭即净，涉及 OAuth 或 API key 的集成类（如 `gmail`、`google-drive`）需要额外走凭据撤销流程。

最后核验日期：2026-12-24。未实测范围：本教程未在真实 Cursor 客户端中安装或运行任何插件，`plugin.json` 的具体字段结构以各插件实际文件为准，上文脚本对字段缺失的处理是保守的"标 unknown"策略；插件市场界面和团队级启用策略可能随版本变化。

官方来源：
- <https://github.com/cursor/plugins>
- https://github.com/trending?since=monthly

正文参考：[cursor.md](cursor.md) | [教程总目录](../教程总目录.md)
