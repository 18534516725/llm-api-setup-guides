---
title: Ollama 调整上下文长度后如何核对生效
description: 修改 Modelfile 的 num_ctx 后重建模型，并用 ollama show --modelfile 核对参数；只读检查为主，不删改文件
last_verified: 2026-12-24
---

# Ollama 调整上下文长度后如何核对生效

Ollama 的 Modelfile 里 `PARAMETER num_ctx` 控制上下文窗口大小，官方默认值是 2048。改文件本身不会让已有模型生效，必须用 `ollama create` 生成一个新模型再核对。整个过程只需要读取和新建，下面这组手工检验约两分钟完成。

## 第一步：确认原模型的当前值

```bash
ollama show --modelfile llama3.2
```

输出末尾应包含形如 `PARAMETER num_ctx 2048` 的一行。记下这个数值作为对照基准，它就是原模型的实际设置，不需要运行模型就能拿到。

## 第二步：新建一个只含两行指令的 Modelfile

```bash
cat > ./Modelfile-ctx << 'EOF'
FROM llama3.2
PARAMETER num_ctx 8192
EOF
```

只保留 `FROM` 和一行 `PARAMETER`，避开 TEMPLATE、SYSTEM 等其他指令，排除它们带来的干扰。文件可以放在当前目录，记下路径。

## 第三步：建模并查看生成的 Modelfile

```bash
ollama create ctx-check -f ./Modelfile-ctx
ollama show --modelfile ctx-check
```

预期成功输出包含 `PARAMETER num_ctx 8192`，同时保留了原模型自带的 stop 等参数行。若输出仍是 2048，说明建模没生效，检查 `-f` 指向的路径是否正确、`FROM` 的模型名是否已在本机拉取过。

## 常见干扰与排除

- **名为同一模型**：`ollama create` 会创建新模型名，直接 `ollama run llama3.2` 看不到新值，要 `ollama show --modelfile ctx-check` 查新模型。
- **值未变化**：确认 `ollama create` 没有报错，且 Modelfile 里是 `PARAMETER num_ctx 8192` 而非 `PARAMETER num_ctx=8192`；官方语法为参数名和值之间空格分隔。
- **想确认运行时是否覆盖**：`ollama show --modelfile` 显示的是建模时固化的参数，与运行期临时设置是两回事，核对目的只看前者。

## 下一步

核对通过后保留 `ctx-check` 供日常使用；若日后改参数，重复同一流程换新模型名即可，不必改动已有模型。如果希望完全回到默认，可直接使用原模型 `llama3.2`，无需删除任何东西。

核验日期为 2026-12-24。依据公开资料编写，示例为预期结果，未做线上实测。

[官方参考](https://docs.ollama.com/modelfile)

[相关教程](ollama.md) · [教程总目录](../教程总目录.md)
