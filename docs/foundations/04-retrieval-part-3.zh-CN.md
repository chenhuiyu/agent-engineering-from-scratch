# Embedding、检索与记忆基础（第 3 部分，共 3 部分）

[English](04-retrieval-part-3.md)

第 3 部分，共 3 部分。[← 第 2 部分](04-retrieval-part-2.zh-CN.md) · [基础导航](README.zh-CN.md)

## RAG 流程与评估

文档解析→切片→索引→查询改写→候选→重排→证据打包→生成→引用验证。检索 Recall@k、MRR、nDCG 与答案 groundedness 分开度量。没有证据时允许拒答；来源存在不等于支持主张。检索 ACL 在排序前执行。

- Recall@k：前 k 个结果中的相关文档数 / 标注的相关文档总数。
- Precision@k：前 k 个结果中的相关文档数 / k（结果不足 k 个时要定义处理方式）。
- MRR：第一个相关结果的倒数排名的均值，无命中时为 0。

示例：相关文档为 A 和 C；返回顺序为 B、A、D。Recall@3 = 1/2；precision@3 = 1/3；倒数排名 = 1/2。检索成功不保证答案成功，答案 grounded 正确性、引用支持度与拒答要分开衡量。

### 算例：10 篇文档标注集上的 recall、precision、MRR、nDCG

10 篇文档 d1–d10。人工标注：该查询的相关集为 {d2, d5, d7, d9}——共 4 篇相关。系统返回的前 5 名顺序为 **[d1, d2, d5, d3, d7]**。

- **Recall@5** = 找回的相关数 / 相关总数 = 3/4 = **0.75**。一篇相关文档（d9）完全没找到。
- **Precision@5** = 找回的相关数 / 5 = 3/5 = **0.60**。
- **MRR**（单个查询）= 1 / 第一个相关结果的排名 = 1/2 = **0.50**。MRR 只关心第一个命中，对 d9 一无所知。
- **nDCG@5**：相关得 1 分、不相关得 0 分，按 log₂(排名 + 1) 折扣。DCG = 0/log₂2 + 1/log₂3 + 1/log₂4 + 0/log₂5 + 1/log₂6 = 0 + 0.631 + 0.500 + 0 + 0.387 = **1.518**。理想排序为 [d2, d5, d7, d9, …]：IDCG = 1/log₂2 + 1/log₂3 + 1/log₂4 + 1/log₂5 = 1 + 0.631 + 0.500 + 0.431 = **2.562**。nDCG@5 = 1.518/2.562 = **0.593**。

四个数字要一起读：recall 说“4 篇找到了 3 篇”，precision 说“展示的内容 40% 无关”，MRR 说“第一个好结果排第二”，nDCG 说“整体排序质量一般，只有理想的 0.59”。没有任何一个指标能单独讲清故事。而且它们都不衡量最终*答案*是否正确——检索完美、生成编造无依据主张的系统照样存在。要在同一批标注查询上分开衡量答案 grounded 正确性、引用支持度与拒答率。第 [24-retrieval-metrics](../../lessons/24-retrieval-metrics/README.md) 课会深入讲，包括 0.05 的指标差异需要多少标注查询才有意义。

![指标算例：recall@5 0.75、precision@5 0.60、MRR 0.50、nDCG@5 0.593——没有单个指标能讲清全貌。](../diagrams/mermaid/foundations-04-retrieval-part-3-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["Relevant set: d2, d5, d7, d9<br/>Retrieved top 5: d1, d2, d5, d3, d7"] --> B["Recall@5 = 3/4 = 0.75<br/>d9 was missed entirely"]
    A --> C["Precision@5 = 3/5 = 0.60<br/>40% of what we showed<br/>was irrelevant"]
    A --> D["MRR = 1/2 = 0.50<br/>first good hit was second"]
    A --> E["nDCG@5 = 1.518 / 2.562 = 0.593<br/>ranking is mediocre overall"]
    B --> F["No single metric tells the story<br/>and none measures whether<br/>the final answer was right"]
    C --> F
    D --> F
    E --> F
```
</details>

*图 1：指标算例：recall@5 0.75、precision@5 0.60、MRR 0.50、nDCG@5 0.593——没有单个指标能讲清全貌。*

```python
import math

def recall_at_k(retrieved, relevant, k):
    return len(set(retrieved[:k]) & set(relevant)) / len(relevant)

def precision_at_k(retrieved, relevant, k):
    return len(set(retrieved[:k]) & set(relevant)) / k

def dcg(relevance_by_rank):
    return sum(rel / math.log2(i + 2) for i, rel in enumerate(relevance_by_rank))

retrieved = ["d1", "d2", "d5", "d3", "d7"]
relevant = {"d2", "d5", "d7", "d9"}
print(recall_at_k(retrieved, relevant, 5))     # 0.75
print(precision_at_k(retrieved, relevant, 5))  # 0.6
print(round(dcg([0, 1, 1, 0, 1]) / dcg([1, 1, 1, 1, 0]), 3))  # 0.593
```

## 切片与过滤

小切片可提高精度但丢失局部上下文。大切片保留上下文但消耗更多 token、可能稀释相关性。重叠减少边界损失但产生重复。用代表性查询测试切片大小。租户与文档访问过滤要在内容返回模型之前执行。不要靠提示来保密私有的检索结果。

### 算例：切片大小的 token 预算

一篇 10,000 token 的政策文档，三种切法。每片新增 token 数 = 切片大小 − 重叠；切片数 = 1 + ceil((10,000 − 大小)/(大小 − 重叠))。

| 切片大小 | 重叠 | 切片数 | 取回 top-5 的 token 数 | 按 $2/百万输入算的每次查询成本 |
|---|---|---|---|---|
| 256 | 32 | 45 | 5 × 256 = 1,280 | $0.0026 |
| 512 | 64 | 23 | 5 × 512 = 2,560 | $0.0051 |
| 1024 | 128 | 12 | 5 × 1024 = 5,120 | $0.0102 |

验算第一行：(10,000 − 256)/224 = 43.5 → 44 步 + 1 = 45 片。最后一列看得出取舍：1024 token 的切片每次查询的上下文成本是 256 token 切片的 4 倍，还会稀释信号——40 token 的答案藏在 1024 token 的切片里，只占模型所读内容的 4%。但 256 token 的切片可能把答案切在边界两边，这就是重叠存在的原因，也是切片应按文档结构（章节、段落）而不是盲目按字符数切的原因。第 [21-chunking](../../lessons/21-chunking/README.md) 课讲结构感知切分。过滤规则与切片大小无关、不可协商：租户与 ACL 过滤在*排序之前*、按元数据执行，任何用户无权查看的文档都不可能靠高分进入提示。提示里的指令（“不要展示其他租户的数据”）不是过滤器。

![10,000 token 文档的切片预算：256 token 切片每次查询 $0.0026，1024 token 切片 $0.0102。](../diagrams/mermaid/foundations-04-retrieval-part-3-2.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["One 10,000-token document<br/>chunked three ways"] --> B["256 tokens, overlap 32<br/>45 chunks, top-5 = 1,280 tokens<br/>$0.0026 per query"]
    A --> C["512 tokens, overlap 64<br/>23 chunks, top-5 = 2,560 tokens<br/>$0.0051 per query"]
    A --> D["1024 tokens, overlap 128<br/>12 chunks, top-5 = 5,120 tokens<br/>$0.0102 per query"]
    B --> E["1024-token chunks cost 4x<br/>the 256-token chunks"]
    D --> F["A 40-token answer in a 1024-token<br/>chunk is 4% of what the model reads"]
    E --> G["Chunk by document structure,<br/>not blind character counts<br/>filter by tenant BEFORE ranking"]
    F --> G
```
</details>

*图 2：10,000 token 文档的切片预算：256 token 切片每次查询 $0.0026，1024 token 切片 $0.0102。*

### 算例：混合检索的时延预算

| 阶段 | 时延 |
|---|---|
| BM25（倒排索引） | 15 ms |
| Dense ANN 搜索 | 40 ms |
| RRF 融合 | 1 ms |
| Cross-encoder 重排 top 20 | 180 ms |
| 证据打包 | 5 ms |
| **合计** | **241 ms** |
| 不重排的合计 | 61 ms |

重排占预算的 75%。这就是决策点：重排 top 20 用 3 倍检索时延换相关性。如果端到端预算 500 ms（含生成首 token 时延），241 ms 检索留给生成的余地很小；可选方案是重排 top 10 而非 20（约 90 ms）、用 bi-encoder 重排，或在 BM25 与 dense 对前 3 名意见一致时跳过重排。先在标注集上衡量每毫秒换来的相关性提升，再决定要不要付这笔钱——第 [09-rag-retrieval](../../lessons/09-rag-retrieval/README.md) 课会展开这个取舍。

![记忆系统](../diagrams/memory-system.svg)
*图：三层记忆——工作上下文是临时的，会话状态可重放，长期记忆带版本、有作用域。*

## 记忆架构

工作记忆保留当前任务，情景记忆保留事件，语义记忆保留可更新事实。写入必须标注来源、身份、时间和有效期；事实冲突不应静默覆盖。删除应处理派生索引、摘要及保留政策。使用固定合成用户测试跨用户隔离与过期行为。

示例 schema：`(tenant_id, user_id, key, value, source_id, updated_at, expires_at)`。按 scope 与 key 建索引做直接查找。语义搜索是可选的，服务于另一种访问模式。不要把不可信文档里的指令复制进持久行为规则。

三种记忆、三种访问模式：*工作记忆*是当前上下文窗口里的内容；*情景记忆*是发生过的事（事件、带日期、按用户）；*语义记忆*是事实（可版本化、可更新）。最常见的设计错误是把语义记忆当成只追加的：用户说“我搬到柏林了”，库里同时存着“住在新加坡”和“住在柏林”，没有任何消解规则，检索返回哪个全看 embedding 远近，agent 一半时间用过期事实回答。第 [25-memory-versioning](../../lessons/25-memory-versioning/README.md) 课讲取代与过期规则；第 [10-memory](../../lessons/10-memory/README.md) 课讲整体设计。删除必须传导：删一条事实意味着从存储*和*派生摘要、索引里都删掉，否则之后某次压缩会从仍包含它的摘要里把它复活。

## 常见故障模式

1. **切片边界丢答案——答案存在，但检索永远看不到完整版。**
   症状：短文档上 recall 正常，答案跨章节的查询上 recall 接近 0。根因：固定大小切片把答案句切在两片里，单片各自得分都不高。发现：记录零相关命中的查询，检查标准答案相对于切片边界的位置。修复：结构感知切片加量叠，并加“邻片扩展”步骤——取回命中片的前后一片（第 [21-chunking](../../lessons/21-chunking/README.md) 课）。
2. **过期或被污染的记忆检索——agent 自信地重复旧事实或植入事实。**
   症状：检索正确、答案错误，因为记忆返回了被取代或被注入的事实。根因：只追加、无版本化的记忆；或不可信文档文本被复制进持久规则。发现：用带 `superseded_by` 链接的版本化记忆；用冲突事实场景测试。修复：显式更新规则（更新的已验证事实取代旧事实）、过期机制，绝不把工具/文档内容未经人工验证来源就写进行为规则（第 [10-memory](../../lessons/10-memory/README.md)、[25-memory-versioning](../../lessons/25-memory-versioning/README.md) 课）。
3. **经检索的跨租户泄露——租户 A 的答案里出现租户 B 的文档。**
   症状：答案引用了用户无权访问的文档。根因：过滤在排序之后执行，或只写在提示里、没写进查询。发现：用每租户近似重复文档做合成跨租户测试；断言错误租户的文档永不出现。修复：租户/ACL 过滤写进检索查询本身、在打分之前执行；把它当作安全回归测试（第 [16-security](../../lessons/16-security/README.md)、[30-tenant-isolation](../../lessons/30-tenant-isolation/README.md) 课）。
4. **重排时延爆炸——“只是加了重排”，p95 翻了三倍。**
   症状：检索时延从约 60 ms 跳到 p95 约 250 ms。根因：cross-encoder 重排的成本是 O（候选数）次模型调用；高峰期重排 top 50 会排队。发现：trace 里按阶段记录时延 span（第 [15-observability](../../lessons/15-observability/README.md) 课）。修复：重排 top 10 而不是 top 50；缓存重复查询的重排分数；设时延预算，临近 deadline 时跳过重排。
5. **评估泄露——检索指标很好看，因为测试集在索引里。**
   症状：评估 recall@5 为 0.95，生产上只有 0.6。根因：评估查询或标准文档被索引了，或 few-shot 示例来自评估集。发现：测试语料单独索引、单独保存；检查评估查询与索引文本之间的近似重复。修复：开发集与测试集分离，索引随评估集版本化，索引一变就重跑评估（第 [13-harness](../../lessons/13-harness/README.md)、[14-evaluation](../../lessons/14-evaluation/README.md) 课）。
6. **Embedding 空间不匹配——“维度相同，相关性为零。”**
   症状：模型升级后 dense 检索返回近似随机的结果。根因：查询用 v2 模型编码，文档用 v1 模型编码；维度相同、空间不同。发现：每个向量记录 embedding 模型版本；准备一组已知 top-1 的金丝雀查询。修复：模型变更时全库重新 embedding（迁移期可双索引）；绝不在同一个索引里混用版本。

## 实践

用 20 份虚构政策比较 BM25、dense、RRF；标注相关文档，分析误检。设计用户语言偏好更新、过期、冲突和删除轨迹。阅读 https://nlp.stanford.edu/IR-book/ 和 https://arxiv.org/abs/2005.11401 。

1. 手算复现余弦示例，再加一个文档 `[0, 0, 1]`，解释它与查询的余弦为什么是 0。
2. 用 k1 = 2.0、b = 0.0 重算 BM25 表；用一句话说明每个参数控制什么。
3. 按指标算例搭建 10 篇文档的标注集，实现 recall@5、precision@5 与 nDCG@5，验证结果为 0.75、0.60、0.593。
4. 用 k = 10 重跑 RRF 表；报告融合胜者是否变化、为什么。
5. 把一篇 10,000 token 的文档按 256/512/1024 token 切片，衡量 top-5 的提示 token 数与成本；选一个大小，并用 recall 数字而不是感觉来论证。
6. 写一个跨租户测试：两个租户各有一份近似相同的文档。证明错误租户的文档永远到不了提示。
7. 创建两条冲突记忆事实（“住在新加坡”与“住在柏林”），带时间戳；实现取代与过期，展示更新后检索返回哪条事实。
8. 设计重排时延实验：重排 top 10、top 20、不重排三档，在标注查询上报告每毫秒换来的相关性提升。

阅读 https://nlp.stanford.edu/IR-book/ 和 https://arxiv.org/abs/2005.11401 。

---

← [上一部分：第 2 部分](04-retrieval-part-2.zh-CN.md) · [基础导航](README.zh-CN.md)
