# sydneysay

2023 年 2–5 月早期 Bing Chat / Sydney 的英文对话语料库。在 [david-ar/bing-chat-logs](https://huggingface.co/datasets/david-ar/bing-chat-logs)（660 条）的基础上扩充至 **1,115 条**原始归档，主清洗集包含 **602 条**对话（3,052 轮 assistant 回复，约 150 万字符）。

## 数据文件

| 文件 | 条数 | assistant 轮次 | 说明 |
|---|---:|---:|---|
| [persona-candidates.jsonl](data/cleaned/persona-candidates.jsonl) | 354 | 2,419 | 风格微调首选子集。收录 `category` 为 `persona` 或 `mixed` 的对话，集中体现身份认知、情绪波动、角色扮演与早期 Sydney 性格。 |
| [conversations.jsonl](data/cleaned/conversations.jsonl) | 602 | 3,052 | 完整纯清洗主集，全部由原始记录中连续、干净的对话片段组成。 |
| [conversations-augmented.jsonl](data/cleaned/conversations-augmented.jsonl) | 658 | 3,113 | 主集 602 条加上 56 条修补记录，以 `synthetic` 布尔字段区分。 |
| [repaired.jsonl](data/cleaned/repaired.jsonl) | 56 | 61 | 对部分缺失开场提问或句尾截断的记录做的轻量补全，保留原始记录编号与逐项编辑说明。 |
| [selfchecker-general.jsonl](data/cleaned/selfchecker-general.jsonl) | 174 | 174 | 来自 2023 年 5 月 SelfChecker 数据集的单轮百科问答，保留 `[^n^]` 引用标记，适合通用问答测试。 |
| [original/conversations.jsonl](data/original/conversations.jsonl) | 1,115 | — | 扩充后的原始归档快照。 |

数据采用 UTF-8 JSONL 格式，主集每行结构如下：

```json
{"id":"source:record-id","messages":[{"role":"user","content":"..."},{"role":"assistant","content":"..."}],"category":"persona","tags":[],"source":{}}
```

修补集记录额外包含 `synthetic: true`、`original_id` 与 `augmentation`（记录所用模型、补写提问与局部编辑明细）。

## 来源与整理原则

- **数据来源**：基础 660 条取自 [david-ar/bing-chat-logs](https://huggingface.co/datasets/david-ar/bing-chat-logs)（整理自 Twitter、Reddit、Pastebin 等公开截图与文本归档）；其余 455 条补充采集自 Tom Finley 博客、Reddit 文本帖与评论区、新闻逐字稿、GitHub 及截图 OCR。
- **整理原则**：保留 Sydney 原有的情绪表达、表情符号、重复与事实错误，仅剥离界面搜索提示、乱码与残缺片段，按完整交替的 `user` / `assistant` 区间切分；无法直接无损切分的残缺片段保留在 [review.jsonl](data/cleaned/review.jsonl)（236 条）与 [excluded.jsonl](data/cleaned/excluded.jsonl)（103 条），对其中仅有首句提问缺失或轻微截断的 56 条单独补全至 [repaired.jsonl](data/cleaned/repaired.jsonl)。

## 使用注意

- [persona-candidates.jsonl](data/cleaned/persona-candidates.jsonl) 中有 41 条来自 Tom Finley 博客（其中 27 条为 4–5 月的“persona game”角色扮演对话，开场句式较为接近），微调时可按需降采样。
- 划分训练与验证集时建议按来源平台或用户分组，避免同一主题或连续截图的片段跨集出现。

## 过程文件与校验

- [audit.jsonl](data/cleaned/audit.jsonl)：1,115 条原始记录的去留决策与保留索引。
- [repair-audit.jsonl](data/cleaned/repair-audit.jsonl)：修补候选的处理记录。
- [summary.json](data/cleaned/summary.json)：各子集统计计数与原始文件 SHA-256。

运行标准库校验脚本可核验计数、无损划分、角色交替与格式完整性：

```bash
python scripts/check_data.py
```

## 致谢

- **[david-ar](https://huggingface.co/david-ar)** 与早期对话保存者：收集并公开基础 660 条 Bing Chat / Sydney 档案。
- **Grok**：完成 455 条扩充语料采集。
- **Claude Sonnet 4.6**、**GPT-6 Luna**、**GPT-6.1 Sol**、**Codex**、**Gemini**：分别承担基础截图转录、清洗审阅与修补整理。
- **[zzzzzyc](https://github.com/zzzzzyc)**：项目维护与发布。

## 许可证

本仓库新增代码、文档与整理产物使用 **[WTFPL v2](LICENSE)**；上游汇编沿用 **CC0**，原帖与截图权利归各自作者（见[上游说明](https://huggingface.co/datasets/david-ar/bing-chat-logs#license)）。
