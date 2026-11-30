---
title: WebMCP 中文教程：给网页注册 AI 工具与渐进增强
description: 用一个完整只读 HTML 示例理解 document.modelContext.registerTool，区分 WebMCP、后端 MCP、浏览器自动化与搜索收录，并提供安全检查。
---

# WebMCP 中文教程：给网页注册 AI 工具与渐进增强

> 最后核验：2026-11-30。WebMCP 仍是提议中的 Web 标准，浏览器支持、试验开关和 API 细节可能变化。
> 本文提供本地教学页面，未宣称已在所有浏览器或浏览器 Agent 中端到端实测。

[← 返回教程总目录](../教程总目录.md)

## 1. WebMCP 到底是什么

WebMCP 让网站用结构化名称、描述和输入 Schema，向支持它的 Agent 暴露网页功能。Agent 可以调用“搜索帮助文档”之类的工具，而不必每次猜按钮位置。

这是一种前端集成，不是把任何 MCP 服务器 URL 填进网页就能用。它也不是 GEO 排名开关：注册工具不等于搜索引擎收录，更不能保证 AI 回答引用你的网站。

| 方案 | 主要运行位置 | 常见用途 |
|---|---|---|
| WebMCP | 当前网页 | 与用户共享页面状态的交互 |
| 后端 MCP | 服务端或本地服务 | 向客户端提供工具和上下文 |
| 浏览器自动化 | 浏览器控制层 | 页面没有工具接口时操作 UI |

普通用户界面必须继续可用。WebMCP 应当是渐进增强，而不是访问网站的先决条件。

## 2. 支持状态先检测，不靠浏览器名字猜

官方实现状态文档列出了浏览器、试验和 Agent 支持情况。Chromium 的本地测试开关或 Origin Trial 与“所有稳定用户默认可用”不是同一回事。

当前官方示例使用 `document.modelContext`。如果旧文章使用其他对象名，应先对照最新 explainer 和你的实际实现，不混用两个版本的接口。

Polyfill 可以帮助注册和测试页面工具，但不能凭空让一个没有相关能力的 Agent 发现和调用它们。页面支持与 Agent 支持要分别验证。

## 3. 完整的只读教学页面

把下面内容保存为 `index.html`。它只查询写在页面里的演示数据，不登录账号、不联网查询业务数据，也不执行写操作。

```html
<!doctype html>
<html lang="zh-CN">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>WebMCP 帮助搜索演示</title>
<style>
  body { max-width: 48rem; margin: 3rem auto; padding: 1rem;
         font: 1rem/1.7 system-ui, sans-serif; }
  input, button { font: inherit; padding: .5rem; }
  pre { white-space: pre-wrap; background: #f2f4f7; padding: 1rem; }
</style>
<h1>搜索帮助文档</h1>
<p id="support">正在检测 WebMCP…</p>
<form id="search">
  <label>关键词 <input id="query" required maxlength="80"></label>
  <button>搜索</button>
</form>
<pre id="result" aria-live="polite">请输入“API”或“密码”。</pre>
<script type="module">
  const docs = [
    {title: "API 接入", text: "先确认协议，再填写地址和模型 ID。"},
    {title: "密码安全", text: "不要在工单或日志中粘贴密码。"}
  ];
  function searchHelp({query}) {
    if (typeof query !== "string" || !query.trim() || query.length > 80) {
      throw new Error("关键词必须是 1 到 80 个字符");
    }
    const keyword = query.trim().toLowerCase();
    const matches = docs.filter(d =>
      `${d.title} ${d.text}`.toLowerCase().includes(keyword));
    const answer = JSON.stringify({matches}, null, 2);
    document.querySelector("#result").textContent = answer;
    return {content: [{type: "text", text: answer}]};
  }
  document.querySelector("#search").addEventListener("submit", event => {
    event.preventDefault();
    searchHelp({query: document.querySelector("#query").value});
  });
  const context = document.modelContext;
  if (context && typeof context.registerTool === "function") {
    try {
      await context.registerTool({
        name: "search_help",
        description: "只读搜索本演示页面的帮助条目，不访问用户账号。",
        inputSchema: {
          type: "object",
          properties: {query: {type: "string", minLength: 1, maxLength: 80}},
          required: ["query"],
          additionalProperties: false
        },
        execute: searchHelp
      });
      document.querySelector("#support").textContent = "工具已注册，请在支持的 Agent 中测试。";
    } catch {
      document.querySelector("#support").textContent = "工具注册失败，仍可手动搜索。";
    }
  } else {
    document.querySelector("#support").textContent = "当前环境未提供 WebMCP，仍可手动搜索。";
  }
</script>
</html>
```

在该文件所在目录启动本地服务器：

```bash
python3 -m http.server 8000 --bind 127.0.0.1
```

打开 `http://127.0.0.1:8000`。先验证手动搜索，再根据官方当前支持说明，在支持 WebMCP 的测试环境中让 Agent 搜索帮助。本文不会要求你为了测试而更换日常浏览器。

## 4. 验收不要只看“注册成功”

分四层检查：页面 API 是否存在、工具注册是否成功、Agent 是否发现、调用结果是否正确。第一层成功不代表第四层成功。

测试输入包括：正常关键词、没有结果、空字符串、超过长度、含 HTML 的文字。结果要通过 `textContent` 等安全路径显示，不能为了好看直接拼接成 HTML。

同时检查无 WebMCP 的环境：表单仍应可提交，普通用户可以完成原有操作，没有整页脚本崩溃。

## 5. 从只读工具扩展到业务动作

建议按“搜索 → 预览 → 创建草稿 → 用户确认后提交”逐步开放，而不是一开始暴露 `execute_anything`。

- 名称和描述明确副作用、对象与权限，不写模糊的“全能工具”。
- Schema 用于约束输入，但函数和服务器仍需重新校验。
- 前端工具使用现有登录态时，后端依然要做鉴权、CSRF 防护和对象权限检查。
- 付款、删除、群发和发布必须保留人类确认与幂等保护。
- 不向工具结果返回 Cookie、Token、整份用户资料或内部调试字段。

隐藏按钮不是授权控制。Agent 能调用到的 JavaScript 入口，也必须遵守与普通 UI 相同或更严格的权限规则。

## 6. 常见误区

**装 Polyfill 就能接入任何 AI？** 不能。还要有能发现并调用该页面工具的 Agent。

**它会取代后端 MCP 吗？** 官方定位是互补。纯服务端流程没有必要为了使用 WebMCP 而新增网页。

**加上就有搜索流量吗？** 没有这类保证。可索引正文、合理标题、来源和稳定 URL 仍然重要，工具接口不是搜索排名承诺。

## 官方资料

- [Chrome 官方概览与试验说明](https://developer.chrome.com/docs/ai/webmcp)
- [WebMCP explainer 与当前示例](https://github.com/webmachinelearning/webmcp)
- [浏览器与 Agent 实现状态](https://github.com/webmachinelearning/webmcp/blob/main/implementation-status.md)
