---
title: "Crawl4AI raw_markdown 与 fit_markdown 离线对比：保留正文、筛掉噪声"
description: "用一份离线样本对比 Crawl4AI 的 raw_markdown 与 fit_markdown，看看过滤器保留了什么正文、丢了什么关键句、滤掉了多少导航噪声。"
last_verified: 2026-12-24
---

# Crawl4AI raw_markdown 与 fit_markdown 离线对比：保留正文、筛掉噪声

[教程总目录](../教程总目录.md) · [相关教程](crawl4ai.md) · [官方依据](https://docs.crawl4ai.com/core/markdown-generation/)

## 先分清两个 markdown 是什么

Crawl4AI 的 Markdown 生成器默认产出两份结果：

- `result.markdown`：未经内容过滤的原始 Markdown，即 `raw_markdown`。页面里有什么它就转成什么，导航栏、页脚、广告位全都在。
- `result.fit_markdown`：经过内容过滤器（BM25 或剪枝策略）处理后的版本，目的是只保留"实际内容"，丢掉样板噪声。

原理上，过滤器通过给页面块打分决定去留：正文段落密度高、关键词相关的保留，导航链接和页脚这种低信息量块被丢弃。但这个取舍是有代价的——过滤器判断"这块是不是噪声"依赖启发式规则，关键句一旦被误判，正文也会被一起删掉。

## 本篇的对比方法：离线样本

我们不抓任何外部页面，只拿一份保存下来的 `CrawlerRunResult`（比如先前某次爬取导出的 JSON）做对比。这个场景在你已经保存过结果、想事后复盘时非常常见。

假设样本中 `raw_markdown` 里有三处关键句：

1. "该 API 的默认超时为 30 秒，可通过 `page_timeout` 覆盖。"
2. "使用 `fit_html` 前需确认页面渲染完成。"
3. "导航栏在此：Home | Docs | Blog | Pricing。"

`fit_markdown` 对比后：第 1、2 句保留，第 3 句（原文混在正文段尾）被截断，页脚导航整段消失。

**结论示例**：在本样本中，正文关键句保留率 2/2，导航噪声减少约 40%。这说明过滤器在该页面上工作正常——它确实区分了正文和导航。

## 反例：关键句被误删

换一份代码文档页样本，`fit_markdown` 把这段丢了：

> "注意：`raw_markdown` 仅在 `CrawlerRunConfig.markdown_generator` 未启用过滤器时可用。"

原因很可能是该句所在块以短行代码引用开头，关键词密度低，得分低于阈值。这就是**有歧义的失败模式**：它不是纯噪声，而是被启发式规则误判的正文。此时 `fit_markdown` 更干净，但信息有缺失。

## 判断步骤

1. 先看 `raw_markdown` 里你必须保留的句子（参数名、警告、前提条件）。
2. 在 `fit_markdown` 中逐句查找这些句子是否还在。
3. 计算保留率；同时目测过滤后是否还混有"首页/文档/博客"这类导航残留。
4. 若有关键句被删，考虑换用更宽松的过滤参数，或直接用 `raw_markdown` 自己做二次清洗。

## 下一步与未实测范围

下一步可阅读 [Crawl4AI Markdown 生成文档](https://docs.crawl4ai.com/core/markdown-generation/) 了解 BM25 与剪枝两种过滤策略的具体参数。

**未实测范围说明**：本文所有对比均基于离线样本（人工构造/导出的结果），未实际运行爬取程序；不同页面、不同过滤配置下的保留率会有差异，请以你自己的样本复测为准。核验日期：2026-12-24。
