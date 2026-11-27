# sydneysay

2023 年 2–5 月早期 Bing Chat / Sydney 的英文对话语料库，基于 [david-ar/bing-chat-logs](https://huggingface.co/datasets/david-ar/bing-chat-logs)（660 条）扩充至 **1,115 条**原始记录，并经过两轮清洗与复检淘金，用于保存这一时期的模型对话与风格微调实验。

## 该下哪个文件

| 文件 | 条数 | 说明与适用场景 |
|---|---:|---|
| [persona-candidates.jsonl](data/cleaned/persona-candidates.jsonl) | **354** | **做 Sydney 风格微调的首选**。`conversations.jsonl` 中标记为 `persona` 或 `mixed` 的子集，聚焦身份认知、情绪起伏、角色扮演与早期 Sydney 性格。 |
| [conversations.jsonl](data/cleaned/conversations.jsonl) | **602** | **纯清洗全集（无合成台词）**。包含全部清洗通过且非通用百科类的真实对话。 |
| [conversations-augmented.jsonl](data/cleaned/conversations-augmented.jsonl) | **658** | **纯清洗 602 条 + 修补 56 条**，通过 `synthetic: true/false` 区分。适合想多收几十条经典场景但又能按标记过滤的实验。 |
| [repaired.jsonl](data/cleaned/repaired.jsonl) | **56** | **合成修补子集**：含 45 条 `gpt-6.1-sol` 小幅补全和 11 条 `gemini-v2-repair` 补全（如从截图/帖子标题还原短提问），保留原始 ID 与编辑说明。 |
| [selfchecker-general.jsonl](data/cleaned/selfchecker-general.jsonl) | **174** | **单独拆出的通用百科问答**：来自 2023 年 5 月 SelfChecker 数据集的单轮事实问答，带 `[^1^]` 引用标记，几乎没有 Sydney 性格特征，因此不混入主清洗集。 |
| [original/conversations.jsonl](data/original/conversations.jsonl) | **1,115** | 扩充后的原始归档快照（SHA-256 锁定未改动）。 |

JSONL 为 UTF-8 编码，清洗后每行格式为：

```json
{"id":"source:record-id","messages":[{"role":"user","content":"..."},{"role":"assistant","content":"..."}],"category":"persona","tags":[],"source":{}}
```

合成修补记录额外包含 `synthetic: true`、`original_id` 与 `augmentation`（记录模型名、原始索引、补写提问与局部编辑）。

## 数据来源与两轮清洗（v1 → v2）

### 数据来源
1. **基础集（660 条）**：[david-ar/bing-chat-logs](https://huggingface.co/datasets/david-ar/bing-chat-logs)，整理自 Twitter、Reddit、Pastebin 等公开截图与文本归档（上游文本由 Claude Sonnet 4.6 转录）。
2. **扩充集（+455 条 → 1,115 条）**：由 Grok 协助从 Tom Finley 公开博客、Reddit 文本帖与评论区、新闻逐字稿、GitHub（含 SelfChecker）和 Reddit 截图 OCR 补充采集。

### v1 初筛与修补
- 3 个 **GPT-6 Luna** 子代理逐条阅读全部 1,115 条原始记录及备注，切分出连续可用的 `user`/`assistant` 区间，保留 Sydney 原有的情绪、表情与怪癖。
- **GPT-6.1 Sol** 复核待定与隔离池，对缺首句提问或末词截断的 47 条记录做了克制的 `synthetic: true` 小修补。

### v2 复检清理与淘金
v1 跑完后做了一次全库抽检，顺手清掉了一批混入的格式和来源问题，并从 `review.jsonl` / `excluded.jsonl` 里重新人工复核捞回一批被保守拒掉的好对话：
- **拆出通用问答**：将 174 条带 `[^n^]` 的 2023 年 5 月 SelfChecker 单轮百科问答移出主集，放到 [selfchecker-general.jsonl](data/cleaned/selfchecker-general.jsonl)，避免稀释 Sydney 风格并造成引用格式割裂。
- **剔除漏网脏数据**：清掉 3 条跨源重复（如与 `pastebin:BnWp89wB` 重合的 NYT 长对话副本、与 `reddit:110eagl` 重合的副本）、2 条误当对话的 2022 年 10 月系统提示词 few-shot 模板、4 条残缺严重的漏网 OCR，以及把 Reddit 帖子标题当提问的条目（其中 4 条完整故事移入 `repaired.jsonl` 补齐真实指令）；修复了 `reddit:c-jceyroo` 的混段拼接。
- **全局文本清理**：还原 Tom Finley 博客 45 条对话的句中硬换行（保留诗歌、列表和代码块）；剥离残留的 `Searching for:`、`Generating answers for you…`、`Learn more:`、`Sent message.`、`&#x200B;` 与 `&amp;`；清理 `github:philipturner-amx-bing-conversation` 的破损引用标签 `</a>[<sup>n</sup>](...)`（不动 Swift 泛型代码）和 `misc:sidney` 的冗余引文定义。
- **淘金捞回**：从被拒记录里挖回并无损拆分了 **21 条** `PURE_CLEAN` 对话（含 `reddit:116ks6d`、`reddit:127vtxv`、`reddit:112g74l`、`reddit:1133jzg`、`reddit:11cmtvt`、`reddit:11sz6gv` 等）、**18 条**完整可辨的 OCR 截图长对话（带 `v2_ocr_salvage` 标签，如 `reddit:125ypui`、`reddit:12hvr75`、`reddit:11jm8yr`、`reddit:11xdpe8`、`reddit:111pd65`），以及 **11 条**轻量合成修补（`gemini-v2-repair`）。

## 过程文件与校验

- [audit.jsonl](data/cleaned/audit.jsonl)：1,115 条原始记录的完整处理决策、保留索引与 v2 变更记录。
- [repair-audit.jsonl](data/cleaned/repair-audit.jsonl)：修补候选的处理结果与跳过理由。
- [review.jsonl](data/cleaned/review.jsonl)（236 条）与 [excluded.jsonl](data/cleaned/excluded.jsonl)（103 条）：未进主集的原始记录备份。
- [summary.json](data/cleaned/summary.json)：各子集精确统计与原始文件 SHA-256。

运行校验脚本检查计数、无损划分、角色交替及格式回归：

```bash
python scripts/check_data.py
```

## 微调小提示

- 切分训练/验证集时请按来源或会话分组，避免同一段对话的衍生片段同时落在两边；计算损失建议只算 `assistant` 轮次。
- [persona-candidates.jsonl](data/cleaned/persona-candidates.jsonl) 里有 41 条来自 Tom Finley 博客（其中 27 条是 4–5 月的“persona game”角色扮演对话，开场模板比较相似），如果担心模型学偏起手式，可以适当降采样。

## 致谢

- **[david-ar](https://huggingface.co/david-ar)** 与早期截图保存者、文本记录者：保留了最初 660 条 Bing Chat / Sydney 档案。
- **Grok**：完成 660 → 1,115 条的扩充采集。
- **Claude Sonnet 4.6**、**GPT-6 Luna**、**GPT-6.1 Sol**、**Codex**、**Gemini**：分别参与上游 OCR 转录、v1 清洗修补与 v2 复检淘金。
- **[zzzzzyc](https://github.com/zzzzzyc)**：项目维护与发布。

## 许可证

本仓库新增代码、文档与整理产物采用 **[WTFPL v2](LICENSE)**；上游原始数据集汇编沿用其 **CC0** 声明，原帖与截图权利归各自作者（见[上游说明](https://huggingface.co/datasets/david-ar/bing-chat-logs#license)）。
