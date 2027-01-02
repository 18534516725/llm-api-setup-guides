---
title: "用 NVIDIA SkillEvaluator 1.5.0 建立 Codex CLI 与 Claude Code 技能提交前两道静态检查"
description: "基于 macOS 与 uv 隔离环境，用 SkillEvaluator 1.5.0 做双端档案与 Tier 1 静态门禁，复现断链并给出脚本与人工核对计划。"
last_verified: 2027-01-02
---

# 用 NVIDIA SkillEvaluator 1.5.0 建立 Codex CLI 与 Claude Code 技能提交前两道静态检查

最后核验 2027-01-02 · [返回教程总目录](../教程总目录.md)

`h.json` 中 `codex`（`0.166.0`）与 `claude-code`（`2.1.316`）都报 `loads`，但 `validate --tiers 1` 会因缺少 `references/template.md` 报错；本教程未实际启动客户端，不代表真实交付时已失败，仅复现静态引用断链。对照 [Agent Skills](../basics/agent-skills.md) 与 [Codex CLI](../coding-tools/codex-cli.md)，读者可获得隔离检查环境、断链修复闭环与可复用门禁脚本。

本地运行检查脚本需 Python 3.9+（`python3`），由 `uv` 另建 Python 3.12 虚拟环境执行工具。本例自定放行规则：双目标均 `loads`、校验退出码为 `0` 且唯一全新 JSON 报告无错误/跳过/未完成扫描即可进入人工试用；这只是团队自定门禁，不是官方完整发布资格。

最终产物：

1. `.venv` 中的 `skillevaluator==1.5.0` 环境与 `changelog-writer` 样本。
2. 仅用标准库的 `precheck_skill.py` 与人工核对清单。

## 环境准备与固定版本安装

### 已核验环境与官方来源

- 操作系统与终端：macOS，Bash
- 包管理与虚拟环境工具：[uv 安装文档](https://docs.astral.sh/uv/getting-started/installation/)
- 目标工具与固定版本：`skillevaluator==1.5.0`
  - 代码仓库：[NVIDIA/SkillEvaluator](https://github.com/NVIDIA/SkillEvaluator)
  - 版本发布页：[SkillEvaluator v1.5.0](https://github.com/NVIDIA/SkillEvaluator/releases/tag/v1.5.0)
  - 官方安装文档：[SkillEvaluator Installation](https://docs.nvidia.com/skills/skillevaluator/installation)
  - 兼容性检查文档：[SkillEvaluator Harness Check](https://docs.nvidia.com/skills/skillevaluator/harness-check)

### 创建隔离工作区并安装依赖

从全新的空目录开始，在同一个 Bash 会话中按顺序执行以下全部命令块。使用 `uv` 创建 Python 3.12 隔离虚拟环境，避免污染系统 Python；安装时固定版本号 `1.5.0`，保证团队成员和 CI 环境得到一致的解析规则与报告结构。

```bash
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python skillevaluator==1.5.0
.venv/bin/skillevaluator --version
```

**这一步的原因**：SkillEvaluator 会根据客户端打包的版本档案与自身校验规则演化行为，固定 `skillevaluator==1.5.0` 可防止上游升级悄悄改变退出码或 JSON 顶层字段。

**成功检查**：最后一条命令输出如下内容即表示安装就绪：

```text
skillevaluator, version 1.5.0
```

## 准备最小可信样本（故意省略模板文件）

我们不注册任何本地客户端，仅创建一个自包含的最小技能目录 `changelog-writer`。它的 `SKILL.md` 正文引用了 `references/template.md`，但我们故意先不创建这个模板文件，以便真实复现“第一道检查通过、第二道检查失败”的场景。

```bash
mkdir -p changelog-writer
cat <<'EOF' > changelog-writer/SKILL.md
---
name: changelog-writer
description: Prepare release notes from a supplied list of changes when the user asks for a product changelog or migration summary.
---

# Release notes

Read the changelog template in [template](references/template.md). Group the supplied changes into fixes and new features. Do not guess release dates. Mark missing values as unknown.

## Example

Input: Fixed export failure.

Output: Fixes — Export no longer fails.
EOF
```

**这一步的原因**：`SKILL.md` 头部拥有合法的 `name` 和 `description`，格式上完全符合基础规范；但正文指令明确要求读取 `references/template.md`，属于运行时强依赖。

**成功检查**：确认当前目录存在 `changelog-writer/SKILL.md`，且尚未创建 `changelog-writer/references` 子目录。

```bash
test -f changelog-writer/SKILL.md && ! test -e changelog-writer/references/template.md && echo "sample ready"
```

## 第一道检查：harness-check 兼容性档案校验

`harness-check` 用来核对技能结构能否被指定的客户端版本档案加载。我们同时传入 `codex,claude-code`，并将结果导出为 JSON 文件 `h.json`。

```bash
.venv/bin/skillevaluator harness-check changelog-writer --harness codex,claude-code --json h.json
python3 - <<'EOF'
import json
from pathlib import Path

data = json.loads(Path("h.json").read_text(encoding="utf-8"))
compat = data["harness_compatibility"]
assert isinstance(compat, dict) and len(compat) == 1
skill_path, entries = next(iter(compat.items()))
print("checked_path:", skill_path)
for item in entries:
    print(item["harness"], item["status"], item["verified_version"])
EOF
```

**成功检查**：实测输出包含 `codex`（档案版本 `0.166.0`）和 `claude-code`（档案版本 `2.1.316`），且 `status` 均为 `loads`。

> **关键边界提示**：`harness-check` 只是基于软件打包的客户端版本档案做静态兼容性判断，该命令属于 advisory（建议性）检查，退出码为 `0` **不能**证实客户端在真实会话中一定能触发该技能，也**不能**证实技能内部引用的文件齐全或任务能完成。

## 第二道检查：validate --tiers 1 静态校验（复现故障）

现在执行第二道检查。**首次运行时，SkillEvaluator 可能会联网下载并校验 `SkillSpector` 和 `Gitleaks` 组件，因此并非全程离线**；请确保当前网络环境允许完成首次初始化。

我们显式指定 `--tiers 1`，不省略该参数，这样工具只执行本地静态与安全扫描，**不发送任何模型 API 请求**。同时使用 `if` 捕获返回码，避免脚本直接吞掉失败或中断在错误现场。

```bash
if .venv/bin/skillevaluator validate changelog-writer --tiers 1 --report json --output-dir before; then
    echo "before validate exit: 0"
else
    rc=$?
    echo "before validate exit: $rc"
fi
```

**成功检查（预期故障）**：
- 命令返回非零退出码（实测为 `1`）。
- 终端输出或报告中出现断链报错：`Dead link in SKILL.md: references/template.md`，通过项为 `8/9`。
- `before` 目录内会生成 `BENCHMARK.md` 以及一个形如 `skillevaluator-output-*.json` 的报告文件。

下面用 Python 标准库读取 `before` 目录中的唯一 JSON 报告，核对顶层字段：

```bash
python3 - <<'EOF'
import json
from pathlib import Path

reports = sorted(Path("before").glob("skillevaluator-output-*.json"))
assert len(reports) == 1, f"expected 1 report, got {len(reports)}"
data = json.loads(reports[0].read_text(encoding="utf-8"))
for key in (
    "version",
    "overall_passed",
    "overall_status",
    "incomplete_scans",
    "total_skipped",
    "total_errors",
):
    print(f"{key}: {data.get(key)!r}")
EOF
```

在故障状态下，关键字段实测为：
- `overall_passed`: `False`（布尔值）
- `overall_status`: `'failed'`
- `incomplete_scans`: `[]`
- `total_skipped`: `0`
- `total_errors`: `1`

**区分“真实内容失败”与“扫描未完成”**：这里 `incomplete_scans` 为空列表 `[]`、`total_skipped` 为 `0`、`total_errors` 为 `1`，说明所有 Tier 1 扫描器均已完整执行，失败确实来自技能内容本身（缺少 `references/template.md`）。如果未来遇到 `incomplete_scans` 非空或 `total_skipped > 0`，即使错误数为 `0`，也不能判定为内容通过，而应排查网络、依赖下载或扫描器运行环境。

## 修复断链并换用新目录重测

根据报错补齐 `changelog-writer/references/template.md`，注意必须保留干净的输出目录 `after`，避免与 `before` 中的旧报告混杂。

```bash
mkdir -p changelog-writer/references
cat <<'EOF' > changelog-writer/references/template.md
# Release

Date: {date}

## New features

## Fixes
EOF
```

再次执行 `--tiers 1` 校验，输出到 `after` 目录：

```bash
if .venv/bin/skillevaluator validate changelog-writer --tiers 1 --report json --output-dir after; then
    echo "after validate exit: 0"
else
    rc=$?
    echo "after validate exit: $rc"
fi
```

核对 `after` 目录中的 JSON 报告字段：

```bash
python3 - <<'EOF'
import json
from pathlib import Path

reports = sorted(Path("after").glob("skillevaluator-output-*.json"))
assert len(reports) == 1, f"expected 1 report, got {len(reports)}"
data = json.loads(reports[0].read_text(encoding="utf-8"))
for key in (
    "version",
    "overall_passed",
    "overall_status",
    "incomplete_scans",
    "total_skipped",
    "total_errors",
):
    print(f"{key}: {data.get(key)!r}")
EOF
```

**成功检查**：
- 命令退出码为 `0`，通过项为 `9/9`。
- 终端提示 `Publication eligibility: Incomplete`——这是**正常现象**，因为我们刻意只运行了 Tier 1，未执行需要额外环境或模型调用的 Tier 2/3。
- 报告顶层字段实测为：`overall_passed: True`、`overall_status: 'passed'`、`incomplete_scans: []`、`total_skipped: 0`、`total_errors: 0`。

## 修复前后结果对照

| 检查维度 | 修复前（`before`） | 修复后（`after`） |
| --- | --- | --- |
| `harness-check`（codex `0.166.0`） | `loads` | `loads` |
| `harness-check`（claude-code `2.1.316`） | `loads` | `loads` |
| `validate --tiers 1` 退出码 | `1` | `0` |
| 检查通过比例 | `8/9`（缺失 `references/template.md`） | `9/9` |
| `overall_passed` | `False` | `True` |
| `overall_status` | `failed` | `passed` |
| `incomplete_scans` | `[]` | `[]` |
| `total_skipped` | `0` | `0` |
| `total_errors` | `1` | `0` |
| 发布资格（Publication eligibility） | 未通过 / 未完整评估 | `Incomplete`（未跑 Tier 2/3） |

## 编写可复用的 Python 提交前检查脚本

在日常维护中，每次手动敲两条命令并肉眼核对 JSON 字段容易遗漏异常。下面编写一个仅使用 Python 标准库的脚本 `precheck_skill.py`，把两道检查封装为统一的提交前门禁。它具备以下保护机制：
1. 强制将报告输出到被测技能目录之外的独立全新目录（使用 `tempfile.mkdtemp` 或指定不存在的新目录），绝不依赖旧报告文件，也不会把报告写进待提交的技能目录。
2. 逐项校验 `harness-check` 退出码、字典结构与 `codex`、`claude-code` 两个目标的 `loads` 状态。
3. 逐项校验 `validate --tiers 1` 退出码、唯一生成的 `skillevaluator-output-*.json` 文件，以及 `overall_passed`、`overall_status`、`incomplete_scans`、`total_skipped`、`total_errors` 全部达标；任何缺失、异常或未完成扫描均直接判定不通过并返回非零退出码。

```bash
cat <<'EOF' > precheck_skill.py
import json
import subprocess
import sys
import tempfile
from pathlib import Path

REQUIRED_HARNESSES = ("codex", "claude-code")
SKILL_EVALUATOR = Path(".venv/bin/skillevaluator")


def fail(message: str) -> None:
    print(f"PRECHECK FAILED: {message}", file=sys.stderr)
    sys.exit(1)


def main() -> None:
    if len(sys.argv) != 2:
        fail("usage: python3 precheck_skill.py <skill_dir>")

    skill_dir = Path(sys.argv[1]).resolve()
    if not skill_dir.is_dir():
        fail(f"skill directory not found: {skill_dir}")
    if not SKILL_EVALUATOR.is_file():
        fail(f"skillevaluator binary not found: {SKILL_EVALUATOR}")

    # 报告目录始终位于被测技能目录之外，且每次使用全新临时目录
    report_root = Path(tempfile.mkdtemp(prefix="skill-precheck-"))
    harness_json = report_root / "h.json"
    validate_out = report_root / "validate"
    print(f"report_dir: {report_root}")

    # 第一道检查：harness-check
    h_cmd = [
        str(SKILL_EVALUATOR),
        "harness-check",
        str(skill_dir),
        "--harness",
        ",".join(REQUIRED_HARNESSES),
        "--json",
        str(harness_json),
    ]
    h_proc = subprocess.run(h_cmd, check=False)
    if h_proc.returncode != 0:
        fail(f"harness-check exited with {h_proc.returncode}")
    if not harness_json.is_file():
        fail("harness-check JSON output missing")

    try:
        h_data = json.loads(harness_json.read_text(encoding="utf-8"))
        compat = h_data["harness_compatibility"]
        if not isinstance(compat, dict) or len(compat) != 1:
            fail("harness_compatibility must be a dict with a single path key")
        _, entries = next(iter(compat.items()))
        if not isinstance(entries, list):
            fail("harness_compatibility value must be a list")
    except (KeyError, ValueError, TypeError) as exc:
        fail(f"invalid harness-check JSON: {exc}")

    status_map = {
        entry.get("harness"): (entry.get("status"), entry.get("verified_version"))
        for entry in entries
        if isinstance(entry, dict)
    }
    for target in REQUIRED_HARNESSES:
        status, ver = status_map.get(target, (None, None))
        print(f"harness {target}: status={status!r}, verified_version={ver!r}")
        if status != "loads":
            fail(f"target {target} did not report loads (got {status!r})")

    # 第二道检查：validate --tiers 1
    v_cmd = [
        str(SKILL_EVALUATOR),
        "validate",
        str(skill_dir),
        "--tiers",
        "1",
        "--report",
        "json",
        "--output-dir",
        str(validate_out),
    ]
    v_proc = subprocess.run(v_cmd, check=False)
    if v_proc.returncode != 0:
        fail(f"validate --tiers 1 exited with {v_proc.returncode}")

    reports = sorted(validate_out.glob("skillevaluator-output-*.json"))
    if len(reports) != 1:
        fail(f"expected exactly 1 JSON report, found {len(reports)}")

    try:
        v_data = json.loads(reports[0].read_text(encoding="utf-8"))
    except ValueError as exc:
        fail(f"invalid validate JSON report: {exc}")

    checks = {
        "overall_passed": v_data.get("overall_passed") is True,
        "overall_status": v_data.get("overall_status") == "passed",
        "incomplete_scans": v_data.get("incomplete_scans") == [],
        "total_skipped": v_data.get("total_skipped") == 0,
        "total_errors": v_data.get("total_errors") == 0,
    }
    for name, ok in checks.items():
        print(f"report {name}: {v_data.get(name)!r} -> {'OK' if ok else 'FAIL'}")
        if not ok:
            fail(f"report field check failed: {name}")

    print("PRECHECK PASSED: eligible for manual trial (Tier 2/3 not executed).")


if __name__ == "__main__":
    main()
EOF
python3 precheck_skill.py changelog-writer
```

**成功检查**：脚本输出 `codex` 与 `claude-code` 均为 `loads`、五个报告顶层字段全部为 `OK`，最后打印 `PRECHECK PASSED: eligible for manual trial (Tier 2/3 not executed).` 且进程退出码为 `0`。

## 迁移到你自己的技能项目

1. 将 `.venv` 保留在仓库根目录或 CI 缓存中，不要把 `.venv` 和报告目录（如 `before/`、`after/`、`skill-precheck-*/`）提交进 Git。
2. 在你的 `.gitignore` 中加入报告目录模式，防止泄露本地路径与技能正文。
3. 对每个待检查技能分别调用 `python3 precheck_skill.py path/to/your-skill`。不要把多个技能混在一个输出目录里，确保每次运行都对应唯一的新报告。
4. 若你维护的客户端列表变化，按官方 [Harness Check 文档](https://docs.nvidia.com/skills/skillevaluator/harness-check) 确认支持的目标名称后，再调整 `REQUIRED_HARNESSES`。

## 人工试用、反例与内容核对计划

静态检查未发现问题并不能证明全部引用都可用，也无法替代真实客户端运行；本文未在 Codex CLI 或 Claude Code 中实测。

1. **正例触发与模板核对**：输入英文变更列表（如 `Changes: Added CSV export; Fixed timeout on retry. Release date not provided.`），核对是否命中 `changelog-writer`、按 `references/template.md` 输出 `# Release` 与 `Date: unknown`，且条目正确分入 `New features` 与 `Fixes`。
2. **反例不误触发核对**：输入无关英文请求（如 `Explain why git rebase conflicts happen in a feature branch.`），核对不会误加载变更日志技能，也不输出 `## New features` / `## Fixes` 模板。
3. **内容与缺项验收点**：确认不编造发布日期、不吞掉未分组条目、引用模板路径与实际文件一致。

## 按症状排错

| 症状 | 常见原因 | 处理方式 |
| --- | --- | --- |
| `harness-check` 退出码为 `0`，但后续任务找不到模板 | 只看了 `harness-check` 建议性结果，未跑 `validate --tiers 1` | 执行 `precheck_skill.py` 或 `validate --tiers 1` 捕获断链与缺件。 |
| `validate --tiers 1` 报错 `Dead link in SKILL.md` | `SKILL.md` 中的相对链接指向不存在的文件或路径拼写错误 | 按报错路径补齐文件或修正相对链接，换用全新的 `--output-dir` 重测。 |
| `incomplete_scans` 非空或 `total_skipped > 0` | 首次运行联网拉取 `SkillSpector` / `Gitleaks` 失败或被环境拦截 | 检查网络与组件缓存权限，排除环境问题后重新运行；切勿把不完整扫描当作通过。 |
| 报告数量不为 `1`（`expected exactly 1 JSON report`） | 复用了已有旧报告的 `--output-dir` | 始终指向不存在的新目录或由脚本创建的临时目录。 |

## 费用、数据权限与能力边界

- **费用与接入**：本地 `harness-check` 与 `validate --tiers 1` 无 Base URL、模型 ID、认证与 API 费用；仅后续接入模型评测时才涉及外部配置与计费，不承诺任何模型上线、价格或兼容性。
- **首轮联网说明**：实测首次运行会自动下载并校验 `SkillSpector` 与 `Gitleaks`，不能承诺完全离线。
- **隐私与边界**：报告含本地路径与技能正文，切勿公开；仅覆盖 `codex`（`0.166.0`）与 `claude-code`（`2.1.316`）静态检查，不代表支持所有客户端、真实运行或完整发布资格。
- **备份、升级、回滚与卸载（仅文字说明）**：扫描器缓存可能位于虚拟环境之外，清理前切勿盲删。升级前先留存 `uv pip freeze` 快照并备份技能目录；若需调整版本，按发布说明核对后再用固定版本号重装（避免直接套用带占位符的升级命令），回滚时按留存快照重建环境，卸载前先确认缓存归属。

## 官方文档与参考链接

- [NVIDIA/SkillEvaluator 仓库](https://github.com/NVIDIA/SkillEvaluator)
- [SkillEvaluator v1.5.0 发布页](https://github.com/NVIDIA/SkillEvaluator/releases/tag/v1.5.0)
- [SkillEvaluator Installation 文档](https://docs.nvidia.com/skills/skillevaluator/installation)
- [SkillEvaluator Harness Check 文档](https://docs.nvidia.com/skills/skillevaluator/harness-check)
- [uv 安装文档](https://docs.astral.sh/uv/getting-started/installation/)
- 站内关联：[Agent Skills](../basics/agent-skills.md)、[Codex CLI](../coding-tools/codex-cli.md)

如需在完成本地 Tier 1 静态门禁后，进一步规划模型接入对比或预算估算，可参考服务商提供的 [模型广场](https://www.nexotoken.net/official/models) 与 [价格](https://www.nexotoken.net/official/pricing)。

> [!NOTE]
> 本文适用于任何符合对应协议的 API。还没有测试 Key 时，可查看 [教程配套 API](https://www.nexotoken.net/?ref=github)。
