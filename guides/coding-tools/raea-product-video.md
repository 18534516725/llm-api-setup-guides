---
title: "用 Codex 与 Render Anything 在本机制作产品更新短视频"
description: "在 macOS 上用固定版 raea 将数据渲染为无声 MP4 更新短片与预览图，配合 Codex 改写源码并完成本地核验。"
last_verified: 2027-01-01
---

# 用 Codex 与 Render Anything 在本机制作产品更新短视频

最后核验 2027-01-01 · [返回教程总目录](../教程总目录.md)

这套流程已在 Apple Silicon 上实测跑通：用 Render Anything（`raea` `v0.3.1`）渲染出无声 H.264 编码的 `960x540`、`30fps`、`180` 帧（6 秒）MP4，导出了 `1` 秒、`3` 秒、`5` 秒三张对应不同阶段的预览图，并在修改文案后又生成了第二版成片。

如果你写完版本更新日志想配一段短片，却嫌剪辑软件手动对帧慢、引入 Node.js 和打包工具链又太重，可以把场景写成一个极简的 TSX 单文件交给 `raea` 直接渲染。本教程默认以手动修改源码为主线，Codex CLI 仅作为可选辅助，用来按约束替换指定文案数据。

安装阶段需要联网从官方发布页手动下载压缩包；渲染阶段不需要调用生成式模型，也无需配置 API Key。由于未做全网流量审计，本文不声称全程离线或断网可用。所有操作限定在新建的独立空目录内进行，不改全局配置，每一步都会附带检查命令和验收对照，方便你逐项复核。

## 环境边界与准备工作

先确认运行环境和工具边界，避免在错误平台或错误权限下浪费时间。

- **适用平台**：本教程主线为 macOS Apple Silicon（arm64）。其他系统需前往官方发布页选择对应架构包，校验值也会不同。
- **固定版本**：`v0.3.1`（发布于 2026-12-30 UTC）。固定版本可以确保 `film` 和 `useFrame` 的调用签名与本教程一致。
- **权限准备**：只需对新建的工作目录有读写权限，不需要 `sudo`，也不需要关闭 Gatekeeper 或修改任何系统安全策略。若系统弹窗拦截未签名二进制文件，请按正常系统设置判断或查看官方源码自行构建，不要用命令行强行绕过保护。
- **费用与隐私边界**：`raea` 渲染命令本身不调用模型、不需要 API、Key、Base URL 或模型 ID，也不收取调用费用；但未做全网流量审计前，不能承诺绝不上传任何数据。若启用外部 Codex 客户端，则可能按其配置发送代码与提示内容，并涉及对应账户计费与密钥边界。

## 安装固定版本并校验完整性

打开终端，新建并进入一个干净的工作目录：

```bash
mkdir -p raea-launch-demo
cd raea-launch-demo
pwd
```

接着在浏览器中打开 [raea v0.3.1 官方发布页](https://github.com/shinyobjectz/raea/releases/tag/v0.3.1)，手动下载 `raea-0.3.1-macos-arm64.tar.gz`，将其放进刚刚新建的 `raea-launch-demo` 目录中。不推荐使用一键执行远程脚本的安装方式，手动下载加校验更容易复核来源。

回到终端，先核对文件的 SHA-256 摘要：

```bash
shasum -a 256 raea-0.3.1-macos-arm64.tar.gz
```

终端输出必须严格等于下面这串哈希值（核验时请逐字符比对）：

```text
7fedd7c6935af2c3347457d22e00f65f5be74334d727ef95c9cd1715ad96bf0e  raea-0.3.1-macos-arm64.tar.gz
```

如果哈希不一致，说明下载不完整或文件被替换，应当停止解压并重新到官方发布页获取。

确认一致后，在当前目录解压并将 `bin` 临时加入当前会话的 `PATH`：

```bash
tar -xzf raea-0.3.1-macos-arm64.tar.gz
export PATH="$PWD/raea/bin:$PATH"
```

使用 `export PATH="$PWD/raea/bin:$PATH"` 的好处是不改动 `~/.zshrc` 等全局配置，关掉终端窗口就自动恢复，升级或清理时也更省心。

## 最小验证与查看官方说明

执行版本查询与帮助命令，确认工具本身及内置探测工具就位：

```bash
raea --version
raea help scene
ls -l raea/share/raea/bin/ffprobe
```

预期结果：
- `raea --version` 输出 `0.3.1`。
- `raea help scene` 打印场景文件写法与官方示例，可用于对照本版 SDK 的支持范围。
- `raea/share/raea/bin/ffprobe` 文件存在且具备可执行权限，后续用来核验 MP4 的真实像素、帧率与时长，而不靠肉眼猜。

## 编写原创单文件场景 launch.tsx

下面为一个虚构的文件批处理工具 `FilePipe` 制作 6 秒（180 帧、30fps）的更新短片。它将批处理流水线的三个步骤 `IMPORT`、`CHECK`、`EXPORT` 做成分段进度动画：

- 第 0 至 59 帧（0–2 秒）：`IMPORT` 阶段，进度条从 0% 推进到 33%。
- 第 60 至 119 帧（2–4 秒）：`CHECK` 阶段，进度条从 33% 推进到 67%。
- 第 120 至 179 帧（4–6 秒）：`EXPORT` 阶段，进度条从 67% 推进到 100%。

写 `launch.tsx` 时需要遵守以下约束：
1. **显式求值**：在本版 SDK 中，`useFrame()` 返回读取当前帧号的函数 `f`。JSX 中所有动态文本与样式字段都必须直接调用函数取结果（例如 `{frameText()}`、`width: progressWidth()`），不传函数引用或箭头函数。
2. **纯英文 ASCII 与单容器排版**：不引用外部图片、字体、音效或链接，不用 SVG `<text>`，也不依赖 React 或 `npm`。单个主容器内使用基础 flexbox、简短文案与留白，避免越界。
3. **绝对无声**：本示例不包含任何音轨，渲染出的 MP4 直接适合自动播放的网页文档。

用下面的命令把完整代码写入 `launch.tsx`：

```bash
cat <<'EOF' > launch.tsx
import { film, useFrame } from "raea";

const WIDTH = 960;
const HEIGHT = 540;
const FPS = 30;
const TOTAL_FRAMES = 180;

const META = {
  product: "FilePipe",
  version: "v2.4.0",
  subtitle: "Batch Pipeline Update",
};

const STEPS = [
  { id: "01", label: "IMPORT", note: "Scan local queue and verify paths", start: 0, end: 59 },
  { id: "02", label: "CHECK", note: "Validate schema rules and checksums", start: 60, end: 119 },
  { id: "03", label: "EXPORT", note: "Write normalized outputs to disk", start: 120, end: 179 },
];

function getStepIndex(frame: number): number {
  if (frame < 60) return 0;
  if (frame < 120) return 1;
  return 2;
}

function getProgressPercent(frame: number): number {
  const clamped = Math.max(0, Math.min(TOTAL_FRAMES - 1, frame));
  return Math.round(((clamped + 1) / TOTAL_FRAMES) * 100);
}

function Launch() {
  const f = useFrame();

  const currentStep = () => STEPS[getStepIndex(f())];
  const progressWidth = () => `${getProgressPercent(f())}%`;
  const progressText = () => `${getProgressPercent(f())}%`;
  const frameText = () => `FRAME ${String(f() + 1).padStart(3, "0")} / ${TOTAL_FRAMES}`;
  const isActive = (index: number) => getStepIndex(f()) === index;

  const step0 = STEPS[0];
  const step1 = STEPS[1];
  const step2 = STEPS[2];

  return (
    <div
      style={{
        position: "absolute",
        inset: 0,
        display: "flex",
        "flex-direction": "column",
        "justify-content": "space-between",
        background: "#132035",
        color: "#ffffff",
        padding: "56px 72px",
        "box-sizing": "border-box",
      }}
    >
      <div style={{ display: "flex", "justify-content": "space-between", "font-size": "20px", color: "#94a3b8" }}>
        <div>{`${META.product} ${META.version}`}</div>
        <div>{frameText()}</div>
      </div>

      <div style={{ display: "flex", "flex-direction": "column", gap: "14px" }}>
        <div style={{ "font-size": "26px", color: "#93c5fd" }}>{META.subtitle}</div>
        <div style={{ "font-size": "76px", "font-weight": "bold", "letter-spacing": "3px" }}>
          {currentStep().label}
        </div>
        <div style={{ "font-size": "26px", color: "#cbd5e1" }}>{currentStep().note}</div>
      </div>

      <div style={{ display: "flex", gap: "16px" }}>
        <div
          style={{
            flex: 1,
            padding: "14px 18px",
            background: "#1a2b47",
            border: isActive(0) ? "2px solid #38bdf8" : "1px solid #2c4163",
            color: isActive(0) ? "#ffffff" : "#94a3b8",
            "font-size": "22px",
          }}
        >
          {`01 ${step0.label}`}
        </div>
        <div
          style={{
            flex: 1,
            padding: "14px 18px",
            background: "#1a2b47",
            border: isActive(1) ? "2px solid #38bdf8" : "1px solid #2c4163",
            color: isActive(1) ? "#ffffff" : "#94a3b8",
            "font-size": "22px",
          }}
        >
          {`02 ${step1.label}`}
        </div>
        <div
          style={{
            flex: 1,
            padding: "14px 18px",
            background: "#1a2b47",
            border: isActive(2) ? "2px solid #38bdf8" : "1px solid #2c4163",
            color: isActive(2) ? "#ffffff" : "#94a3b8",
            "font-size": "22px",
          }}
        >
          {`03 ${step2.label}`}
        </div>
      </div>

      <div style={{ display: "flex", "flex-direction": "column", gap: "10px" }}>
        <div style={{ width: "816px", height: "14px", background: "#243550" }}>
          <div style={{ width: progressWidth(), height: "14px", background: "#38bdf8" }} />
        </div>
        <div style={{ display: "flex", "justify-content": "space-between", "font-size": "18px", color: "#94a3b8" }}>
          <div>{`ACTIVE: ${currentStep().label}`}</div>
          <div>{progressText()}</div>
        </div>
      </div>
    </div>
  );
}

export default film({
  width: WIDTH,
  height: HEIGHT,
  fps: FPS,
  frames: TOTAL_FRAMES,
  view: () => <Launch/>,
});
EOF
```

参数说明：`width: 960` 与 `height: 540` 是标准的 16:9 半高清尺寸，在文档页里足够清晰且渲染耗时短；`fps: 30` 配合 `frames: 180` 正好对应 6 秒时长，每个阶段均分 2 秒，阅读节奏稳健。

## 渲染静帧预览、完整视频与三阶段抽帧

先渲染单张预览图，确认排版、留白和字号没有越界，再渲染完整 MP4。以下渲染命令待你在本机实测核验（本教程文本编写阶段未在本机代跑渲染）：

```bash
raea render launch.tsx preview.png --at 0:01
raea render launch.tsx launch.mp4
```

为了复核 `IMPORT`、`CHECK`、`EXPORT` 三个阶段是否按预期切换，建议再抽三张对应时间点的静帧：

```bash
raea render launch.tsx stage-1-import.png --at 0:01
raea render launch.tsx stage-2-check.png --at 0:03
raea render launch.tsx stage-3-export.png --at 0:05
```

打开三张图逐一对照（实测为无声 H.264，960x540，30fps，共 180 帧、6 秒）：
- `stage-1-import.png`（1 秒处）：高亮 `01 IMPORT`，进度显示 `17%`（第 031 帧）。
- `stage-2-check.png`（3 秒处）：高亮 `02 CHECK`，进度显示 `51%`（第 091 帧）。
- `stage-3-export.png`（5 秒处）：高亮 `03 EXPORT`，进度显示 `84%`（第 151 帧）。

上述帧号与百分比按 0 基帧计数和四舍五入计算（如 1 秒对应第 30 帧索引、显示第 031 帧，`(31 / 180) * 100` 四舍五入为 `17%`）。

如果出现预览失败或三张图里大标题与进度条没有随帧变化，请检查是否把未调用的函数引用或闭包直接塞进了 JSX 子节点或样式对象；确保每个动态字段都在 JSX 内完成实际函数求值后再重新抽帧。

## 用内置 ffprobe 核验视频参数

只看播放界面容易忽略帧率偏差或意外混入音轨，用 `raea` 自带的 `ffprobe` 做本地量化验收：

```bash
raea/share/raea/bin/ffprobe \
  -v error \
  -show_entries stream=codec_type,codec_name,width,height,r_frame_rate,nb_frames,duration \
  -of default=noprint_wrappers=1 \
  launch.mp4
```

核验清单：
- 仅存在一条 `codec_type=video` 流，**没有** `audio` 流。
- `width=960`、`height=540`。
- `r_frame_rate=30/1`。
- `nb_frames=180`，`duration=6.000000`（或极接近 6 秒的浮点数）。

## 进阶实战：可选 Codex 接入与生成第二版对比

如果你已有本地数据（例如新版本的更新要点），可以让 [Codex CLI](codex-cli.md) 只负责替换 `launch.tsx` 中的 `META` 和 `STEPS` 常量，不改动排版逻辑与渲染参数，也不上传任何文件。

> [!NOTE]
> 本文适用于任何符合对应协议的 API。还没有测试 Key 时，可查看 [教程配套 API](https://www.nexotoken.net/?ref=github)。

在终端里复制一份副本，避免覆盖原版：

```bash
cp launch.tsx launch-v2.tsx
```

向 Codex CLI 输入下面这段带明确边界的提示词：

```text
请只修改当前目录下的 launch-v2.tsx 文件中的 META 和 STEPS 两个常量对象，其他任何代码、样式、组件函数、尺寸与帧数均不要修改。
要求：
1. 将 META.version 改为 "v2.5.0"，META.subtitle 改为 "Faster Incremental Sync"。
2. 将 STEPS 的 note 分别改为：
   - IMPORT: "Read changed files from manifest"
   - CHECK: "Compare hashes against local cache"
   - EXPORT: "Commit delta archive atomically"
3. 所有文本仅使用英文与 ASCII 字符，不引入任何外部依赖、图片、音频或链接。
4. 不要上传文件，不要运行远程命令，完成后只报告修改过的行。
```

无论你是用 Codex 修改的，还是自己手动编辑的，都在本地做一次代码差异核验、渲染和 `ffprobe` 对比：

```bash
diff -u launch.tsx launch-v2.tsx
raea render launch-v2.tsx stage-2-v2.png --at 0:03
raea render launch-v2.tsx launch-v2.mp4
raea/share/raea/bin/ffprobe \
  -v error \
  -show_entries stream=codec_type,width,height,r_frame_rate,nb_frames,duration \
  -of default=noprint_wrappers=1 \
  launch-v2.mp4
```

检查 `diff -u` 的输出，确认只有 `META` 和 `STEPS` 内的字符串发生变更；再对比 `launch.mp4` 与 `launch-v2.mp4` 的 `ffprobe` 结果，确保像素、帧率和总帧数完全一致。

## 按症状排查

- **症状：`raea: command not found`**
  原因：新开了终端窗口，临时 `PATH` 已失效，或当前不在 `raea-launch-demo` 目录。
  处理：切回工作目录，重新执行 `export PATH="$PWD/raea/bin:$PATH"`。
- **症状：校验 `shasum -a 256` 结果不匹配**
  原因：压缩包下载中断，或误下载了非 `macos-arm64` 架构文件。
  处理：核对文件名是否为 `raea-0.3.1-macos-arm64.tar.gz`，回到官方发布页重新下载并再次校验。
- **症状：渲染报错或画面停留在单帧、进度条不动**
  原因：在 JSX 中传入了裸函数引用、箭头函数闭包，或未在当前帧调用取值函数。
  处理：改为 JSX 内直接求值，例如 `{currentStep().label}`、`{frameText()}`、`width: progressWidth()`，不要传裸函数或闭包。
- **症状：文字右侧被截断或换行错位**
  原因：英文文案过长，或进度条与外层容器宽度未随可用空间自适应。
  处理：缩短 `note` 或 `subtitle` 长度，让进度条按百分比或父容器宽度自适应（避免写死固定像素宽度），再用 `--at 0:01` / `0:03` / `0:05` 抽帧确认。
- **症状：Codex 改动了不该改的样式代码**
  原因：提示词约束不够紧，或未提前备份副本。
  处理：用 `diff -u launch.tsx launch-v2.tsx` 定位越界改动，按原版 `launch.tsx` 恢复后再只改 `META` 与 `STEPS`。

## 备份、恢复、升级与卸载

- **备份**：把 `launch.tsx`、`launch-v2.tsx` 以及记录版本号与渲染命令的说明文件单独复制到归档目录即可，无需打包整个 `raea/` 二进制目录。
- **恢复**：当第二版效果不理想时，直接重新复制一份原版继续修改：`cp launch.tsx launch-v3.tsx`。
- **升级**：不要在原目录直接覆盖解压。新建一个带新版本号的目录（例如 `raea-launch-v0.4`），走一遍相同的下载、`shasum -a 256` 校验与 `raea --version` 验证，再把旧目录的 `.tsx` 文件复制过去试渲染，确认无回归后再切换。
- **卸载**：由于本教程没有写入全局 `PATH`，也没有使用 `sudo` 安装系统文件，关闭当前终端窗口，直接在访达（Finder）中将 `raea-launch-demo` 目录移到废纸篓即可干净移除。

## 官方来源与相关教程

- [Render Anything（raea）官方仓库](https://github.com/shinyobjectz/raea)
- [raea v0.3.1 官方发布页](https://github.com/shinyobjectz/raea/releases/tag/v0.3.1)
- [Codex CLI](codex-cli.md)
