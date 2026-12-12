# Embedding、检索与记忆基础（第 2 部分，共 3 部分）

[English](04-retrieval-part-2.md)

第 2 部分，共 3 部分。[← 第 1 部分](04-retrieval.zh-CN.md) · [基础导航](README.zh-CN.md)

## 关键词、向量与重排

BM25 使用词频饱和、逆文档频率、长度归一化；精确 ID 检索通常比语义更重要。Dense retrieval 捕捉语义但可能遗漏罕见名称。RRF 按排名融合；cross encoder 对候选做更昂贵的细粒度相关性评分。ANN 以部分召回换查询效率；基准应包含索引更新与资源开销。

![RAG 流程。过滤发生在排序结果进入模型之前；过了过滤器的内容才被允许展示。](../diagrams/mermaid/foundations-04-retrieval-part-2.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart LR
    A["Documents"] --> B["Chunk + embed + index"]
    C["User query"] --> D["Retrieve candidates: BM25 + dense"]
    D --> E["Filter by tenant / ACL"]
    E --> F["Rerank top candidates"]
    F --> G["Pack evidence into prompt"]
    G --> H["Model answers with citations"]
```
</details>

*图 1：RAG 流程。过滤发生在排序结果进入模型之前；过了过滤器的内容才被允许展示。*

每个阶段职责不同，故障也能定位到阶段：答案引用了错误的文档，问题通常在检索或重排，不在生成。查询改写（把“它”展开成“退款政策”、加同义词）属于检索之前；引用核查属于生成之后。绝不能让生成步骤悄悄“修复”检索失败、编造引用——没有证据支持答案时，正确输出是拒答（“根据这些文档，我不知道”），拒答率本身就是一个要衡量的指标。

### 算例：BM25 逐步计算

BM25 对查询词 q、文档 d 的打分公式为：

`score = IDF(q) × f×(k1+1) / (f + k1×(1 − b + b×|d|/avgdl))`

其中 IDF(q) = ln(1 + (N − n + 0.5)/(n + 0.5))，N 是文档总数，n 是包含 q 的文档数，f 是 q 在 d 中的词频，|d| 是文档长度，avgdl 是平均长度，常用常数 k1 = 1.2、b = 0.75。

设定：N = 1,000 篇文档，词 "refund" 出现在 n = 50 篇中，avgdl = 250 token。IDF = ln(1 + (1000 − 50 + 0.5)/(50 + 0.5)) = ln(1 + 950.5/50.5) = ln(19.822) = **2.987**。词越罕见分数越高：如果 "refund" 只出现在 5 篇文档中，IDF 将是 ln(1 + 995.5/5.5) = ln(181.9) = 5.204。

| 文档 | f（"refund"） | 长度 | TF 部分 | BM25 分数 |
|---|---|---|---|---|
| d1 | 3 | 200 token | 1.642 | 2.987 × 1.642 = **4.904** |
| d2 | 1 | 400 token | 0.803 | 2.987 × 0.803 = **2.398** |
| d3 | 3 | 100 token | 1.803 | 2.987 × 1.803 = **5.386** |

验算 d1 的 TF 部分：3×2.2 / (3 + 1.2×(0.25 + 0.75×200/250)) = 6.6 / (3 + 1.2×0.85) = 6.6/4.02 = 1.642。两个教训：词频会*饱和*——f 从 1 涨到 3，分数只翻约一倍而不是三倍，所以关键词堆砌收益递减；长度归一化很重要——d3 与 d1 词频相同，只因更短就胜出。这就是精确 ID 与罕见词主导 BM25 的原因，也是 BM25 看不到的改述需要 dense 检索的原因。深入讨论见第 [22-bm25](../../lessons/22-bm25/README.md) 课和第 [23-hybrid](../../lessons/23-hybrid/README.md) 课。

![BM25 逐步计算：IDF 2.987，d1 得 4.904，d2 得 2.398，d3 得 5.386；词频会饱和，长度会被归一化。](../diagrams/mermaid/foundations-04-retrieval-part-2-2.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["N = 1,000 docs, refund in n = 50<br/>avgdl = 250 tokens, k1 = 1.2, b = 0.75"] --> B["IDF = ln(1 + 950.5/50.5)<br/>= ln(19.822) = 2.987"]
    B --> C["d1: f = 3, length 200<br/>TF 1.642, score 4.904"]
    B --> D["d2: f = 1, length 400<br/>TF 0.803, score 2.398"]
    B --> E["d3: f = 3, length 100<br/>TF 1.803, score 5.386"]
    C --> F["Term frequency saturates:<br/>tripling f doubles the score"]
    E --> G["Length normalization: d3 beats d1<br/>same term count, shorter doc"]
    F --> H["Exact IDs and rare terms dominate BM25<br/>dense retrieval is needed for paraphrases"]
    G --> H
```
</details>

*图 2：BM25 逐步计算：IDF 2.987，d1 得 4.904，d2 得 2.398，d3 得 5.386；词频会饱和，长度会被归一化。*

### 算例：倒数排名融合（RRF），k = 60

RRF 不需要可比的分数，只按排名融合：`RRF(d) = Σ 1/(k + rank(d))`。同一批四个文档的两种排名：

| 文档 | BM25 排名 | Dense 排名 | RRF（k = 60） |
|---|---|---|---|
| A | 1 | 5 | 1/61 + 1/65 = 0.01639 + 0.01538 = **0.03178** |
| B | 2 | 3 | 1/62 + 1/63 = 0.01613 + 0.01587 = **0.03200** |
| C | 4 | 1 | 1/64 + 1/61 = 0.01563 + 0.01639 = **0.03202** |
| D | 3 | 2 | 1/63 + 1/62 = 0.01587 + 0.01613 = **0.03200** |

融合后顺序：C（0.03202）> B = D（0.03200）> A（0.03178）。注意分数非常接近——RRF 刻意压缩了排名差异，常数 k 控制单个好排名的权重：k 越小（如 10），头部排名奖励越激进；k = 60 是常用默认值，因为它在两个排序器意见不一致时更宽容。B 和 D 打平怎么办？按 dense 排名、按时间、或按文档 ID 确定性地打破平局都可以——但要提前定好规则并写下来，因为未言明的平局处理是评估结果抖动的来源。

```python
def rrf_score(ranks, k=60):
    return sum(1 / (k + r) for r in ranks)

print(round(rrf_score([4, 1]), 5))  # 0.03202 -- doc C wins
print(round(rrf_score([2, 3]), 5))  # 0.032
```

![RAG 流水线](../diagrams/rag-pipeline.svg)
*图：RAG 流水线——离线索引一次，每次查询都检索；过滤在模型看到内容之前生效。*

---

← [上一部分：第 1 部分](04-retrieval.zh-CN.md) · [基础导航](README.zh-CN.md) · [下一部分：第 3 部分](04-retrieval-part-3.zh-CN.md) →
