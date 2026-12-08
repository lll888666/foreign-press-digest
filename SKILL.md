---
name: foreign-press-digest
description: 把公开外刊（The Guardian / BBC / The Conversation 等）改造成“外刊精读册”：抓取全文、节选段落、加粗重点表达并附中文释义、写参考译文与高分表达清单，最终生成排版统一的 .docx。用于用户提出“外刊精读”“外刊表达积累”“模仿博主做外刊笔记”“从 BBC/NYT/杂志抓文章做成文档”“英文精读册 / 短语与表达合集”“把外刊文章整理成 docx”等需求；也用于批量产出一辑或多辑精读材料。
---

# 外刊精读册

把一个（批）外刊文章变成可直接打印学习的 docx：原文（重点表达加粗＋括号释义）＋参考译文＋高分表达积累。

## 准备

- 依赖：`python-docx`（脚本只依赖它）。
- 选源、版权边界先读 `references/sources.md`；JSON 结构、版式与质量线读 `references/output-spec.md`。

## 流程

### 1. 选题

```bash
python3 scripts/fetch_feeds.py guard:science bbc:science conversation --n 8 --json candidates.json
```

按主题挑 6–8 篇：优先评论、特写、科普长文（段落完整、有可迁移表达），避开纯快讯和数据公报。用户点名刊物就只取其 feed，点名主题（科技/环境/文化）优先对应 section feed。

### 2. 抓正文

对每篇用 `web_fetch`（`pagination.offset=0`）。`end_offset < total_length` 且需要更多段落时续读；返回骨架、付费墙或明显截断时换浏览器取可见正文，仍取不到就换稿。付费墙源（NYT / Economist / FT / Bloomberg）不要硬凑。

### 3. 写稿（核心步骤，不要交给“自动摘要”）

每篇产出：

1. **paras**：6–8 段原文，逐字照抄，不改写不删词；用 `**短语**（中文释义）` 标 8–10 处重点表达。
2. **trans**：与 paras 一一对应的中文译文，按中文评论文章的口吻写，不逐词硬译。
3. **phrases**：8–10 条，每条 `短语 + 释义 + 2 个自写例句 + 例句译文`。

质量阈值见 `references/output-spec.md`「质量线」：要选“认识但自己写不出”的搭配（`be high on sth`、`rest on one's laurels`、`bode well for`），不要专有名词、数字、直译即得的组合。加粗必须落在完整词组上，不能切词。

### 4. 生成 docx

把稿件写成 JSON（结构见 `references/output-spec.md`）：

```bash
python3 scripts/build_digest.py digest.json "外刊精读_精选合集_第1辑.docx"
```

脚本负责全部版式（标题层级、深蓝加粗 #1F2AD8、棕色小标 #8A6D3B、行距、缩进）。不要手改 docx 样式；要调版式改脚本。

### 5. 交付前自检

- 每篇 `paras` 与 `trans` 数量一致，条目无缺。
- 每篇都有 url、作者、日期；节选不超过原文 1/3。
- 抽查 2 篇：加粗区间没有切词、括号紧跟短语、译文中无英文残留。
- 命名：`外刊精读_精选合集_第N辑.docx`，同批次沿用同名前缀。

## 输出约定

- 默认交付 docx；用户要纯文本时，用同一份 JSON 拼 `原文 / 译文 / 短语` 三段写入 `.txt`。
- 单册 10–15 篇，超出拆辑。用户要“越多越好”时先给拆辑方案，不要一次塞成整刊复制。
