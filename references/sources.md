# 选题源、抓取方式与版权边界

## 可直接抓全文的源（优先用）

| 代号 | 覆盖 | 说明 |
| --- | --- | --- |
| `guard:*` | The Guardian 国际/科学/生活/评论/文化 | 无付费墙，RSS 有全量链接，正文 `web_fetch` 可取 |
| `bbc:*` | BBC News 首页/世界/科学环境/商业 | 无付费墙，正文短于 Guardian，适合新闻类精读 |
| `conversation` | The Conversation | CC 授权，学者撰稿，**可合法整篇转载（需署名）** |

## 抓不全或不能用的源

- NYT、The Economist、FT、Bloomberg、WSJ：付费墙，`web_fetch` 通常只给开头段落，**不要**据此拼稿。
- Reuters / AP：正文常被协议页挡住，需 `browser_use` 打开真实页面再取可见文本。
- 聚合站（Yahoo、MSN 转载页）：文本常被裁剪，溯源链接不指向原刊，避免使用。

## 抓取流程

1. 列表：`python3 scripts/fetch_feeds.py guard:science bbc:science conversation --n 8 --json candidates.json`
2. 正文：对选定链接用 `web_fetch`（`pagination.offset=0`，必要时按 `end_offset` 续读），正文过长只取需要的段落。
3. 失败兜底：`web_fetch` 返回骨架/付费墙时，改用浏览器打开同一 URL，读取可见正文；仍取不到就换稿。

## 版权边界（硬约束）

- **不整篇转载**：每篇只节选 6–8 段（约占原文 1/4–1/3），并配讲解与译文，属教学引用。
- 必须保留来源、作者、日期、原文链接；The Conversation 的稿子加一句“CC 授权，原文见链接”。
- 不搬运图片；需要配图时用自制示意图或明确标注来源的链接，不嵌入原刊图片。
- 用户要求“整本合集/几十篇”时，单册控制在 10–15 篇以内，超出拆分成多辑，避免形成整刊复制。
