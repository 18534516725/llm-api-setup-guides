---
title: "AstrBot 容器连不上宿主机 Ollama：先分清 localhost 与 host.docker.internal"
description: "适用于 Docker Desktop 上的 AstrBot 容器访问宿主机模型服务失败：用最小 HTTP 实验区分地址写错、服务未监听和 Docker 网络问题，并给出恢复方法。本文未实测 AstrBot 与 Ollama 的实际联调。"
last_verified: 2026-12-24
---

# AstrBot 容器连不上宿主机 Ollama：先分清 localhost 与 host.docker.internal

如果 AstrBot 运行在 Docker 容器里，模型供应商地址填成 `localhost` 或 `127.0.0.1`，它访问的是容器自身，而不是宿主机。容器内应使用 Docker Desktop 提供的 `host.docker.internal`。本文适用于 macOS、Windows 或 WSL 中的 Docker Desktop；Linux Docker 的网络实现不同，本文不展开。

最短路径是先做一个不依赖 AstrBot 和 Ollama 的 HTTP 连通实验。它能判断问题出在 Docker Desktop 到宿主机的路径，还是 AstrBot 配置、模型服务监听地址。

## 一、先确认服务在宿主机可访问

在宿主机终端启动一个临时 HTTP 服务：

```bash
python3 -m http.server 18000
```

另开一个终端检查监听情况。macOS 可用：

```bash
lsof -nP -iTCP:18000 -sTCP:LISTEN
```

Linux 可用：

```bash
ss -ltnp | grep 18000
```

预期看到服务确实在监听。注意记录监听地址：`127.0.0.1` 只接受本机回环连接，`0.0.0.0` 或具体网卡地址才可能接受来自 Docker Desktop 的连接。不要为了排查把生产服务随意改成对公网监听。

## 二、用容器验证 host.docker.internal

运行一个临时 Alpine 容器：

```bash
docker run --rm -it alpine sh
```

在容器内安装并使用 curl：

```bash
apk add curl
getent hosts host.docker.internal
curl -v http://host.docker.internal:18000
exit
```

预期结果：

- `getent hosts` 能解析出一个内部 IP；
- `curl` 返回宿主机 HTTP 服务的目录列表或响应内容。

这一步只验证“容器能否通过 `host.docker.internal` 访问宿主机端口”，不验证 AstrBot 本身。

## 三、把实验结果对应到故障

| 现象 | 优先怀疑的根因 | 下一步 |
|---|---|---|
| 容器内 `localhost:端口` 失败，`host.docker.internal:端口` 成功 | AstrBot 仍把宿主机地址写成了回环地址 | 把供应商地址改为 `http://host.docker.internal:<实际端口>` |
| 宿主机 curl 成功，容器 curl 失败 | DNS、Docker Desktop 路由、代理、VPN 或防火墙 | 检查 Docker Desktop 网络设置、系统代理、VPN 和宿主机防火墙 |
| `getent hosts host.docker.internal` 无结果 | 当前环境不适用 Docker Desktop 的该 DNS 名称 | 确认是否真的在 Docker Desktop 中运行；Linux Docker 需另行查阅对应网络方案 |
| 宿主机本身访问失败 | 服务未启动、端口不对或只监听回环地址 | 回到第一步检查监听地址和端口 |
| 临时 HTTP 实验成功，AstrBot 仍失败 | AstrBot 供应商地址、协议、路径或容器未重建 | 核对 AstrBot 模型供应商配置，并重新创建容器使环境变量生效 |

AstrBot 的部署方式和模型供应商配置以项目说明为准，可先查看 [astrbot.md](astrbot.md)。如果使用 Docker Compose，修改环境变量或挂载配置后，通常需要重新执行 `docker compose up -d`，仅重启进程不一定会重新读取 Compose 中的配置。

## 四、常见误判

容器里的 `127.0.0.1` 永远指向容器自身。即使宿主机 Ollama 正常监听，AstrBot 也不会因为填写 `127.0.0.1` 而自动访问宿主机。反过来，`host.docker.internal` 也不是任意服务都能访问的万能地址：目标服务必须监听 Docker Desktop 能到达的接口，宿主机防火墙、VPN 和代理也可能拦截连接。

如果宿主机服务只绑定 `127.0.0.1`，不要直接假设改成 `0.0.0.0` 就安全。应优先使用服务自身支持的受控访问方式，或确认局域网暴露范围和访问控制后再调整。

## 五、失败后的还原方法

临时实验结束后，在宿主机终端按 `Ctrl+C` 停止 `python3 -m http.server 18000`。如果修改了 AstrBot 配置，将供应商地址恢复为修改前的值，再重新创建容器：

```bash
docker compose up -d
```

如果不是 Compose 部署，则按原部署方式重启或重建 AstrBot 容器。修改前最好记录原来的供应商地址、端口和协议，避免只记住 `host.docker.internal` 而忘记原配置。

## 核验范围

最后核验日期：2026-12-24。

本文依据 Docker Desktop 官方网络文档和 AstrBot 项目说明整理，未在真实 AstrBot 容器与 Ollama 服务之间完成实测。文中的 `18000` 仅用于临时连通实验；实际排查时应替换为 Ollama 服务真实监听的端口。Linux Docker、远程 Docker 主机、Kubernetes 和复杂代理环境不在本文验证范围内。

## 官方来源

- <https://docs.docker.com/desktop/features/networking/networking-how-tos/>
- <https://github.com/AstrBotDevs/AstrBot>

返回 [教程总目录](../教程总目录.md)
