---
title: "Horizon 2.0 的 RSS 分错栏目，怎样设置 profile 和回退顺序？"
description: "用三个离线样例核对 Horizon v2.0.0 的固定栏目、自动匹配和候选列表，解释 default_profile 何时生效以及为什么修改评分阈值无效。"
last_verified: 2026-12-27
---

# Horizon 2.0 的 RSS 分错栏目，怎样设置 profile 和回退顺序？

同一个 RSS 源既发版本公告，也发故障复盘。你在 Horizon 里把它交给两个栏目，结果复盘偶尔出现在快讯里。先查这条来源的 `profile`，再查匹配失败时的默认值。**候选数组只会选出一个处理配置，不会给两个栏目各发一份。**

## 先用单个源排除分类干扰

Horizon v2.0.0 把来源设置和栏目处理规则分开。默认运行配置位于 `data/config.json`，处理规则位于 `profiles/`。如果一个源只刊登工程长文，可以在对应的 RSS 条目上直接指定 `tech-blog`。下面用保留域名演示结构，不能当成可订阅的地址。

```json
{
  "sources": {
    "rss": [
      {
        "name": "工程复盘",
        "url": "https://example.com/feed.xml",
        "profile": "tech-blog"
      }
    ]
  }
}
```

在自己的配置副本里找到已有条目，只改那一条的 `profile`。不要用这段示例覆盖整份配置。固定 ID 会跳过 AI 选栏，但后续的分析和评分仍可能调用模型。

## 混合源怎么选

| 条目中的写法 | 匹配范围 | 匹配失败时 |
|---|---|---|
| `"tech-blog"` | 固定为工程长文 | 不经过自动选栏 |
| 省略字段或写 `"auto"` | 所有已加载配置的 `match.md` | 使用 `processing.default_profile` |
| `["tech-blog", "tech-news"]` | 只在这两个候选中选一个 | 默认项在列表里就用默认项，否则选第一项 |

例如默认项是 `tech-news`，即使把 `tech-blog` 排到第一，自动匹配失败时仍会进入快讯。只有默认项不在候选中，第一项的位置才决定回退结果。匹配成功时不要拿这个顺序解释模型的选择。

## 在本地复算回退结果

下面的 Python 3 示例只模拟**匹配已失败**且配置合法的情况。复制到 `fallback.py`，执行 `python3 fallback.py`。三个样例依次改变默认项和候选顺序，无需抓取文章。

```python
def fallback(default, candidates):
    return default if default in candidates else candidates[0]

choices = ["tech-blog", "tech-news"]
assert fallback("tech-news", choices) == "tech-news"
assert fallback("finance-news", choices) == "tech-blog"
assert fallback("finance-news", choices[::-1]) == "tech-news"
print("3 checks passed")
```

如果启动就报错，先检查已加载的栏目 ID。候选中不能混入未知 ID、重复项、空白字符串或 `"auto"`。全局默认项也必须存在。配置校验失败时，上面的回退推算不适用。

## 分对了栏目，为什么日报里还是没有

再查 `processing.profile_settings` 下对应栏目的 `threshold` 和 `topic_dedup`。阈值范围是 0 到 10，`null` 取消分数过滤，主题去重默认开启。取消分数过滤仍可能遇到重复主题合并。对照时一次只改变一个设置，并记录文章链接、选中的栏目和过滤结果。对外分享配置片段前，删掉私有订阅地址和访问凭证。

## 核对来源与延伸阅读

- [Horizon v2.0.0 发布记录](https://github.com/Thysrael/Horizon/releases/tag/v2.0.0)
- [处理配置与路由规则](https://github.com/Thysrael/Horizon/blob/v2.0.0/docs/profiles.md)
- [运行配置说明](https://github.com/Thysrael/Horizon/blob/v2.0.0/docs/configuration.md)
- [n8n 自动化工作流](n8n.md) · [教程总目录](../教程总目录.md)
