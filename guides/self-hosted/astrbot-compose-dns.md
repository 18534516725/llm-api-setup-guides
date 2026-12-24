---
title: "AstrBot 容器连接同 Compose 内模型服务的网络配置"
description: "解释 Docker Compose 同网络内服务发现机制，说明服务名、容器端口与宿主机端口的区别"
last_verified: 2026-12-24
---

# AstrBot 容器连接同 Compose 内模型服务的网络配置

[教程总目录](../教程总目录.md) · [相关教程](astrbot.md) · [官方依据](https://docs.docker.com/compose/how-tos/networking/)

当 AstrBot 与大语言模型服务部署在同一个 Docker Compose 项目中时，它们会自动加入同一个默认网络。此时容器间通信使用**容器端口**而非宿主机端口。

## 核心原理

Docker Compose 默认创建 `<项目名>_default` 网络，所有服务加入后可通过服务名直接通信。关键点：

1. **服务发现**：容器通过服务名（而非 IP）访问其他服务
2. **端口使用**：服务间通信使用容器端口（容器内部监听的端口）
3. **IP 动态分配**：每次重启容器 IP 可能变化，服务名保持稳定

## 端口对应表

假设项目目录为 `myapp`，配置如下：

| 服务 | 容器内部监听端口 | 宿主机映射端口 | AstrBot 应使用 |
|------|------------------|----------------|----------------|
| model-llama | 11434 | 11434 | `http://model-llama:11434` |
| model-qwen | 8000 | 8001 | `http://model-qwen:8000` |
| model-glm | 8080 | 9000 | `http://model-glm:8080` |

注意：AstrBot 配置模型 API 地址时，必须使用**容器端口**（第三列），而不是宿主机端口。

## 正确示例

`compose.yaml`：

```yaml
services:
  astrbot:
    image: your/astrbot:latest
    depends_on:
      - llama-model
    environment:
      MODEL_API_URL: "http://llama-model:11434"

  llama-model:
    image: llamacpp:latest
    ports:
      - "11434:11434"
```

AstrBot 容器内访问模型时，URL 使用 `http://llama-model:11434`。这里：
- `llama-model` 是服务名（DNS 名称）
- `11434` 是容器内部监听端口（映射前的端口）

## 反例：错误使用宿主机端口

`compose.yaml`：

```yaml
services:
  astrbot:
    image: your/astrbot:latest
    environment:
      # ❌ 错误：容器内无法访问宿主机映射端口
      MODEL_API_URL: "http://localhost:11434"

  qwen-model:
    image: qwen:latest
    ports:
      - "11434:8000"  # 宿主 11434 → 容器 8000
```

此配置下 AstrBot 会连接失败，原因：

1. `localhost` 指向 AstrBot 容器自身，而非其他容器
2. 即使使用宿主机 IP，容器内也无法访问宿主机的端口映射

正确写法应为：

```yaml
  astrbot:
    environment:
      MODEL_API_URL: "http://qwen-model:8000"  # ✅ 使用服务名和容器端口
```
