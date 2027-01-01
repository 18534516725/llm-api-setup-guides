---
title: "用 UI UX Pro Max 固化 API 用量仪表盘设计规范与 CSS 交付"
description: "固定仓库拉取脚本，生成主规范与页面覆盖，导出 CSS 变量并做对比度与键盘验收"
last_verified: 2027-01-01
---

# 用 UI UX Pro Max 固化 API 用量仪表盘设计规范与 CSS 交付

最后核验 2027-01-01 · [返回教程总目录](../教程总目录.md)

同一个 `developer tools analytics dashboard` 关键词，在主规范里会推 `Scroll-Triggered Storytelling`，但真正落到用量页时，`Usage` 页建议的是高密度 12 列；配色上橙底配白字只有 `2.80:1`，换成 `--color-on-accent` 后能跑到 `6.37:1`。把这套规则跑通之后，本地就能直接打开可折叠的 API 用量卡，按 `Enter` 收起、按 `Space` 展开。

按这篇教程走完，你会拿到 `design-system/meter/MASTER.md`、`design-system/meter/pages/usage.md`、`tokens.css` 以及做变量对比度核对的 `check_contrast.py`。开始前先在本地建好 `meter-ui-work` 工作区，把固定快照拉进 `ui/` 子目录并留一份基线样本，再生成这几份文件做对照。

## 适用平台、费用与权限边界

本教程限定 **Bash** 环境、**macOS / Linux 或 WSL2**，以及 **Python 3.12**。脚本本身是纯本机检索与模板生成工具，不需要安装全局 Skill，不需要登录账号，也不需要 API Key、Base URL 或模型 ID。

这与可选的 Agent 客户端是两回事：如果你后续把生成的规范交给 Codex 或 Claude Code 做改稿，客户端的计费、额度、密钥与网络代理属于客户端配置边界，不在本工具校验范围内。文件权限上，只需对新建工作目录有读写权限，以及访问公开 Git 仓库的网络出站权限。

## 拉取固定版本并做最小验证

不要直接用浮动分支拉取上游，防止某天脚本参数或模板变更导致改稿结果突变。仓库根地址见 [UI UX Pro Max 仓库](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill)，对应锁定提交见 [固定提交快照](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/tree/c5bf3c9af7498dd38ffc0cf74b3c244208d42ea6)。

先创建空目录并初始化 `ui` 子目录。单独用 `read -r REPO` 接收仓库根链接，手动粘贴后按回车，避免把下一条命令吞进去：

```bash
mkdir -p meter-ui-work && cd meter-ui-work
mkdir -p ui
git -C ui init
read -r REPO
```

确认输入为仓库根链接后，再执行拉取与提交校验：

```bash
git -C ui remote add origin "$REPO"
git -C ui fetch --depth 1 origin c5bf3c9af7498dd38ffc0cf74b3c244208d42ea6
git -C ui checkout --detach FETCH_HEAD
git -C ui rev-parse HEAD
python3 --version
```

确认输出为 `c5bf3c9af7498dd38ffc0cf74b3c244208d42ea6` 且 Python 为 `3.12.x` 后，检查脚本存在性并运行已实测命令：

```bash
u=ui/src/ui-ux-pro-max/scripts/search.py
ls -l "$u"
python3 "$u" --help
python3 "$u" "error summary validation" --domain ux -n 1
```

这一步的观察重点是：UX 检索应返回 `Focusable Error Summary` 一类可聚焦错误摘要建议，而不是泛泛的“加个红色提示框”。先用单条查询验证脚本路径与编码正常，再生成整套规范。

## 生成主规范、页面覆盖与 CSS 变量

接着从父工作目录执行三条设计系统命令，分别生成全局主规范、`/usage` 页面覆盖文件与 CSS 变量导出：

```bash
u=ui/src/ui-ux-pro-max/scripts/search.py
python3 "$u" "developer tools analytics dashboard" --design-system -p Meter -f markdown --persist
python3 "$u" "developer tools analytics dashboard" --design-system -p Meter --persist --page usage -f markdown
python3 "$u" "developer tools analytics dashboard" --design-system -p Meter --tokens css > tokens.css
```

执行后会得到三个关键产物：

1. 主规范：`design-system/meter/MASTER.md`
2. 页面覆盖：`design-system/meter/pages/usage.md`
3. 变量文件：`tokens.css`

### 冲突处理：为什么不能盲信首页模板

实际跑下来，`design-system/meter/pages/usage.md` 偏向 **Dashboard / Data View、12 列布局、高信息密度**，这符合 API 用量台账的看数需求；但主规范或首页模板有时会推荐 **Scroll-Triggered Storytelling** 和 **Dark Mode (OLED)**。做控制台时必须舍弃前者：滚动叙事会打断配额告警与账单核对的定位速度，纯黑 OLED 在长时间盯屏时也容易让次级边框发糊。

处理原则很简单：以 `MASTER.md` 承接品牌与基础变量，以 `pages/usage.md` 覆盖布局密度与表格规则；**覆盖只是文档与变量层的约定，浏览器不会自动应用页面覆盖**。此外，重跑时不要习惯性加 `--force` 盲覆已有改动，先对比差异再决定是否保留人工修正。

变量命名上，核对 `tokens.css` 是否包含 `--color-background`（`#0F0F23`）、`--color-foreground`（`#F8FAFC`）、`--color-card`（`#1B1B30`）、`--color-card-foreground`（`#F8FAFC`）、`--color-accent`（`#F97316`）、`--color-on-accent`（`#0F172A`）与 `--color-ring`（`#FFFFFF`）即可，无需在页面里重复贴整段声明。

## 进阶实战：离线用量概览卡与对比度门禁

有了 `tokens.css` 之后，先做一张不依赖外网、可直接用浏览器打开的用量概览卡。卡内为**演示数据**，各项明细与总计严格相符（`980,000 + 304,500 = 1,284,500` tokens，`4,120 + 920 = 5,040` 次请求，`$18.40 + $2.15 = $20.55`）。唯一强调控件是橙底深色字的原生 `<summary>`，不放装饰性假按钮：

```bash
cat <<'EOF' > usage-card.html
<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Meter API 用量概览（演示数据）</title>
  <link rel="stylesheet" href="./tokens.css" />
  <style>
    * { box-sizing: border-box; }
    body {
      margin: 0;
      padding: 20px;
      background: var(--color-background);
      color: var(--color-foreground);
      font-family: ui-sans-serif, system-ui, -apple-system, sans-serif;
      overflow-wrap: anywhere;
    }
    .card {
      max-width: 720px;
      margin: 0 auto;
      padding: 20px;
      border-radius: 12px;
      background: var(--color-card);
      color: var(--color-card-foreground);
      border: 1px solid rgba(248, 250, 252, 0.16);
    }
    .kpi {
      font-size: 28px;
      font-weight: 700;
      margin: 12px 0 6px;
    }
    details {
      margin-top: 14px;
    }
    summary {
      display: inline-block;
      cursor: pointer;
      padding: 10px 14px;
      border-radius: 8px;
      background: var(--color-accent);
      color: var(--color-on-accent);
      font-weight: 700;
      list-style: none;
    }
    summary:focus-visible {
      outline: 3px solid var(--color-ring);
      outline-offset: 3px;
    }
    table {
      width: 100%;
      border-collapse: collapse;
      margin-top: 14px;
      font-size: 14px;
    }
    th, td {
      text-align: left;
      padding: 8px 6px;
      border-bottom: 1px solid rgba(248, 250, 252, 0.12);
    }
    tfoot td {
      font-weight: 700;
      border-top: 1px solid rgba(248, 250, 252, 0.28);
    }
  </style>
</head>
<body>
  <main class="card" aria-labelledby="card-title">
    <h1 id="card-title" style="margin:0;font-size:18px;">Meter 用量概览（演示数据，总数相符）</h1>
    <p class="kpi">1,284,500 tokens</p>
    <p style="margin:0 0 12px;opacity:0.9;">累计 5,040 次请求，估算总额 $20.55（仅为离线演示数据）。</p>
    <details open>
      <summary>展开或收起模型明细</summary>
      <table>
        <thead>
          <tr><th>模型槽位</th><th>Tokens</th><th>请求数</th><th>估算费用</th></tr>
        </thead>
        <tbody>
          <tr><td>primary-chat</td><td>980,000</td><td>4,120</td><td>$18.40</td></tr>
          <tr><td>batch-embed</td><td>304,500</td><td>920</td><td>$2.15</td></tr>
        </tbody>
        <tfoot>
          <tr><td>合计</td><td>1,284,500</td><td>5,040</td><td>$20.55</td></tr>
        </tfoot>
      </table>
    </details>
  </main>
</body>
</html>
EOF
```

接下来用 Python 标准库从 `tokens.css` 读取变量，按 [对比度规范](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html) 使用 `0.04045` 线性化阈值计算相对亮度与对比度。若缺少关键变量，直接报错退出，绝不静默回退预设色：

```bash
cat <<'EOF' > check_contrast.py
import re
import sys
from pathlib import Path

REQUIRED = ("--color-accent", "--color-on-accent", "--color-ring")

def parse_vars(css_text: str) -> dict[str, str]:
    pairs = re.findall(r"(--[a-zA-Z0-9_-]+)\s*:\s*(#[0-9a-fA-F]{6})\b", css_text)
    return {k: v.upper() for k, v in pairs}

def rel_luminance(hex_color: str) -> float:
    vals = []
    for i in (1, 3, 5):
        c = int(hex_color[i:i+2], 16) / 255.0
        vals.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    r, g, b = vals
    return 0.2126 * r + 0.7152 * g + 0.0722 * b

def ratio(fg: str, bg: str) -> float:
    l1, l2 = rel_luminance(fg), rel_luminance(bg)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)

css_path = Path(sys.argv[1] if len(sys.argv) > 1 else "tokens.css")
if not css_path.exists():
    print(f"ERROR: missing css file: {css_path}", file=sys.stderr)
    sys.exit(2)

vars_map = parse_vars(css_path.read_text(encoding="utf-8"))
missing = [k for k in REQUIRED if k not in vars_map]
if missing:
    print(f"ERROR: missing required CSS variables: {', '.join(missing)}", file=sys.stderr)
    sys.exit(1)

accent = vars_map["--color-accent"]
on_accent = vars_map["--color-on-accent"]

cases = [
    ("橙色按钮 + 白字(对照)", "#FFFFFF", accent),
    ("橙色按钮 + --color-on-accent", on_accent, accent),
]
failed = False
for label, fg, bg in cases:
    r = ratio(fg, bg)
    ok = r >= 4.5
    print(f"{label}: {fg} on {bg} -> {r:.2f}:1 (pass>=4.5: {ok})")
    if label.endswith("--color-on-accent") and not ok:
        failed = True

if failed:
    sys.exit(1)
EOF
python3 check_contrast.py tokens.css
```

实测结论很明确：`#FFFFFF` 配 `#F97316` 只有 **2.80:1**，达不到普通文本 `4.5:1`；换成 `--color-on-accent`（`#0F172A`）后为 **6.37:1**，可直接通过门禁。

### 键盘、换行与竖屏手测

- **键盘焦点**：按 `Tab` 聚焦到 `<summary>`，确认外侧 `3px` 轮廓清晰无裁切；按 `Enter` 或 `Space` 能折叠/展开明细。
- **换行与竖屏**：把视口切到 `375x812` 竖屏，检查长模型名与数字是否自然换行、表格不撑爆横向滚动条。

## 改稿实战：参照三份规范修改现有项目与逐次回退

如果你要把规范交给 Codex CLI 或 Claude Code 做后续页面改稿，可先参考 [Codex CLI 接入](codex-cli.md) 与 [Agent Skills](../basics/agent-skills.md)。在可选的 AI 接入前，先核对边界：

> [!NOTE]
> 本文适用于任何符合对应协议的 API。还没有测试 Key 时，可查看 [教程配套 API](https://www.nexotoken.net/?ref=github)。

给 Agent 的改稿指令应明确锁定三份文件：

```text
请严格依据 design-system/meter/MASTER.md、design-system/meter/pages/usage.md 与 tokens.css 修改现有用量页。
保留 12 列高密度数据视图，丢弃滚动叙事与纯黑 OLED 假定。
按钮与强调控件禁止使用白字配 #F97316，必须使用 var(--color-on-accent) 与 var(--color-ring) 焦点环。
```

### 如何判定改坏了，以及逐次回退

改完后先跑只检查变量的对比度脚本 `python3 check_contrast.py tokens.css`（注意：该脚本只核对变量定义与色值，不检查 DOM 渲染与交互状态），再做浏览器复核。出现以下任一信号即判定改坏：

1. 对比度脚本报缺变量或真实前景色低于 `4.5:1`。
2. 强调控件退化成白字橙底或丢失 `:focus-visible`。
3. 375px 竖屏出现横向溢出或页面被改成滚动叙事。

由于本教程项目只有 `ui/` 子目录是 Git 仓库，父工作目录 `meter-ui-work` 及外层样式/规范文件并未纳入 Git 版本管理，因此绝不能用覆盖工作区的命令整仓回退。建议先将当前可用文件存为基线样本（例如复制到 `.baseline/` 或归档目录），再在副本上改稿；对照基线做文本/色值比对后，由人工决定逐层回退，并完整保留未提交工作：

- **第 1 步（回退样式变量）**：若改稿动了色值，先用基线样本里的 `tokens.css` 覆盖当前副本，并重跑 `python3 check_contrast.py tokens.css`；若 `ui/` 内有单独纳入跟踪的样式文件，仅按人工核对结果局部替换，不整仓洗掉未提交改动。
- **第 2 步（回退页面覆盖）**：若表格密度或布局被改乱，用基线样本中的 `design-system/meter/pages/usage.md` 还原覆盖说明，再让 Agent 重做该组件。
- **第 3 步（回退业务组件）**：仅针对出错的页面组件对照基线样本或手工还原 `src/pages/usage.*`，保留其余已验收文件与未提交工作。

缺变量排错顺序：

1. 先核对脚本报错里点名的变量名是否与 `tokens.css` 完全一致，确认是否只是导出截断或拼写差异。
2. 确认 `check_contrast.py` 只检查变量不检查 DOM：即使变量齐全，仍需在浏览器里复核计算样式、`:focus-visible` 与 `375x812` 竖屏布局。
3. 若基线样本中存在该变量，直接从基线补齐并重跑 `python3 check_contrast.py tokens.css`；若基线也缺失，则回到规范源重新生成后补齐。

## 费用、隐私与按症状排查

本流程仅在本地处理规范文本与演示数据，不上传业务日志；若截图送审给云端模型，注意先遮蔽账号、Key 前缀与真实账单金额。

| 症状 | 常见原因 | 处理办法 |
| --- | --- | --- |
| 找不到 `search.py` | 不在父工作目录执行 | 回到 `meter-ui-work` 再核对 `ui/src/ui-ux-pro-max/scripts/search.py` |
| `check_contrast.py` 报错退出 | `tokens.css` 缺变量或为空（仅查变量，不查 DOM） | 先存/对照基线样本补齐变量，再重跑 `python3 check_contrast.py tokens.css` |
| 改稿仍出现白字橙底 | 组件硬编码了 `#fff` | 全局检索色值并改回 `var(--color-on-accent)` |

## 备份、恢复、升级与卸载

- **备份**：先存基线样本——将 `design-system/meter/`、`tokens.css`、`check_contrast.py` 与当前未提交改动一并复制到独立基线目录或打包归档，作为比对与人工回退参照。
- **恢复**：若需恢复固定提交 `c5bf3c9af7498dd38ffc0cf74b3c244208d42ea6`，先保留当前未提交工作与基线样本，再在 `ui` 子目录内按固定提交检出/分离头指针（例如 `git -C ui fetch` 后切到该提交快照，或在新目录拉取固定提交做对照），随后对照基线样本逐文件还原被改坏的 `MASTER.md` 或 `pages/usage.md`。
- **升级**：先在独立目录拉取新提交并跑 `check_contrast.py`，确认无破坏性变更后再替换 `ui/`。
- **卸载**：关闭占用该目录的终端与编辑器后，直接关闭当前会话/终端即完成退出；随后由你在文件管理器或上层目录手动移除 `meter-ui-work` 即可。

## 官方来源与相关教程

- [UI UX Pro Max 仓库](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill)
- [固定提交快照](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/tree/c5bf3c9af7498dd38ffc0cf74b3c244208d42ea6)
- [Codex CLI 接入](codex-cli.md)
- [Agent Skills](../basics/agent-skills.md)
- [对比度规范](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html)
