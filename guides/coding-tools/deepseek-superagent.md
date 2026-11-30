---
title: DeepSeek SuperAgent 中文教程：安装、GitHub 接单与安全验收
description: 从 DSH Bundle 安装到 GitHub Issue 接单，说明 dsh-superagent 的账号隔离、授权名单、工作目录、状态检查和研究原型边界。
---

# DeepSeek SuperAgent 中文教程：安装、GitHub 接单与安全验收

> 最后核验：2026-11-30。适用于官方 `dsh-superagent-prototype` 当前公开部署流程。
> 这是研究参考原型，不是正式 DeepSeek 产品，也不是生产就绪软件。本文核对公开文档，未连接真实机器人账号执行任务。

[← 返回教程总目录](../教程总目录.md)

## 1. 它解决什么问题

普通编程助手需要人打开会话、发送任务。dsh-superagent 则监听指定 GitHub 仓库的通知，也可接收飞书消息，把获得授权的请求转换成工作单，再交给执行会话处理。

它不是一个 `pip install` 后运行 `main.py` 的 Python 项目，而是运行在 DeepSeek Harness（DSH）中的 Bundle。理解这一点，可以避免照着早期二手教程安装错运行时。

| 对象 | 可以怎样理解 |
|---|---|
| Source | GitHub、飞书等消息入口 |
| Trigger | 新评论等单条事件 |
| Policy | 谁可以派活、哪些事件可以接单 |
| Ticket | 一项有明确生命周期的任务 |
| Executor | 在独立会话和目录中执行任务的工作者 |

适合先在测试仓库研究 Issue 到 PR 的工作流。不建议第一次就接入包含生产凭证、支付逻辑或大量客户数据的仓库。

## 2. 先准备环境和账号

根据官方部署指南，准备 Node.js 22.19+ 或 24+、pnpm、Git 2.32+、Python 3.8+、tmux，以及 GitHub CLI 2.48+。依赖版本仍应服从当前检出的 `package.json`。

```bash
node --version
pnpm --version
git --version
python3 --version
tmux -V
gh --version
```

另外需要：

1. 一个 github.com 测试仓库；当前部署文档不支持 GitHub Enterprise Server。
2. 专门给 Agent 使用的 GitHub 用户账号，并授予该仓库必要权限。
3. 独立的 GitHub CLI 凭证目录，不能直接复用你的管理员登录。
4. 已为 DSH 配好的模型服务和足够小的测试预算。

官方当前方案读取用户通知，因此“给 GitHub App 装好权限”不能代替 Agent 用户账号。

## 3. 安装 Bundle

下面对应官方部署指南给出的公开 DSH 版本。升级前先核对仓库 `engines.dsh`，不要把“最新版本”当作必然兼容。

```bash
pnpm add -g @deepseek-ai/dsh@0.2.1-rc.3
git clone https://github.com/deepseek-ai/dsh-superagent-prototype.git
cd dsh-superagent-prototype
pnpm install
pnpm build
```

如果 pnpm 报全局安装目录未配置，先按 pnpm 的提示配置全局目录并重新打开终端。不要用 `sudo` 绕过环境问题。

仅在**从未创建过 `superagent` Profile 的首次安装**执行：

```bash
dsh superagent --from-default-profile web --dump-config > /dev/null
dsh plugin --profile superagent add "link:$PWD"
```

注意：官方明确提醒，重新执行 Profile 创建命令可能替换已有 Profile 并删除机器配置。它不是更新命令。

## 4. 配机器配置和工作权限

以仓库 `examples/profile.cordis.patch.yml` 为起点，配置到 `~/.dsh/profiles/superagent/cordis.patch.yml`。如果文件已存在，先备份并逐项合并，不要直接覆盖。

最重要的检查项：

- `stateDir` 使用专用绝对路径，存放状态数据库和工作目录。
- 管理面板保持回环地址访问，不直接暴露公网。
- Source 填测试仓库的 `owner/name` 和 Agent 专用 CLI 的绝对路径。
- Policy 加入允许派活的真实账号；空名单不能接单，不应为省事放开所有人。
- Execution 为每项任务准备独立 checkout/worktree，不能让多个任务共用一个脏目录。
- 不复制个人 Git 配置、云凭证或生产 `.env` 到 Agent 操作系统账号。

尤其要注意：官方 Router/Worker Preset 使用 `danger-full-access`。凭证包装脚本只是选账号，不是安全沙箱；最稳妥的隔离起点是专用操作系统用户或受控虚拟机。

## 5. 启动并完成面板设置

```bash
scripts/dsh-superagent start
scripts/dsh-superagent status
```

打开启动日志打印的地址，在 Superagent 面板完成 Sources、Policy、Execution 和团队提示设置。首次显示需要 setup 是正常情况，不代表反复重启就能修好。

| 状态退出码 | 应对 |
|---|---|
| 0 | 服务正常；继续看 Source 和任务状态 |
| 1 | 运行时不可用或实例异常；先读日志 |
| 2 | Source、名单同步等局部错误；修配置或账号 |
| 3 | 等待 setup；完成缺失项目 |

不要将所有非零状态都配置成无限重启。

## 6. 做一次低风险接单验收

从允许名单中的人类账号，新发一条 Issue 或评论：

```text
@你的Agent账号 请检查 README 中的失效目录链接。
先列出发现，不修改业务代码，不合并 PR，不访问仓库外文件。
```

按顺序确认：

1. 新消息进入 Source，随后出现 Ticket。
2. 执行会话使用预期的测试模型、测试账号和独立目录。
3. 任务范围没有扩大到业务代码或仓库外路径。
4. 回复回到原始讨论，若有 PR，保持等待人工审查。
5. 检查模型调用次数、耗时和日志中是否混入秘密。

编辑旧 Issue 正文增加 mention 不一定生成新通知；排查时应新发评论，不要重复创建十几个相同任务。

## 7. 常见问题与停止方式

| 现象 | 优先检查 |
|---|---|
| 完全没有 Ticket | 是否新消息、是否正确 mention、Source 是否启用、账号是否在名单 |
| GitHub 认证正确但不能推送 | Agent 用户仓库权限、专用 CLI 和仓库自身凭证配置 |
| 任务目录互相污染 | prepare 命令是否真正创建独立 worktree |
| 模型一直重试 | 模型服务预算、限流和会话状态；先暂停接单 |
| 配置改了不生效 | 先看 setup/health，不要重建 Profile |

```bash
scripts/dsh-superagent stop
```

官方停止脚本会请求优雅退出并等待执行者，不应直接强杀会话。升级前等待任务结束、备份状态数据库，再按官方 Upgrade 章节执行依赖更新和重启。

## 8. 上线前的通过条件

至少完成允许账号接单、非允许账号拒绝、重复消息处理、模型不可用、工作目录隔离、人工停止、日志脱敏和备份恢复测试。测试仓库成功一次，不足以证明生产安全。

## 官方资料

- [项目 README 与研究原型声明](https://github.com/deepseek-ai/dsh-superagent-prototype)
- [部署、退出码与账号隔离](https://github.com/deepseek-ai/dsh-superagent-prototype/blob/main/docs/006-deployment.md)
- [首次设置步骤](https://github.com/deepseek-ai/dsh-superagent-prototype/blob/main/SETUP.md)
- [运行时和依赖约束](https://github.com/deepseek-ai/dsh-superagent-prototype/blob/main/package.json)
