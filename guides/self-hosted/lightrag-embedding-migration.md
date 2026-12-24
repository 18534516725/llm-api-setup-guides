---
title: "LightRAG 换 Embedding 模型后维度不匹配：停服重建与验收"
description: "针对在 .env 里更换 EMBEDDING_MODEL 与 EMBEDDING_DIM 后向量库维度不一致导致的查询故障，给出停服、lightrag-rebuild-vdb 重建、只读一致性检查的完整路径，以及慢 Embedding 服务与误删工作目录两类常见分支的处置办法。"
last_verified: 2026-12-24
---

# LightRAG 换 Embedding 模型后维度不匹配：停服重建与验收

## 症状与适用环境

症状通常出现在改完 `.env` 里的 `EMBEDDING_MODEL` 并重启服务之后：文档插入或查询报错，错误信息指向向量维度与存储中的既有向量不一致；或者查询结果异常稀疏，像是部分向量根本没被召回。根因是向量库里已写入的向量来自旧模型，而新模型输出的维度或语义空间都变了，旧向量对新模型不可用。

适用环境：按 `env.example` 部署的 LightRAG 服务端，存储为本地文件型（KV、向量、图存储均落本地）。示例中的模型与维度均来自官方文档的说明，属于示例配置，不是实测结论。

先说结论性的最短路径：**先停掉服务端进程，再改 `.env`，然后运行 `lightrag-rebuild-vdb`，最后用该工具的只读一致性检查验收**。不要删除向量表或工作目录来“重来”，官方文档明确把这种做法列为错误处置。

## 为什么必须重建而不是只改配置

`EMBEDDING_DIM` 必须等于 Embedding 模型的输出维度，例如示例中 `text-embedding-3-large` 为 3072 维，换成 `text-embedding-3-small` 时要同时设 `EMBEDDING_DIM=1536`，本地部署场景官方推荐 `BAAI/bge-m3`。但改维度只是让新写入的向量对齐，已经被索引过的文档不会自动跟着变。LightRAG 的向量数据有三类来源：文本块、实体、关系，切换模型意味着三者全部要重新向量化，官方文档对此有明确说明：换模型需要重新嵌入文本块、实体和关系，并指明用 `lightrag-rebuild-vdb` 工具完成。

`rebuild_vdb` 的工作方式是从权威数据源（图节点/边以及 `text_chunks` KV 存储）丢弃并重建每一份向量存储。换句话说，只要图和文本块还在，向量层就是可再生的派生数据；这也是不能删工作目录的原因——删掉它就把一次重新嵌入的活变成了全量重新摄取。

## 操作步骤

第一步，停服。维护工具从项目根目录读取 `.env` 和环境变量，行为与服务端一致，因此要和服务端用同一份配置运行。更重要的是，`rebuild_vdb` 和 `clear_storage` 都会在原地改写存储，官方要求先停掉服务端以及其他任何写入方，再执行工具。

第二步，改 `.env`。确认三处一致：`EMBEDDING_MODEL`、`EMBEDDING_DIM`、以及 embedding 后端的连接参数（如换本地服务还要改 `EMBEDDING_BINDING_HOST`）。维度写错的后果是再次出现同类故障，所以改完先自查一遍：

```python
import os
import re
import sys
from pathlib import Path

def main() -> None:
    env_path = Path(".env")
    if not env_path.exists():
        sys.exit("找不到 .env，请在 LightRAG 项目根目录运行")
    wanted = {"EMBEDDING_MODEL", "EMBEDDING_DIM", "EMBEDDING_BINDING_HOST"}
    found: dict = {}
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        match = re.match(r"([A-Z_]+)\s*=\s*(.*)", line)
        if match and match.group(1) in wanted:
            found[match.group(1)] = match.group(2).strip()
    missing = sorted(wanted - found.keys())
    if missing:
        print("以下键缺失，需补齐:", ", ".join(missing))
    for key in sorted(found):
        print(f"{key} = {found[key]}")
    if "EMBEDDING_DIM" in found and not found["EMBEDDING_DIM"].isdigit():
        print("警告: EMBEDDING_DIM 不是纯数字，请核对模型输出维度")

if __name__ == "__main__":
    main()
```

这段脚本只做键值核对，不访问网络。预期输出是逐行打印三个键的当前值，缺失项给出提示；任何一项不符合预期都不要进入下一步。

第三步，在项目根目录运行：

```bash
lightrag-rebuild-vdb
```

预期结果是工具依次丢弃并重建各向量存储，输入是既有的图数据和 `text_chunks`。该工具另提供只读一致性检查模式，可在写入前后各跑一次，作为验收手段：重建前的检查应当暴露维度不一致，重建后的检查应当通过。具体的调用参数以仓库内 `lightrag/tools/rebuild_vdb.py` 与 `README_REBUILD_VDB.md` 为准，本文不复制参数清单，以免与上游更新脱节。

第四步，重启服务端后用同一批查询验证召回是否恢复。注意查询侧必须沿用与索引时相同的 Embedding 模型，这一点官方文档同样强调：模型要在首次上传文档前定下来，查询时使用同一模型。

## 失败分支与还原

分支一：重建过程卡在 Embedding 请求上。官方文档指出慢的 Embedding 服务是最常见原因，一个健康的嵌入批次应在几秒内完成，单纯调大 `EMBEDDING_TIMEOUT` 通常只是掩盖问题。先检查并发设置：LightRAG 一次最多发出 `EMBEDDING_FUNC_MAX_ASYNC`（默认 8）个批次，如果后端是 Ollama，要把 `OLLAMA_NUM_PARALLEL` 提到不小于该值或反过来调小 `EMBEDDING_FUNC_MAX_ASYNC`，并用 `OLLAMA_KEEP_ALIVE=-1` 保持模型常驻，避免模型与 LLM 在显存里来回换入换出。批量大小由 `EMBEDDING_BATCH_NUM` 控制，示例配置为 32。

分支二：误删了工作目录。这属于本文标题问题的邻近坑：删除工作目录会连带丢掉知识图谱和文本块，正确做法是只重建向量层。唯一可以整目录删除的是演示数据（示例中的 `./dickens`），且若想保留 LLM 缓存，先留下 `kv_store_llm_response_cache.json`。对真实部署，目录删除后没有还原手段，只能重新摄取全部文档。

分支三：想清理整个工作区重来。用 `lightrag-clear-storage`，它在展示将删除的内容并要求输入确认后，离线清空一个工作区的全部数据存储，效果等同于 WebUI 的 Clear 按钮。它同样要求先停服。把它当最终手段，不要当成换模型的常规步骤。

## 与基础安装文的关系

本文只覆盖换 Embedding 模型后的维度不匹配与重建验收，环境搭建与模型选型背景见 [LightRAG 基础配置](lightrag.md)，全部主题入口见 [教程总目录](../教程总目录.md)。

最后核验日期：2026-12-24。未实测范围：文中所有命令与工具行为均依据官方仓库文档整理，未在本机实际运行验证；`lightrag-rebuild-vdb` 的具体命令行参数、只读检查的开关名称、各后端存储下的停服细节未逐一核实，以仓库文档为准。官方来源：<https://github.com/HKUDS/LightRAG>
