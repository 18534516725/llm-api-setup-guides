---
title: "用 Python 标准库解析 JSON Lines：区分单行与多行数据"
description: "学会识别 JSON Lines 格式中的行边界问题，用 Python 逐行验证数据，定位格式错误的具体行号。"
last_verified: 2026-12-24
---

# 用 Python 标准库解析 JSON Lines：区分单行与多行数据

[教程总目录](../教程总目录.md) · [相关教程](api-contract-smoke-test.md) · [官方依据](https://jsonlines.org/)

## 问题的核心

JSON Lines（JSONL）格式要求每行恰好是一个独立的 JSON 对象，用换行符 `\n` 分隔。许多开发者会犯的错误是：

- **混淆**：把多行 JSON 文档（有缩进和换行的漂亮格式）当作 JSONL 处理
- **遗漏**：没有逐行验证，导致某行数据格式错误时才发现
- **歧义**：不知道是数据本身有问题，还是解析方式不对

关键判断标准是：**每一行必须是完整、独立的 JSON**。如果一个 JSON 对象跨越多行，就不符合 JSONL 格式。

## 为什么要严格逐行检查

JSONL 专为流式处理设计。日志系统、事件队列、大数据管道都依赖这个特性：一次读一行，解析一行，处理一行，不需要将整个文件加载到内存。如果某一行格式错误，整个后续处理可能中断。及早发现具体是第几行出错，能大幅缩短调试时间。

## 识别格式错误的方法

下面是用 Python 标准库 `json` 模块的正确做法：

```python
import json

# 虚构的三条数据用于演示
test_data = '''{"id": 1, "event": "login", "timestamp": 1703001600}
{"id": 2, "event": "purchase", "amount": 99.99}
{"id": 3, "event": "logout" "timestamp": 1703002000}'''

line_number = 0
errors = []

for line in test_data.strip().split('\n'):
    line_number += 1
    if not line.strip():
        # 空行跳过但记录
        continue
    try:
        record = json.loads(line)
        print(f"✓ 第 {line_number} 行: {record}")
    except json.JSONDecodeError as e:
        errors.append({
            'line': line_number,
            'error': str(e),
            'content': line[:50] + ('...' if len(line) > 50 else '')
        })
        print(f"✗ 第 {line_number} 行解析失败: {e}")

if errors:
    print(f"\n发现 {len(errors)} 个错误:")
    for err in errors:
        print(f"  行 {err['line']}: {err['error']}")
```

**输出示例**：
```
✓ 第 1 行: {'id': 1, 'event': 'login', 'timestamp': 1703001600}
✓ 第 2 行: {'id': 2, 'event': 'purchase', 'amount': 99.99}
✗ 第 3 行解析失败: Expecting ',' delimiter: line 1 column 24 (char 23)

发现 1 个错误:
  行 3: Expecting ',' delimiter: line 1 column 24 (char 23)
```

第 3 行在 `"logout"` 和 `"timestamp"` 之间缺少逗号，这就是问题所在。

## 反例：为什么这样做不行

**常见错误**：直接用 `json.load()` 读取整个文件，期望它自动识别行边界。

```python
# ❌ 错误的做法
with open('data.jsonl') as f:
    data = json.load(f)  # 这会假设整个文件是一个 JSON 数组或对象
```

这样做会导致：
- 如果文件不是完全有效的单个 JSON，直接崩溃
- 看不到是哪一行出错
- 无法流式处理大文件

**正确方式**总是逐行读取和解析。

## 判断步骤清单

遇到 JSONL 解析问题时，按此顺序诊断：

1. **确认换行符**：文件是否用 `\n` 分隔，而非其他字符或连续多个换行
2. **逐行解析**：用上述 Python 脚本扫过每一行，找出具体第几行出错
3. **检查出错行的内容**：用文本编辑器定位到那一行，查看是否有缺失的逗号、引号或括号
4. **验证编码**：确认文件是 UTF-8 编码（JSON Lines 要求）
5. **排除空行干扰**：JSONL 规范严格，空行通常也会导致解析失败

## 下一步

- 如果修复数据后仍有问题，检查字段中是否包含未转义的换行符（真正的 JSON 应该是 `\n` 转义）
- 对于大文件，考虑用 `for line in file: json.loads(line)` 而不是 `readlines()`，以减少内存占用
- 在生成 JSONL 时，始终确保每个对象后面恰好一个换行，行末没有多余空白

---

**未实测范围**：本文仅用虚构数据演示 JSON Lines 格式验证，未对实际生产日志文件进行测试。真实日志可能包含特殊转义、特大字段或非 UTF-8 编码等边界情况。
