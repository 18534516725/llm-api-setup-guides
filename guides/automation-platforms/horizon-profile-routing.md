---
title: "从零搭建 Horizon v2.0.0 本地中文 AI 技术日报与验收调优教程"
description: "基于 Python 3.12 与 uv 部署 Horizon v2.0.0，从零配置 RSS 与 GitHub 发布源，完成离线校验、日报生成、漏选降噪调优及本地防覆盖备份。"
last_verified: 2026-12-31
---

# 从零搭建 Horizon v2.0.0 本地中文 AI 技术日报与验收调优教程

每天关注数十个技术博客和开源仓库时，手动筛选容易遗漏关键版本变更，也常被重复快讯淹没。读完本教程后，可以在本地用 Horizon v2.0.0 搭建一套可追溯的中文 AI 技术日报流程：从 RSS 和 GitHub Release 拉取最近 24 小时更新，按栏目规则评分、去重并输出带来源链接的 Markdown 摘要，同时掌握离线配置校验、漏选与噪声调优以及防同日覆盖的日常复跑脚本。

本教程基于 **Horizon v2.0.0** 编写，限定使用 **Python 3.12** 与 **uv**，所有命令在 **macOS / Linux Bash** 环境下验证；Windows 用户请在 **WSL2** 的 Bash 终端中执行。最后核验日期：2026-12-31。[返回教程总目录](../教程总目录.md)

> [!NOTE]
> 本文适用于任何符合对应协议的 API。还没有测试 Key 时，可查看 [教程配套 API](https://www.nexotoken.net/?ref=github)。

## 适用边界与前置准备

Horizon v2.0.0 适合作为个人或小团队的本地信息聚合与初筛工具，它将信息抓取、栏目分类、评分过滤与 Markdown 渲染串联为命令行任务。需要提前明确以下边界：

1. **协议与认证**：`ai.provider` 设为 `openai` 时，程序走 OpenAI Chat Completions 兼容协议，通过请求头 `Authorization: Bearer <API_KEY>` 认证。`ai.base_url` 通常需要包含 `/v1` 路径后缀，具体以所用 API 服务商文档为准；`ai.model` 需填写服务商支持的精确模型 ID。
2. **费用控制**：`digest.max_items` 仅限制最终写入日报的条目数量，**不会**限制前置抓取、自动选栏、评分和去重过程中发起的模型请求次数。首次跑通建议只配置 1 到 2 个源。
3. **隐私与安全**：`mydata/config.json` 中不要明文写入 API Key、私有订阅 Token 或带鉴权参数的 URL。本教程统一通过当前终端的环境变量注入敏感值与可变地址，不创建 `.env` 文件，降低误提交风险。
4. **权限要求**：部署目录需对当前用户可读写；拉取公开 RSS 与公开 GitHub 仓库发布记录无需管理员权限，也无需 `GITHUB_TOKEN`（但未认证的 GitHub API 共享出口 IP 限额，高频运行可能触发限流）。

### 官方安装方式与版本确认

在安装 Horizon 前，请先从官方渠道确认并安装基础工具：

* 从 [Python 官方网站](https://www.python.org/) 确认 Python 3.12 系列发行说明（也可交由 `uv` 自动管理 3.12 解释器）。
* 访问 [uv 官方文档](https://docs.astral.sh/uv/) 按平台指引安装 `uv` 包管理器。

安装完成后，在 Bash 中检查 `git` 和 `uv` 是否可用：

```bash
git --version
uv --version
```

若 `uv` 提示命令未找到，说明安装脚本写入的二进制目录尚未加入当前终端的 `PATH`，重启终端或重新加载对应 shell 配置文件后再试。

## 克隆项目与锁定环境

Horizon 官方项目主页为 [Thysrael/Horizon](https://github.com/Thysrael/Horizon)，本教程固定使用 [Horizon v2.0.0 发布记录](https://github.com/Thysrael/Horizon/releases/tag/v2.0.0) 对应的标签，避免主分支后续变动导致配置字段不一致。

为防止在脚本或历史记录中硬编码地址，先用 `read -r` 从终端交互读入仓库地址（在提示时粘贴上述项目主页的 `.git` 或 HTTPS 地址），再执行浅克隆与依赖同步。注意：**每一行 `read` 交互须逐行执行，不要整段粘贴以免误吞输入**。

```bash
printf '输入 Horizon 仓库地址: '
read -r REPO
```

```bash
git clone --branch v2.0.0 --depth 1 "$REPO" Horizon
cd Horizon
uv sync --frozen --python 3.12
uv run --frozen horizon --help
```

这一组命令的关键原因如下：

* `--branch v2.0.0 --depth 1` 只拉取指定版本快照，节省磁盘与网络开销。
* `uv sync --frozen --python 3.12` 强制使用仓库锁文件与 Python 3.12 创建隔离虚拟环境，避免本地其他项目依赖冲突。
* `uv run --frozen horizon --help` 验证 CLI 入口是否正常解析，若能打印 `--data-dir` 与 `--hours` 等参数说明，即表示运行环境就绪。

## 准备环境变量与私有运行目录

在 **Horizon 项目根目录** 下执行以下操作。先用 `umask 077` 收紧新建目录与文件权限，新建独立的运行目录 `mydata` 与备份根目录 `mydata/backups`，与项目自带的 `data/` 隔离开，方便后续备份、升级或重建。同时在当前仓库根目录检查 `.gitignore` 或本地忽略规则，避免误提交 `mydata/`。

```bash
umask 077
mkdir -p mydata/summaries mydata/backups
```

随后在当前 Bash 会话中**逐行**读入运行所需的四个环境变量（不要整段粘贴）：

* **RSS 订阅源地址**：本文以 [Simon Willison 个人站点订阅](https://simonwillison.net/atom/everything/) 作为技术源。
* **模型服务根地址与精确模型 ID**：按所用兼容 OpenAI 协议的服务商提供的值填写。
* **API 密钥**：使用 `read -rs` 隐藏输入，避免密钥回显在终端或进入命令历史。

```bash
printf '输入 RSS 订阅地址: '
read -r FEED_URL
export FEED_URL
```

```bash
printf '输入 AI_BASE (通常含 /v1): '
read -r AI_BASE
export AI_BASE
```

```bash
printf '输入 AI_MODEL (精确模型 ID): '
read -r AI_MODEL
export AI_MODEL
```

```bash
printf '输入 OPENAI_API_KEY (输入不回显): '
read -rs OPENAI_API_KEY
printf '\n'
export OPENAI_API_KEY
```

Horizon v2.0.0 在加载配置时会展开字符串中的 `${VAR_NAME}` 字面变量，因此只要在同一个终端会话内执行上述 `export`，`mydata/config.json` 就可以直接引用这些变量名，无需额外的 `.env` 加载器。

## 按阅读时间挑来源与编写配置

对照每天能腾出的阅读时间（例如 10 到 15 分钟）控制信息源数量：先只启用 1 个 RSS 源，确认抓取、调用模型与生成中文摘要整条链路畅通后，再加入 GitHub 仓库发布源。将以下纯 JSON 保存为 `mydata/config.json`：

```json
{
  "ai": {
    "provider": "openai",
    "api_key_env": "OPENAI_API_KEY",
    "base_url": "${AI_BASE}",
    "model": "${AI_MODEL}",
    "languages": ["zh"]
  },
  "sources": {
    "hackernews": {
      "enabled": false
    },
    "rss": [
      {
        "name": "Simon Willison",
        "url": "${FEED_URL}",
        "profile": "tech-blog"
      }
    ],
    "github": []
  },
  "processing": {
    "profiles_dir": "profiles",
    "default_profile": "tech-news",
    "profile_settings": {
      "tech-blog": {
        "threshold": 7.0,
        "topic_dedup": true
      },
      "tech-news": {
        "threshold": 7.0,
        "topic_dedup": true
      }
    }
  },
  "digest": {
    "max_items": 8,
    "group_by": "profile"
  }
}
```

关键字段填写原因与常见误区见下表。更多字段边界可参考 [运行配置说明](https://github.com/Thysrael/Horizon/blob/v2.0.0/docs/configuration.md)。

| 字段路径 | 填写值或类型 | 作用与原因 |
|---|---|---|
| `ai.provider` | `"openai"` | 启用 OpenAI Chat Completions 兼容协议 |
| `ai.api_key_env` | `"OPENAI_API_KEY"` | 填**环境变量名**，不要加 `${}`，也不要填密钥明文 |
| `ai.base_url` | `"${AI_BASE}"` | 启动时展开为接口根地址（通常含 `/v1`） |
| `ai.model` | `"${AI_MODEL}"` | 启动时展开为精确模型 ID |
| `ai.languages` | `["zh"]` | 指定生成中文摘要，输出文件名对应 `-zh.md` 后缀 |
| `sources.hackernews` | `{"enabled": false}` | 必须显式关闭，否则 Horizon 默认开启 Hacker News 抓取 |
| `sources.rss[].profile` | `"tech-blog"` | 固定栏目 ID，跳过 AI 自动选栏，减少误判和额外开销 |
| `processing.profiles_dir` | `"profiles"` | 指向仓库内置的栏目规则目录 |
| `processing.default_profile` | `"tech-news"` | 自动选栏失败时的全局回退栏目 |
| `processing.profile_settings` | 按栏目 ID 映射 | 控制各栏目的 `threshold`（0 到 10，`null` 关闭过滤）与 `topic_dedup` |
| `digest.max_items` | 正整数如 `8` | 限制最终日报展示条数，**不限制**前置模型请求数 |
| `digest.group_by` | `"profile"` | 按栏目分组输出，便于快速复核 |

### 最小离线校验（不发起网络和模型请求）

在正式拉取前，调用 `StorageManager` 加载配置，只打印源名称与数量，确认 JSON 语法、环境变量引用与结构校验均通过，同时避免在终端泄露配置内容或密钥：

```bash
uv run --frozen python -c 'from src.storage.manager import StorageManager; c=StorageManager("mydata").load_config(); print("rss:", len(c.sources.rss), [s.name for s in c.sources.rss]); print("github:", len(c.sources.github), [g.repo for g in c.sources.github])'
```

看到输出包含 `rss: 1 ['Simon Willison']` 和 `github: 0 []` 且无异常退出，即可进入下一步。若报错提示变量未展开或字段校验失败，先检查是否在同一终端完成了 `export`，以及 `config.json` 中是否误把 `api_key_env` 写成了密钥本身。

## 追加 GitHub 发布源并核对两档配置

最小 RSS 验证通过后，将 `astral-sh/uv` 的公开 Release 作为第二个信息源追加到 `mydata/config.json` 的 `sources.github` 数组中。下面用一小段 Python 先备份 `mydata/config.json`，再保留原有其他源不变、幂等追加该条目（重复执行不会重复添加）：

```bash
uv run --frozen python -c 'import json, shutil; p="mydata/config.json"; shutil.copy2(p, p+".bak"); d=json.load(open(p,encoding="utf-8")); gh=d.setdefault("sources",{}).setdefault("github",[]); item={"type":"repo_releases","owner":"astral-sh","repo":"uv","profile":"tech-news"}; (gh.append(item) if not any(x.get("type")==item["type"] and x.get("owner")==item["owner"] and x.get("repo")==item["repo"] for x in gh) else None); json.dump(d,open(p,"w",encoding="utf-8"),ensure_ascii=False,indent=2)'
```

再次执行离线校验命令，确认 `github: 1 ['uv']`：

```bash
uv run --frozen python -c 'from src.storage.manager import StorageManager; c=StorageManager("mydata").load_config(); print("rss:", len(c.sources.rss), [s.name for s in c.sources.rss]); print("github:", len(c.sources.github), [g.repo for g in c.sources.github])'
```

已在 Horizon v2.0.0 CLI 下对两份配置完成加载与结构校验（第一档 `rss: 1, github: 0`，第二档 `rss: 1, github: 1`），未在本教程中执行付费模型生成压测。随后可运行最近 24 小时的日报生成任务：

```bash
uv run --frozen horizon --data-dir mydata --hours 24
```

### 日期规则、预期结果与漏选核验

Horizon 源码中使用 `datetime.now(timezone.utc).strftime("%Y-%m-%d")` 生成文件名日期，因此输出路径为 `mydata/summaries/horizon-<UTC日期>-zh.md`（必须按 **UTC** 核对，不能只看本地东八区日期）。跨日或复跑后，**直接用 `ls` 核对真实文件**，不要仅凭终端成功提示判断：

```bash
ls -la mydata/summaries
```

打开文件后，按以下四项标准逐条复核：

1. **分组结构**：存在按 `profile` 分组的栏目标题（如工程博客与科技快讯），条目总数不超过 `max_items`（本例为 8）。
2. **语言与可读性**：摘要主体为中文，保留必要的技术术语与版本号。
3. **可追溯性**：每条内容附带原始文章或 GitHub Release 链接，点击可核对原文，避免仅依赖模型概括做决策。
4. **漏选与时效核验**：先对照源站链接（如 [Simon Willison 个人站点订阅](https://simonwillison.net/atom/everything/) 与目标仓库 Releases 页）确认 UTC 窗口内确有新条目；若源站有更新但日报漏选，先看是否被 `threshold` 过滤，再查是否因跨 UTC 午夜落入前一天的文件。

## 漏选、分错栏目与降噪调优

当日报结果与预期有偏差时，**一次只调整一个参数**，并记录原文链接、实际分配的 `profile` 和是否被过滤：

1. **文章分错栏目**：参考 [处理配置与路由规则](https://github.com/Thysrael/Horizon/blob/v2.0.0/docs/profiles.md)。单一主题源建议直接写死 `"tech-blog"` 或 `"tech-news"`；若配置为候选数组 `["tech-blog", "tech-news"]`，当自动选栏失败时，若 `default_profile` 在数组内会优先回退到默认项，否则取数组第一项。候选数组只会输出一个栏目，不会复制两份。
2. **明显漏选**：检查 `processing.profile_settings` 下对应栏目的 `threshold`。若觉得 7.0 过严，可先降至 `5.0`，或临时改为 `null` 关闭分数过滤以观察是否被评分环节拦截。
3. **噪声或重复过多**：确认 `topic_dedup` 为 `true`；若仍有低价值短讯混入，将对应栏目的 `threshold` 逐步上调至 `7.5` 或 `8.0`，同时适当降低 `digest.max_items`。

## 分症状排错清单

| 现象 | 常见原因 | 排查与处理 |
|---|---|---|
| 启动即报配置或变量错误 | 终端未 `export` 对应变量，或 `config.json` 语法有误 | 重新执行逐行 `read -r` / `export` 流程，并运行离线 `StorageManager` 校验 |
| 接口返回 401 或认证失败 | `ai.api_key_env` 填成了密钥明文，或 `OPENAI_API_KEY` 未导出 | 确认配置里只写 `"OPENAI_API_KEY"`，并核对当前终端环境变量 |
| 接口返回 404 或模型不存在 | `AI_BASE` 缺少或多余 `/v1` 路径，或 `AI_MODEL` 拼写与服务商不符 | 对照服务商文档修正 `AI_BASE` 与精确模型 ID |
| GitHub 源抓取报 403 限流 | 未认证请求触发出口 IP 速率限制 | 减少短时间重复抓取频率，或参考官方文档配置只读 `GITHUB_TOKEN` |
| 日报文件存在但内容为空 | UTC 24 小时内无更新，或全部条目被评分阈值过滤 | 将 `--hours` 放宽至 `72` 复跑，或临时将 `threshold` 设为 `null` 对照 |

## 从单次命令过渡到每日安全复跑与备份

在 **Horizon 项目根目录** 下执行手动晨间复跑时，先用 `mktemp -d` 在 `mydata/backups` 下创建唯一备份目录，把既有整个 `mydata/summaries` 复制进去，再执行离线校验与抓取。文件名日期按 `date -u +%F` 对齐 UTC：

```bash
cat <<'EOF' > run_daily.sh
#!/usr/bin/env bash
set -euo pipefail

umask 077
UTC_TODAY="$(date -u +%F)"
SUMMARY_DIR="mydata/summaries"
BACKUP_ROOT="mydata/backups"
TARGET="${SUMMARY_DIR}/horizon-${UTC_TODAY}-zh.md"

mkdir -p "${SUMMARY_DIR}" "${BACKUP_ROOT}"

if [ -z "${FEED_URL:-}" ] || [ -z "${AI_BASE:-}" ] || [ -z "${AI_MODEL:-}" ] || [ -z "${OPENAI_API_KEY:-}" ]; then
  echo "缺少环境变量：请先导出 FEED_URL、AI_BASE、AI_MODEL 和 OPENAI_API_KEY" >&2
  exit 1
fi

BACKUP_DIR="$(mktemp -d "${BACKUP_ROOT}/summaries-${UTC_TODAY}-XXXXXX")"
cp -R "${SUMMARY_DIR}/." "${BACKUP_DIR}/"
echo "已备份既有 summaries 至 ${BACKUP_DIR}"

uv run --frozen python -c 'from src.storage.manager import StorageManager; c=StorageManager("mydata").load_config(); print("校验通过 - rss:", len(c.sources.rss), "github:", len(c.sources.github))'
uv run --frozen horizon --data-dir mydata --hours 24
echo "复跑结束，请用 ls 核对真实文件："
ls -la "${SUMMARY_DIR}" "${TARGET}" 2>/dev/null || true
EOF
chmod +x run_daily.sh
```

每天早上打开终端、逐行导出环境变量后，在项目根目录执行 `./run_daily.sh`，再根据 `ls` 输出确认 `horizon-<UTC日期>-zh.md` 是否已生成或更新。

## 备份、恢复、升级与卸载

* **备份与恢复**：定期将 `mydata/config.json`、`mydata/summaries/` 和 `mydata/backups/` 打包归档到项目仓库之外的私有目录。恢复时只需重新克隆对应版本并放回 `mydata/`。对外分享配置排查问题前，务必删除私有订阅地址和任何凭证信息。
* **升级**：需要升级到新版本标签时，先备份 `mydata/`，再在仓库目录执行 `git fetch --tags` 并切换到目标发布标签，随后重新执行 `uv sync --frozen --python 3.12` 和离线配置校验。
* **卸载**：删除本地 `Horizon` 文件夹即可移除项目代码、虚拟环境与默认数据；若要保留历史日报，删除前先将 `mydata/` 移出。

## 官方出处与延伸阅读

* [Horizon 官方仓库](https://github.com/Thysrael/Horizon)
* [Horizon v2.0.0 发布记录](https://github.com/Thysrael/Horizon/releases/tag/v2.0.0)
* [运行配置说明](https://github.com/Thysrael/Horizon/blob/v2.0.0/docs/configuration.md)
* [处理配置与路由规则](https://github.com/Thysrael/Horizon/blob/v2.0.0/docs/profiles.md)
* [n8n 自动化工作流](n8n.md) · [教程总目录](../教程总目录.md)
