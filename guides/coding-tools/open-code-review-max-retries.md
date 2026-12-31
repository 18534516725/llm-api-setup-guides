---
title: "使用 Open Code Review v1.15.2 对 Git 变更执行提交前 AI 代码评审"
description: "基于 Open Code Review v1.15.2 的 macOS Apple Silicon 实操指南，涵盖校验安装、离线范围预览、自定义网关配置、整数分缺陷复现及报告复核。"
last_verified: 2026-12-31
---

# 使用 Open Code Review v1.15.2 对 Git 变更执行提交前 AI 代码评审

在代码提交到远端仓库之前，开发者需要一套可重复的本地门禁来确认变更范围并识别逻辑缺陷。本文以阿里 Open Code Review（以下简称 OCR）v1.15.2 为工具，演示如何在独立的 macOS Apple Silicon 环境中完成二进制校验、建立带基线的演示仓库、离线核对评审范围，再可选地接入 OpenAI 兼容网关完成提交前评审。读完后可得到一份脱离源码仓库管理的 `OCR_HOME` 配置、一套包含边界缺陷与单元测试的 Python 整数分演示工程，以及可复核的 JSON 评审报告。本文所有命令限定在 macOS/Linux bash 下执行（Windows 用户请在 WSL2 中运行），仅适用于个人可信环境，最后核验日期：2026-12-31，[返回教程总目录](../教程总目录.md)。

> [!NOTE]
> 本文适用于任何符合对应协议的 API。还没有测试 Key 时，可查看 [教程配套 API](https://www.nexotoken.net/?ref=github)。

## 适用环境与权限边界

主线演示环境为 macOS Apple Silicon（arm64），需要预装 `curl`、`git`、`python3` 与 `shasum`。Linux x86_64/arm64 或 Windows WSL2 用户可从同一 [Open Code Review v1.15.2 发布记录](https://github.com/alibaba/open-code-review/releases/tag/v1.15.2) 中选择对应架构的压缩包或二进制文件，后续仓库与配置步骤完全一致。

实验前建议新开一个干净的 bash 终端会话，避免旧环境变量污染当前步骤。包含 `read` 的交互命令请在终端逐行执行，一次性粘贴大段文本容易吞掉下一行的输入。

权限与数据隔离遵循以下原则：

- 不使用 `sudo`，也不修改系统级目录（如 `/usr/local/bin`）。
- 所有配置文件、缓存、JSON 报告与演示仓库均放在 `mktemp -d` 新建的私有实验根目录下，且 `OCR_HOME` 与 Git 仓库目录分开，避免误将密钥配置或评审产物提交到版本库。
- 涉及真实模型调用的步骤仅用于演示仓库中的合成代码，切勿将包含商业机密或个人数据的私有源码发送到外部 API。

## 官方安装与 SHA256 校验

先设置 `umask 077` 确保新建目录与文件默认仅当前用户可读写，再用 `mktemp -d` 创建全新绝对路径的私有实验根目录，并在其下划分工具目录、配置目录、报告目录与仓库目录。

```bash
umask 077
export OCR_EXP_ROOT="$(mktemp -d)"
export OCR_BIN_DIR="${OCR_EXP_ROOT}/bin"
export OCR_HOME="${OCR_EXP_ROOT}/ocr-home"
export OCR_REPORT_DIR="${OCR_EXP_ROOT}/reports"
export DEMO_REPO="${OCR_EXP_ROOT}/repo"

mkdir -p "${OCR_BIN_DIR}"
mkdir -p "${OCR_HOME}"
mkdir -p "${OCR_REPORT_DIR}"
mkdir -p "${DEMO_REPO}"
```

从 GitHub Release 下载 `opencodereview-darwin-arm64`。请先从正文链接 [opencodereview-darwin-arm64（v1.15.2）](https://github.com/alibaba/open-code-review/releases/download/v1.15.2/opencodereview-darwin-arm64) 复制下载地址，再逐行执行 `read -r` 读入变量并下载，避免在脚本中硬编码地址。

```bash
read -r OCR_DOWNLOAD_URL
export OCR_DOWNLOAD_URL
curl -fL "${OCR_DOWNLOAD_URL}" -o "${OCR_BIN_DIR}/opencodereview-darwin-arm64"
```

使用官方发布的 SHA256 值核对文件完整性，必须通过显式 `if` 相等判断后才复制并赋予执行权限；若校验不一致，明确输出失败原因并停止执行。

```bash
EXPECTED_SHA256="b557653474cec94550abef75aacfcec5cff301a8b97493d5cc99dca31742605e"
ACTUAL_SHA256="$(shasum -a 256 "${OCR_BIN_DIR}/opencodereview-darwin-arm64" | awk '{print $1}')"
echo "期望校验值: ${EXPECTED_SHA256}"
echo "实际校验值: ${ACTUAL_SHA256}"

if [ "${ACTUAL_SHA256}" = "${EXPECTED_SHA256}" ]; then
  cp "${OCR_BIN_DIR}/opencodereview-darwin-arm64" "${OCR_BIN_DIR}/ocr"
  chmod u+x "${OCR_BIN_DIR}/ocr"
else
  echo "SHA256 校验失败，已停止安装，请重新下载并核对文件。"
  exit 1
fi

export PATH="${OCR_BIN_DIR}:${PATH}"
ocr --version
```

若系统拦截未公证二进制运行，应通过官方渠道核对发布来源，或在“系统设置 -> 隐私与安全性”中按系统提示手动确认单个文件，不要关闭 Gatekeeper 或执行绕过系统保护的命令。

## 从零构建带边界缺陷的 Git 演示仓库

在独立的 `DEMO_REPO` 目录中初始化仓库，使用 `git -c` 局部注入作者信息完成基线提交，避免改动全局 Git 配置。业务规则设定为：**全部金额使用整数分表示；订单金额、满减门槛与固定减免额均不得为负数；订单金额达到或超过门槛（默认门槛 10000 分，含边界）时扣减固定减免额，且实付金额不得低于 0 分**。

基线版本使用传统三元表达式做下限截断，测试中 `test_clamp_to_zero` 传入 `12000` 分金额与 `15000` 分减免额，确保即使门槛判断变为严格大于也能正常触发下限截断：

```bash
cd "${DEMO_REPO}"
git init -b main

cat <<'EOF' > billing.py
def calculate_payable_cents(
    amount_cents: int,
    threshold_cents: int = 10000,
    discount_cents: int = 2000,
) -> int:
    """按整数分计算满减后的应付金额，门槛含边界且实付不低于 0。"""
    if amount_cents < 0:
        raise ValueError("订单金额不能为负数")
    if threshold_cents < 0:
        raise ValueError("满减门槛不能为负数")
    if discount_cents < 0:
        raise ValueError("减免金额不能为负数")
    if amount_cents >= threshold_cents:
        payable = amount_cents - discount_cents
        return payable if payable > 0 else 0
    return amount_cents
EOF

cat <<'EOF' > test_billing.py
import unittest
from billing import calculate_payable_cents


class TestBilling(unittest.TestCase):
    def test_below_threshold(self):
        self.assertEqual(calculate_payable_cents(9999, 10000, 2000), 9999)

    def test_exact_threshold(self):
        self.assertEqual(calculate_payable_cents(10000, 10000, 2000), 8000)

    def test_clamp_to_zero(self):
        self.assertEqual(calculate_payable_cents(12000, 10000, 15000), 0)

    def test_negative_discount(self):
        with self.assertRaises(ValueError):
            calculate_payable_cents(12000, 10000, -500)


if __name__ == "__main__":
    unittest.main()
EOF

git add billing.py test_billing.py
git -c user.name="Demo Developer" -c user.email="demo@example.com" commit -m "init: add integer-cents billing calculation"
```

接着创建功能分支 `feature/coupon-cap`，模拟一次看似合法的重构：真实意图是将下限截断改写为 `max(0, amount_cents - discount_cents)` 以简化表达式，但这次改动误把门槛条件改成 `>`，并顺手删掉了 `discount_cents < 0` 校验：

```bash
git checkout -b feature/coupon-cap

cat <<'EOF' > billing.py
def calculate_payable_cents(
    amount_cents: int,
    threshold_cents: int = 10000,
    discount_cents: int = 2000,
) -> int:
    """重构后的满减计算函数。"""
    if amount_cents < 0:
        raise ValueError("订单金额不能为负数")
    if threshold_cents < 0:
        raise ValueError("满减门槛不能为负数")
    if amount_cents > threshold_cents:
        return max(0, amount_cents - discount_cents)
    return amount_cents
EOF
```

## 离线核对评审范围（不消耗任何 API 费用）

在发起任何 LLM 请求前，先用离线命令确认 OCR 将要读取哪些变更文件与 Git 范围。这一步完全在本地运行，不产生网络请求或费用。

```bash
git status --short
git diff
ocr delegate preview --format json
```

执行后应核对两件事：

- `git diff` 显示仅修改了 `billing.py`，差异中包含 `amount_cents >= threshold_cents` 变为 `amount_cents > threshold_cents`、`discount_cents < 0` 校验消失以及下限截断改为 `max(0, ...)`。
- `ocr delegate preview --format json` 输出的 JSON 中，应包含工作区当前待评审的目标文件与变更范围信息。默认情况下，OCR 的工作区评审会涵盖暂存区、未暂存区与未跟踪文件；若需要精确对比分支或指定提交，应显式使用不同参数：

| 命令模式 | 评审范围 | 适用场景 |
|---|---|---|
| `ocr review`（默认） | 当前工作区（暂存 + 未暂存 + 未跟踪文件） | 提交前快速自查 |
| `ocr review --from main --to feature/coupon-cap` | 两个分支提交之间的差异 | 合并请求（PR）前复核整个特性分支 |
| `ocr review --commit HEAD` | 仅最近一次提交引入的差异 | 已经 `git commit` 后的单次提交抽检 |

在本地离线预检中，人工对照业务规则即可预期评审意见应当指出两类问题：`amount_cents > threshold_cents` 破坏了“满 10000 分含门槛”的边界条件；缺少 `discount_cents < 0` 校验会导致传入负数时抬高应付金额。

## 可选步骤：接入 OpenAI 兼容网关并执行真实评审

如果希望体验真实 AI 评审（应在修复上述缺陷**之前**执行，以便观察模型能否命中预设问题），需先准备一个**支持工具调用（Tool Calling / Function Calling）**的 OpenAI 兼容 API。原因在于 OCR 在评审时会按需读取仓库中的其他上下文文件（例如调用方或测试文件），不支持工具调用的模型无法正常完成上下文检索。

从 [教程配套 API](https://www.nexotoken.net/?ref=github) 或自己的网关文档复制根地址与模型 ID，逐行用 `read -r` 读入变量；密钥使用 `read -rs` 隐藏回显读入，避免留在 shell 历史记录或命令行参数中。注意：`custom_providers.<name>.url` 填写 OpenAI 兼容根地址（通常以 `/v1` 结尾），OCR 会自动追加 `/chat/completions`。

```bash
read -r OCR_GATEWAY_URL
export OCR_GATEWAY_URL
read -r OCR_MODEL_ID
export OCR_MODEL_ID
read -rsp "请输入测试 API Key（输入不回显）: " OCR_DEMO_KEY
echo ""
export OCR_DEMO_KEY
```

通过 `ocr config set` 将配置写入仓库外的 `OCR_HOME`。自定义提供商**不会自动读取环境变量**，因此必须使用 `api_key_cmd` 指定读取命令 `printenv OCR_DEMO_KEY`，避免把明文密钥落盘到配置文件中。同时将 `max_retries` 设为 `1`。

```bash
ocr config set provider my-gateway
ocr config set custom_providers.my-gateway.url "${OCR_GATEWAY_URL}"
ocr config set custom_providers.my-gateway.protocol openai
ocr config set custom_providers.my-gateway.model "${OCR_MODEL_ID}"
ocr config set custom_providers.my-gateway.api_key_cmd 'printenv OCR_DEMO_KEY'
ocr config set custom_providers.my-gateway.max_retries 1
```

配置字段与作用如下：

| 配置项 | 示例值 | 填写原因 |
|---|---|---|
| `provider` | `my-gateway` | 指定当前激活的自定义提供商名称 |
| `custom_providers.my-gateway.url` | 环境变量 `OCR_GATEWAY_URL` | OpenAI 兼容协议根地址（通常含 `/v1`） |
| `custom_providers.my-gateway.protocol` | `openai` | 声明使用 OpenAI Chat Completions 协议 |
| `custom_providers.my-gateway.model` | 环境变量 `OCR_MODEL_ID` | 必须填写网关支持的精确模型 ID 且具备工具调用能力 |
| `custom_providers.my-gateway.api_key_cmd` | `printenv OCR_DEMO_KEY` | 运行时从环境变量动态取值，防止密钥明文写入配置 |
| `custom_providers.my-gateway.max_retries` | `1` | 单次 SDK 调用失败后最多重试 1 次 |

先执行一次连通性测试（注意该命令会发起真实请求并产生少量计费），确认网关、模型 ID 与认证均正常：

```bash
ocr llm test
```

连通性通过后，针对当前包含缺陷的变更执行评审，并将 JSON 报告输出到仓库外的 `OCR_REPORT_DIR`：

```bash
export OCR_REPORT_PATH="${OCR_REPORT_DIR}/coupon-cap-before-fix.json"
ocr review --format json --output "${OCR_REPORT_PATH}"
ls -lh "${OCR_REPORT_PATH}"
cat "${OCR_REPORT_PATH}"
```

复核报告时，重点查看输出中是否定位到 `billing.py` 的边界条件变化（`>` 与 `>=`）以及 `discount_cents < 0` 校验缺失；不同模型的表述方式与 JSON 详细程度存在差异，应以本地测试结果作为最终判据。

## 复现缺陷、修复代码与复测

无论是否执行了可选的真实 AI 评审，都应使用 `python3 -B`（不生成 `__pycache__` 目录）运行单元测试，先确认错误版本恰好失败两项（`test_exact_threshold` 与 `test_negative_discount` 失败，`test_below_threshold` 与 `test_clamp_to_zero` 通过）：

```bash
python3 -B -m unittest test_billing.py
```

接着保留 `max(0, amount_cents - discount_cents)` 这项有效重构，同时恢复 `>=` 门槛判断并补回 `discount_cents < 0` 校验。由于最终版本保留了 `max(0, ...)` 的简化改动，与基线 `main` 存在明确差异，可正常复测并提交：

```bash
cat <<'EOF' > billing.py
def calculate_payable_cents(
    amount_cents: int,
    threshold_cents: int = 10000,
    discount_cents: int = 2000,
) -> int:
    """按整数分计算满减后的应付金额，门槛含边界且实付不低于 0。"""
    if amount_cents < 0:
        raise ValueError("订单金额不能为负数")
    if threshold_cents < 0:
        raise ValueError("满减门槛不能为负数")
    if discount_cents < 0:
        raise ValueError("减免金额不能为负数")
    if amount_cents >= threshold_cents:
        return max(0, amount_cents - discount_cents)
    return amount_cents
EOF

python3 -B -m unittest test_billing.py
git diff
```

测试全部通过且 `git diff` 符合预期后，再将变更提交到 `feature/coupon-cap` 分支：

```bash
git add billing.py
git -c user.name="Demo Developer" -c user.email="demo@example.com" commit -m "refactor: simplify floor with max and restore boundary checks"
```

## 费用控制与重试次数说明

在 OCR v1.15.2 中，**每次 SDK 调用都有自己的重试次数**。若一次评审内部发起两次独立调用，每次失败后都重试 1 次，总请求数会达到 4 次，这并不代表 `max_retries = 1` 失效。

| max_retries | 单次调用最多尝试 | 两次独立调用合计最多尝试 |
|---|---:|---:|
| 0 | 1 | 2 |
| 1 | 2 | 4 |
| 5（默认） | 6 | 12 |
| 10 | 11 | 22 |

`max_retries` 可填整数 0 到 10，即使错误状态码列在 `retry_codes` 中，仍受同一上限约束。通过 ChatGPT 订阅发送的 Responses 请求是例外，该类请求始终不重试。

## 常见问题分症状排查

- **提示 `ocr: command not found`**：确认当前 shell 是否已执行 `export PATH="${OCR_BIN_DIR}:${PATH}"`，或用 `${OCR_BIN_DIR}/ocr --version` 直接验证文件是否具备 `u+x` 权限。
- **`shasum` 校验失败并退出**：检查下载是否因网络中断导致文件不完整，或是否误下了其他架构（如 amd64）的二进制文件。
- **`ocr llm test` 返回 401 或找不到密钥**：检查 `OCR_DEMO_KEY` 是否已在当前 shell 中 `export`，并确认 `custom_providers.my-gateway.api_key_cmd` 精确写为 `printenv OCR_DEMO_KEY`。
- **请求返回 404**：检查 `custom_providers.my-gateway.url` 是否多填了 `/chat/completions`，OCR 会在根地址后自动拼接该路径。
- **评审过程无法读取上下文或报错不支持 tools**：更换明确支持工具调用的模型 ID，避免使用仅支持纯文本补全的旧模型。
- **工作区明明有改动却未出现在报告中**：先运行 `ocr delegate preview --format json` 检查当前识别范围；若已提交到本地分支，改用 `ocr review --commit HEAD` 或 `--from main --to feature/coupon-cap`。

## 备份、恢复、升级与手动清理

由于工具、配置、报告与演示仓库全部位于 `OCR_EXP_ROOT` 下的独立子目录中，管理生命周期互不干扰：

- **备份配置**：将 `${OCR_HOME}` 打包复制到安全位置即可（本教程未将明文 Key 写入配置文件）。
- **升级版本**：在新的目录中下载并校验新版本二进制，切换当前会话的临时 `PATH` 验证后再使用。
- **清理与退出**：结束实验前先在终端打印 `${OCR_EXP_ROOT}` 并人工核对路径无误，确认不再需要其中的配置、报告与演示仓库后，再按本机习惯手动清理该目录；随后执行 `unset` 清除内存中的变量并关闭当前终端会话：

```bash
echo "请人工核对实验目录: ${OCR_EXP_ROOT}"
unset OCR_DEMO_KEY OCR_GATEWAY_URL OCR_MODEL_ID OCR_DOWNLOAD_URL OCR_REPORT_PATH
```

## 版本出处与延伸阅读

- [Open Code Review v1.15.2 发布记录](https://github.com/alibaba/open-code-review/releases/tag/v1.15.2)
- [该版本中文配置说明](https://github.com/alibaba/open-code-review/blob/v1.15.2/pages/src/content/docs/zh/configuration.md)
- [Claude Code 接入教程](claude-code.md) · [教程总目录](../教程总目录.md)
