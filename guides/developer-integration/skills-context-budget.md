---
title: "Agent Skills 渐进加载排查：SKILL.md 拆分与本地校验"
description: "针对 skill 不触发、正文过长挤占上下文、frontmatter 校验失败三类问题，给出用纯本地脚本逐项验证 Agent Skills 目录结构与 name/description 约束的方法、预期输出、失败分支与还原步骤。"
last_verified: 2026-12-24
---

# Agent Skills 渐进加载排查：SKILL.md 拆分与本地校验

## 适用症状与最短路径

如果你遇到的是下面任一现象，这篇适用：装好的 skill 从未被触发；触发了但一次灌入大段内容，挤占上下文；换目录或改名后客户端报 frontmatter 无效。前提是你已了解 skill 的基本形态（见 [Agent Skills 基础](../basics/agent-skills.md)）。最短路径是：先按官方规范做本地结构校验，确认元数据层没有问题，再把超长的正文按渐进加载的层级拆到 references/ 与 scripts/。全程不需要联网，也不需要调用任何模型。

## 先分清是哪一层的问题

Agent Skills 的加载分三层：元数据层（name 与 description，随所有已装 skill 常驻）、指令层（激活后才完整载入的 SKILL.md 正文）、资源层（scripts/、references/、assets/ 里的文件，按需读取）。三类症状各自对应一层：

- 不触发，多半是元数据层的问题。description 只写了 "Helps with PDFs." 这类空泛句子，代理无从判断何时该用它；规范要求 description 同时说明做什么和在什么任务下用。
- 触发了但正文巨大，是指令层的问题。规范建议正文控制在 5000 tokens 以内、文件不超过 500 行，细节应移入被引用的文件。
- 报校验错误，通常是结构层问题。name 含大写、以连字符开头或结尾、出现连续连字符，或者 name 与所在目录名不一致，都会被判无效。

一个能区分根因的反例：把 name 从 `pdf-processing` 改成 `PDF-Processing` 并放进同名目录，目录一致但字符集违规，校验会失败；反过来，name 合法但目录仍叫旧名，校验同样失败。也就是说"目录名不匹配"和"字符集违规"是两个独立的失败原因，修复动作不同，逐项排查比整体重装快。

## 离线最小实验：搭一个可校验的 skill

在一个空的临时目录里搭建最小结构，然后跑本地校验脚本。命令如下：

```bash
mkdir -p skill-check-demo/pdf-processing/scripts skill-check-demo/pdf-processing/references
cat > skill-check-demo/pdf-processing/SKILL.md <<'EOF'
---
name: pdf-processing
description: Extracts text and tables from PDF files, fills PDF forms, and merges multiple PDFs. Use when the user mentions PDFs, forms, or document extraction.
license: Apache-2.0
metadata:
  author: example-org
  version: "1.0"
---
See [the reference guide](references/REFERENCE.md) for details. Run scripts/extract.py when extraction is requested.
EOF
echo "# REFERENCE" > skill-check-demo/pdf-processing/references/REFERENCE.md
```

校验脚本只用标准库，逐条实现规范里的可本地判断的约束：

```python
#!/usr/bin/env python3
"""校验一个 Agent Skill 目录的可本地检查项，不联网、不调用模型。"""
import re
import sys
from pathlib import Path

def parse_frontmatter(text: str) -> dict:
    if not text.startswith("---\n"):
        raise ValueError("缺少 YAML frontmatter")
    parts = text.split("\n---\n", 1)
    fields = {}
    # 只解析顶层单行键值，metadata 子键折算为是否存在
    for line in parts[0][4:].splitlines():
        if line and not line.startswith((" ", "\t")) and ":" in line:
            key, _, value = line.partition(":")
            fields[key.strip()] = value.strip()
    return fields

def validate(skill_dir: Path) -> list:
    errors = []
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.is_file():
        return [f"{skill_dir} 下缺少 SKILL.md"]
    try:
        fields = parse_frontmatter(skill_md.read_text(encoding="utf-8"))
    except ValueError as exc:
        return [str(exc)]
    name = fields.get("name", "")
    if not name:
        errors.append("缺少必填的 name")
    else:
        if not 1 <= len(name) <= 64:
            errors.append("name 长度须在 1 到 64 之间")
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name):
            errors.append("name 只允许小写字母、数字、单连字符，且不能以连字符开头或结尾")
        if skill_dir.name != name:
            errors.append(f"name({name}) 与目录名({skill_dir.name}) 不一致")
    description = fields.get("description", "")
    if not 1 <= len(description) <= 1024:
        errors.append("description 缺失或超过 1024 字符")
    compatibility = fields.get("compatibility")
    if compatibility is not None and len(compatibility) > 500:
        errors.append("compatibility 超过 500 字符")
    if len(skill_md.read_text(encoding="utf-8").splitlines()) > 500:
        errors.append("SKILL.md 超过 500 行，应把细节移入 references/")
    return errors

def main() -> int:
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("skill-check-demo/pdf-processing")
    issues = validate(target)
    if issues:
        print("校验失败:")
        for issue in issues:
            print(f"  - {issue}")
        return 1
    print(f"校验通过: {target}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
```

运行 `python3 validate_skill.py skill-check-demo/pdf-processing`，上述样例的预期输出是 `校验通过: skill-check-demo/pdf-processing`。

失败分支与对应修法：输出提示字符集问题时，把 name 改成全小写、去掉连续连字符，并同步重命名目录；提示 name 与目录名不一致时，只改其中一方会造成新的不一致，两边要一起动；提示 description 超限时，删掉堆砌的营销式措辞，保留"做什么 + 何时用"两类信息；提示超过 500 行时，把查表类内容挪进 references/，可执行逻辑挪进 scripts/。每次修改后重跑脚本确认。官方参考实现还提供 `skills-ref validate ./my-skill`，与本文脚本结论冲突时以官方工具为准。

一个示例推算（仅作算术演示）：元数据层随所有已装 skill 常驻，官方给单条元数据的量级约 100 tokens。若装 50 个 skill，常驻开销约为 50 乘以 100，即 5000 tokens 量级。这说明 description 写得越长越普遍地消耗上下文，与正文是否被触发无关，所以即便正文已拆分，冗长的 description 仍是净损失。

## 拆分时的两条硬规则

文件引用用相对路径且只深一层：SKILL.md 里写 `references/REFERENCE.md`、`scripts/extract.py`，不要再让 reference 去引用另一个 reference。scripts/ 里的脚本要自包含或写明依赖，并带上可读的报错信息，因为代理会在需要时才读它们，失败时的输出就是你唯一的排障线索。真实的拆分样例可以对照 Gemini 官方 skills 仓库，它把 API 开发、shell 调用、RAG 等主题拆成多个聚焦的 skill，而不是把所有领域塞进一个超长 SKILL.md；仓库自述的评测结论（加入 skill 后生成正确率提升，具体数字见其博客）属于其单方面报告，本文未复测。

实验结束后，确认路径无误再删除临时目录 `skill-check-demo/` 即可还原，过程中没有改动任何全局配置。

## 边界与来源

最后核验日期：2026-12-24。未实测范围：本文只验证了目录结构与 frontmatter 约束的本地检查，未在任何具体代理客户端上实测激活时机、token 计量或 allowed-tools（规范标注其为实验特性，各实现支持程度可能不同）。官方来源：

- <https://agentskills.io/specification>
- <https://github.com/google-gemini/gemini-skills>

更多入门内容见 [教程总目录](../教程总目录.md)。
