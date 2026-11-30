---
title: GEPA 中文教程：用评测反馈优化 Prompt 与 Agent
description: 用隔离环境和小数据集学习 GEPA 的反思优化，区分任务模型、反思模型、评测预算和测试集，并说明默认评分器的局限。
---

# GEPA 中文教程：用评测反馈优化 Prompt 与 Agent

> 最后核验：2026-11-30。示例参数依据 GEPA 当前官方 README、optimize API 和 DefaultAdapter。
> 未执行真实付费优化；示例用于理解流程，不保证提升幅度或成本收益。

[← 返回教程总目录](../教程总目录.md)

## 1. GEPA 优化的是什么

GEPA 将任务执行结果和文本反馈交给模型反思，再生成候选文本，通过评测选择更合适的候选。最常见的对象是系统提示词，也可以通过适配器连接更复杂的 Agent 流程。

它不是“一键让模型更聪明”，也不一定更新模型权重。优化目标、评测样本和反馈决定了它会朝哪个方向变化；评分错了，优化可能只是更善于钻评分规则的空子。

| 对象 | 职责 |
|---|---|
| seed candidate | 初始 Prompt 或其他待优化文本 |
| task model | 用候选文本执行任务 |
| evaluator | 评估结果，并提供可用反馈 |
| reflection model | 阅读失败信息，提出修改 |
| validation set | 帮助比较候选，不是最终独立测试集 |

## 2. 先准备环境和预算

```bash
mkdir gepa-demo
cd gepa-demo
python3 -m venv .venv
source .venv/bin/activate
python -m pip install gepa
python -m pip show gepa
```

先用 PyPI 发布版。官方 README 中专门标明只在主线支持的能力，不应自动当作当前 PyPI 包已有功能；出现参数差异时固定版本并对照同版本文档。

准备两类模型 ID：任务模型和反思模型。官方默认接入遵循 LiteLLM 的模型命名方式，环境变量也应按相应供应商配置；不要直接把网页展示名当作 ID。

## 3. 一份小型流程演示

下面使用人造算术数据，目的是让调用结构和评分限制容易看懂，不是数学能力基准。

设置 `GEPA_TASK_MODEL`、`GEPA_REFLECTION_MODEL` 以及所选服务的 Key。示例中的模型变量应填写带相应供应商前缀的真实可用 ID。

保存为 `optimize_prompt.py`：

```python
import os
import gepa

def example(question, answer):
    return {
        "input": question,
        "additional_context": {},
        "answer": answer,
    }

trainset = [
    example("计算 7 + 8，只给出结果。", "15"),
    example("计算 9 - 3，只给出结果。", "6"),
    example("计算 4 × 5，只给出结果。", "20"),
    example("计算 18 ÷ 3，只给出结果。", "6"),
]
valset = [
    example("计算 12 + 9，只给出结果。", "21"),
    example("计算 7 × 6，只给出结果。", "42"),
]

result = gepa.optimize(
    seed_candidate={"system_prompt": "回答用户的问题。"},
    trainset=trainset,
    valset=valset,
    task_lm=os.environ["GEPA_TASK_MODEL"],
    reflection_lm=os.environ["GEPA_REFLECTION_MODEL"],
    max_metric_calls=24,
)
print(result.best_candidate["system_prompt"])
```

```bash
python optimize_prompt.py
```

这会产生真实模型请求。`max_metric_calls` 限制的是评测预算，不是一个精确的“总 API 调用次数”或金额上限；还要在模型服务侧设置支出和限流约束。

数据过于简单时，初始 Prompt 可能已满分，没有改进并不代表程序故障。先确认数据和流程，再换成与你实际业务相关的失败样本。

## 4. 默认评分器为什么不能直接用在生产

当前 DefaultAdapter 默认评分器检查标准答案是否包含在响应中。它适合演示，但对严肃评测太宽松：输出一串候选数字，也可能包含正确答案。

生产任务应改用符合业务目标的 evaluator，例如：

- JSON：先解析，再检查必填字段、类型与业务规则。
- 分类：只允许输出集合内的一个标签，使用精确匹配。
- 检索问答：分别评价证据命中、引用与答案，不能只看语气。
- 代码：在隔离环境运行固定测试，限制资源和网络。
- 操作任务：核对最终状态及副作用，不只评价“已完成”文本。

评测反馈要能指导修正，如“缺少 currency 字段”比“失败”有用。反馈也可能包含数据，发送给反思模型前必须过滤秘密和不必要的用户信息。

## 5. 三份数据分开保存

训练集用于反思和产生候选；验证集参与候选选择；独立测试集只用于最终对比。反复根据测试集结果改 Prompt，会让它逐渐变成另一份训练集。

先保存原始 Prompt 的基线，再在相同模型、参数、工具环境和数据上测优化版本。记录：

1. 每项通过率，而非只报总平均分。
2. 输入输出 Token 和优化总费用。
3. 每题延迟与超时比例。
4. 对异常输入、未知信息和敏感操作的表现。
5. 候选文本、版本、数据摘要和评测日期。

如果准确率上升但成本或安全表现不符合要求，不能直接上线。帕累托候选意味着不同目标之间可能有取舍，不是所有指标一起变好。

## 6. optimize_anything 和 Agent Skills 怎么用

官方当前还提供 `optimize_anything`，用自定义 evaluator 优化更一般的文本产物；它并不是默认允许执行模型生成的任意代码。

当候选是代码、配置或 Agent 架构时，必须隔离执行、限制文件和网络、保存失败证据。把评测进程与生产凭证放在一起，会把一次 Prompt 实验变成代码执行风险。

安装官方 Agent Skill 后也要审查权限，不能认为 Skill 替你运行了评测就无需了解评分目标。

## 7. 常见问题

| 现象 | 优先检查 |
|---|---|
| 缺依赖或 ImportError | 虚拟环境、已安装版本与所用适配器 |
| 模型名不识别 | LiteLLM 供应商前缀、Key 和实际模型目录 |
| 得分很高却答非所问 | evaluator 是否只检查字符串包含 |
| 优化后测试集变差 | 数据泄漏、过拟合和分布差异 |
| 花费超出预期 | 反思请求、长轨迹、并发和失败重试 |

## 官方资料

- [GEPA README 与示例](https://github.com/gepa-ai/gepa)
- [optimize API 实现与参数](https://github.com/gepa-ai/gepa/blob/main/src/gepa/api.py)
- [默认数据结构与评分器](https://github.com/gepa-ai/gepa/blob/main/src/gepa/adapters/default_adapter/default_adapter.py)
- [官方使用指南](https://gepa-ai.github.io/gepa/guides/)

相关教程：[Promptfoo](../api-testing/promptfoo.md) · [Ragas](../api-testing/ragas.md) · [Langfuse](langfuse.md)
