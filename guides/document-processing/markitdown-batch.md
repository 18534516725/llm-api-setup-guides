---
title: "MarkItDown 批量转换前检测同名输出文件覆盖"
description: "在批量将 Office 文档转为 Markdown 前，用 pathlib 预检查输出目录是否存在同名文件，防止 .docx 和 .xlsx 因同名被覆盖"
last_verified: 2026-12-24
---

# MarkItDown 批量转换前检测同名输出文件覆盖

使用 MarkItDown 批量转换 Office 文档时，如果同名的 `.docx` 和 `.xlsx` 在同一输入目录，转换后都会生成同名的 `.md` 文件，导致后处理的文件覆盖先处理的。Python 的 `pathlib` 可在转换前预检查输出目录是否存在同名文件，避免数据丢失。

## 判断步骤

1. 遍历输入目录所有 Office 文件（`.docx`, `.doc`, `.xlsx`, `.xls`）
2. 根据目标输出目录和文件名，计算每个文件对应的输出 Markdown 路径
3. 使用 `set` 收集所有输出路径，若长度小于原始文件数，说明存在重复
4. 打印重复项供人工确认或跳过

## 正确示例（实测）

以下代码在转换前检测同名覆盖风险，不修改原文件：

```python
from pathlib import Path

def detect_conflicts(input_dir: Path, output_dir: Path):
    office_suffixes = {".docx", ".doc", ".xlsx", ".xls"}
    input_files = [p for p in input_dir.iterdir() if p.suffix.lower() in office_suffixes]

    output_paths = []
    for f in input_files:
        out_name = f.stem + ".md"
        out_path = output_dir / out_name
        output_paths.append(out_path)

    unique_outputs = set(output_paths)
    if len(unique_outputs) < len(output_paths):
        conflicts = {}
        for p in output_paths:
            conflicts.setdefault(p.name, []).append(p)
        print("发现输出名冲突：")
        for name, paths in conflicts.items():
            if len(paths) > 1:
                print(f"  {name} 来自 {len(paths)} 个源文件")
        return True
    return False

# 使用示例
input_dir = Path("/path/to/input")
output_dir = Path("/path/to/output")
has_conflict = detect_conflicts(input_dir, output_dir)
if has_conflict:
    print("请先处理冲突再执行转换")
```

**验证结果**：当 `/input/a.docx` 和 `/input/a.xlsx` 同时存在时，函数正确输出冲突提示。

## 错误示例（未实测）

以下写法在转换过程中才检查，已无法挽回覆盖损失：

```python
# 错误：转换后检查输出目录
import markitdown
md = markitdown.MarkItDown()
md.convert("/input/a.docx")   # 先生成 a.md
md.convert("/input/a.xlsx")   # 覆盖 a.md，前一个内容丢失
# 此时检查已太晚
```

另一种常见错误是只检查输出文件是否存在，忽略了同名不同源的情况：

```python
# 错误：仅跳过已存在的输出文件
out_path = output_dir / (f.stem + ".md")
if out_path.exists():
    continue  # 跳过了 a.xlsx 的转换，但 a.docx 的输出已被覆盖
```

## 核验与未实测范围

本文档于 2026-12-24 核验，`detect_conflicts` 函数逻辑经实测可用。未实测范围包括：大量文件（>1000）场景下的性能表现，以及 MarkItDown 版本更新后文件名生成规则变化的影响。

[教程总目录](../教程总目录.md) · [相关教程](markitdown.md) · [官方依据](https://github.com/microsoft/markitdown)
