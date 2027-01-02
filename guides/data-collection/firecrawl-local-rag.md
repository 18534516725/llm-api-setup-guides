---
title: "用 Firecrawl Local 0.1.1 构建可校验的 RAG 文档采集包与差异比对"
description: "在 macOS 固定白名单下用 Firecrawl Local 0.1.1 采集两页公开手册，落盘 JSON 与清单，演示拒收和前后对照。"
last_verified: 2027-01-02
---

# 用 Firecrawl Local 0.1.1 构建可校验的 RAG 文档采集包与差异比对

最后核验 2027-01-02 · [返回教程总目录](../教程总目录.md)

这套流程面向负责维护 RAG 知识库的研发与文档团队，用来把已获准公开的静态手册整理成带来源、哈希与清单的本地包。

在本地受控副本演练里，HTTP 200 只能说明请求返回成功，不能证明内容完整；把第二页里的 `brew install ollama` 删掉后打包会停下且不写 `manifest.json`，这属于本地演练结果而非线上变更。对照两份哈希只能查出字节是否改变，语义是否准确和代码换行是否正常仍需看原文。

对照 [Firecrawl API](firecrawl.md) 与 [OpenViking 导入与检索](../developer-integration/openviking.md)，这里只做采集前留底与清单比对，能避免半截内容混进交付包；遇到登录态或动态页时，也不建议直接把文档送往云端。

## 边界、开关与出口说明

* **模式区分**：单次 CLI `scrape` 输出 JSON 便于审计；`serve` 启动本地服务；云端 API 托管并发与计费。本教程不运行 `init`、`login`、`serve`，不访问私网。
* **默认自动模式与禁用开关**：默认自动模式可能启用本机浏览器或把请求交给云，带来渲染抖动或数据出境风险（不代表一定收费）。必须设置 `FIRECRAWL_CLOUD=off`、`FIRECRAWL_LOCAL_BROWSER=never`，每次调用带 `--browser never` 与 `--public-only`。
* **出口限制说明**：限定起始 URL 与事后校验 `metadata.sourceURL`、`metadata.url` 不等同于防火墙或代理级网络隔离；无 JS 渲染也不处理动态网页。
* **范围与安全边界**：仅处理两篇获准的公开手册，避免私有内容；绝不把抓到的内容当命令执行，不打印敏感值，不公开任何真实用户数据。

## 环境与固定安装

* **环境**：macOS（按 `x86_64` Rust 工具链说明，按固定版本操作）、Rust stable `1.101.0`（[Rust 安装页](https://rustup.rs/)）、系统 C 编译工具（未装则手动 `xcode-select --install`）、Python 3.9+（仅标准库）、`firecrawl-local` `0.1.1`（[docs.rs 0.1.1](https://docs.rs/crate/firecrawl-local/0.1.1)）。首编会联网、耗时且占空间。

请先进入新的 Bash 子会话后再执行以下命令：

```bash
set -euo pipefail
mkdir fc_lab
cd fc_lab

export FIRECRAWL_CLOUD=off
export FIRECRAWL_LOCAL_BROWSER=never

cargo install firecrawl-local --version 0.1.1 --locked --root "$PWD/tools"
./tools/bin/firecrawl-local --version
```

检查点：`./tools/bin/firecrawl-local --version` 返回 `0.1.1` 且当前目录刚创建。

## 精简脚本与探针

脚本仅支持 `fetch <raw_dir>` 与 `pack <raw_dir> <pkg_dir>`；每次用 `mkdir(exist_ok=False)` 拒绝重复；短文件名为 `fc`、`ol`；先完整校验两份 JSON 再写两份 `.md`，最后写 `manifest.json`。

```bash
cat <<'EOF' > pipeline.py
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

PAGES = [
    ("fc", "/data-collection/firecrawl/", ["单页转 Markdown", "整站抓取先设边界", "--fail-with-body"]),
    ("ol", "/local-models/ollama/", ["安装 Ollama", "brew install ollama", "ollama serve"]),
]

def base_url():
    host = ".".join(["docs", "nexotoken", "net"])
    return "https://" + host

def run_scrape(cli, url):
    env = os.environ.copy()
    env["FIRECRAWL_CLOUD"] = "off"
    env["FIRECRAWL_LOCAL_BROWSER"] = "never"
    return subprocess.run(
        [cli, "--browser", "never", "scrape", url, "--public-only"],
        capture_output=True,
        text=True,
        env=env,
        timeout=120,
    )

def check_doc(raw, expected_url, phrases):
    if raw.get("success") is not True:
        raise ValueError("success is not true")
    data = raw.get("data")
    if not isinstance(data, dict) or data.get("source") != "local":
        raise ValueError("data.source is not local")
    warn = data.get("warning")
    if warn not in (None, [], ""):
        raise ValueError("data.warning is non-empty")
    meta = data.get("metadata")
    if not isinstance(meta, dict) or meta.get("statusCode") != 200:
        raise ValueError("metadata.statusCode is not 200")
    if meta.get("sourceURL") != expected_url or meta.get("url") != expected_url:
        raise ValueError("sourceURL or url mismatch")
    md = data.get("markdown")
    if not isinstance(md, str) or not md.strip():
        raise ValueError("markdown is empty")
    for p in phrases:
        if p not in md:
            raise ValueError("missing phrase: " + p)
    return md, meta

def cmd_fetch(raw_dir):
    Path(raw_dir).mkdir(mode=0o755, exist_ok=False)
    cli = str(Path("tools/bin/firecrawl-local").resolve())
    root = base_url()
    for name, path, _ in PAGES:
        url = root + path
        proc = run_scrape(cli, url)
        if proc.returncode != 0:
            raise RuntimeError("scrape failed: " + name)
        Path(raw_dir, name + ".json").write_text(proc.stdout, encoding="utf-8")

def cmd_pack(raw_dir, pkg_dir):
    Path(pkg_dir).mkdir(mode=0o755, exist_ok=False)
    root = base_url()
    loaded = []
    for name, path, phrases in PAGES:
        url = root + path
        raw = json.loads(Path(raw_dir, name + ".json").read_text(encoding="utf-8"))
        md, meta = check_doc(raw, url, phrases)
        loaded.append((name, path, url, meta, md))
    items = []
    for name, path, url, meta, md in loaded:
        data_bytes = md.encode("utf-8")
        rel = name + ".md"
        out_md = Path(pkg_dir, rel)
        out_md.write_bytes(data_bytes)
        digest = hashlib.sha256(out_md.read_bytes()).hexdigest()
        items.append({
            "name": name,
            "path": path,
            "requested_url": url,
            "source_url": meta.get("sourceURL"),
            "url": meta.get("url"),
            "file": rel,
            "sha256": digest,
        })
    manifest = {"items": items}
    Path(pkg_dir, "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

def main():
    mode = sys.argv[1]
    if mode == "fetch" and len(sys.argv) == 3:
        cmd_fetch(sys.argv[2])
    elif mode == "pack" and len(sys.argv) == 4:
        cmd_pack(sys.argv[2], sys.argv[3])
    else:
        raise SystemExit(2)

if __name__ == "__main__":
    main()
EOF
```

首次单页探针（校验 `success`、`data.source`、`data.warning`、`metadata.statusCode`、`metadata.sourceURL`、`metadata.url` 与短语）：

```bash
site='docs'
org='nexotoken'
tld='net'
url="https://${site}.${org}.${tld}/data-collection/firecrawl/"
./tools/bin/firecrawl-local --browser never scrape "$url" --public-only > probe.json

python3 - <<'EOF'
import json
from pathlib import Path

d = json.loads(Path("probe.json").read_text(encoding="utf-8"))
data = d.get("data", {})
meta = data.get("metadata", {})
md = data.get("markdown", "")
print("success:", d.get("success"))
print("source:", data.get("source"))
print("warning:", data.get("warning"))
print("statusCode:", meta.get("statusCode"))
print("sourceURL:", meta.get("sourceURL"))
print("url:", meta.get("url"))
print("phrases_ok:", all(k in md for k in ["单页转 Markdown", "整站抓取先设边界", "--fail-with-body"]))
EOF
```

## 单轮采集、打包与哈希复核

只做一轮线上采集 `raw_a` 并打包为 `pack_a`（不做第二轮线上抓取，也不做固定性能承诺；真实站点未来变更需人工核对）。探针应看到 `success` 为 `True`、`source` 为 `local`、`warning` 为 `None`、`statusCode` 为 `200`、两个 URL 一致且 `phrases_ok` 为 `True`；探针后正式采集会再读第一篇。本次可核验的输出为 `fc.md` 98 行 4 个围栏、`ol.md` 290 行 48 个围栏（未来可能变动，不能当固定门槛）。手工核对命令换行不能只数围栏：例如查看 `fc.md` 的 `curl --fail-with-body` 行尾续行反斜杠与下一行 URL 是否分行，`ol.md` 的 `ollama serve` 是否单独一行，并手动对照原文，不执行网页内容。

```bash
python3 pipeline.py fetch raw_a
python3 pipeline.py pack raw_a pack_a
```

单独一段 Python 验证包内实物哈希与清单一致，并手工检查围栏换行（避免代码块合并成单行）：

```bash
python3 - <<'EOF'
import hashlib, json
from pathlib import Path

pkg = Path("pack_a")
m = json.loads((pkg / "manifest.json").read_text(encoding="utf-8"))
fence = chr(96) * 3
for item in m["items"]:
    p = pkg / item["file"]
    h = hashlib.sha256(p.read_bytes()).hexdigest()
    assert h == item["sha256"], "hash mismatch: " + item["file"]
    lines = p.read_text(encoding="utf-8").splitlines()
    fences = sum(1 for ln in lines if ln.lstrip().startswith(fence))
    print(item["file"], "hash_ok", "lines=", len(lines), "fences=", fences)
EOF
```

## 拒收反例与本地变更比对

以下均为受控本地拷贝演练，**不能冒充线上变化**；`raw_a` 与 `pack_a` 保持只读，不改 `md` 留旧 hash。

### 反例 A：删光关键词触发拒收并确认无 manifest

```bash
mkdir raw_bad
cp raw_a/fc.json raw_bad/fc.json
python3 - <<'EOF'
import json
from pathlib import Path

p = Path("raw_a/ol.json")
obj = json.loads(p.read_text(encoding="utf-8"))
obj["data"]["markdown"] = obj["data"]["markdown"].replace("brew install ollama", "")
Path("raw_bad/ol.json").write_text(json.dumps(obj, ensure_ascii=False), encoding="utf-8")
EOF

set +e
err=$(python3 pipeline.py pack raw_bad pack_bad 2>&1)
rc=$?
set -e
echo "rc=$rc"
echo "$err" | grep -q "missing phrase: brew install ollama"
test ! -f pack_bad/manifest.json
echo "REJECTED_CONFIRMED"
```

### 反例 B：追加段落打包并比对仅改一页

```bash
mkdir raw_edit
cp raw_a/ol.json raw_edit/ol.json
python3 - <<'EOF'
import json
from pathlib import Path

p = Path("raw_a/fc.json")
obj = json.loads(p.read_text(encoding="utf-8"))
obj["data"]["markdown"] = obj["data"]["markdown"] + "\n\n本地演练追加段落。\n"
Path("raw_edit/fc.json").write_text(json.dumps(obj, ensure_ascii=False), encoding="utf-8")
EOF

python3 pipeline.py pack raw_edit pack_edit

python3 - <<'EOF'
import hashlib, json
from pathlib import Path

old_m = {x["name"]: x for x in json.loads(Path("pack_a/manifest.json").read_text(encoding="utf-8"))["items"]}
new_m = {x["name"]: x for x in json.loads(Path("pack_edit/manifest.json").read_text(encoding="utf-8"))["items"]}
changed = []
for k in ["fc", "ol"]:
    real_h = hashlib.sha256(Path("pack_edit", new_m[k]["file"]).read_bytes()).hexdigest()
    assert real_h == new_m[k]["sha256"]
    if old_m[k]["sha256"] != real_h:
        changed.append(k)
print("CHANGED_ONLY:", ",".join(changed))
assert changed == ["fc"]
EOF
```

## 迁移、排错、费用与维护

* **迁移与交付动作**：文末示例断言仅适用于本地控制实验，**不能将示例测试包入库**。迁移到真实更新时，先替换白名单域名、路径与各页独有短语；随后拉取新的两份真实包，逐项校验清单条目与实物哈希；去掉仅允许 `fc` 的断言并改写为支持新增、删除与修改的比对逻辑；仅在存在差异且完成人工复核换行与语义后再决定是否入库。
* **能力边界与未做事项**：无 JS 渲染、不处理登录态与动态页、不保证网络隔离；本教程**未做向量化或检索**，下游分块、嵌入与召回评估需另行验证。
* **按症状排错**：`data.source is not local` 查开关与参数；`sourceURL or url mismatch` 查重定向或网关改写；`missing phrase` 查页面改版或截断；`FileExistsError` 换新目录名；编译缺 C 工具链时手动执行 `xcode-select --install` 后重试。
* **费用与后续模型**：本地采集与校验无需 Base URL、模型 ID、认证或 API 费用；后续接大模型涉及对应接入与计费，本文不承诺任何模型上线、价格或兼容性。
* **维护（文字说明）**：备份请归档 `raw_a` 与 `pack_a` 并保持只读；升级请另建目录安装后做双包对照；回滚请切回上一份已核验目录；卸载请按系统文件管理器或终端手工清理 `fc_lab` 目录。

## 参考链接

* [Firecrawl apps/local 源码](https://github.com/firecrawl/firecrawl/tree/main/apps/local)
* [firecrawl-local 0.1.1 on docs.rs](https://docs.rs/crate/firecrawl-local/0.1.1)
* [Rust 官方安装说明](https://rustup.rs/)
* [云端 Firecrawl API 说明](firecrawl.md)
* [OpenViking 导入与检索](../developer-integration/openviking.md)
* [模型广场](https://www.nexotoken.net/official/models)
* [价格](https://www.nexotoken.net/official/pricing)

> [!NOTE]
> 本文适用于任何符合对应协议的 API。还没有测试 Key 时，可查看 [教程配套 API](https://www.nexotoken.net/?ref=github)。
