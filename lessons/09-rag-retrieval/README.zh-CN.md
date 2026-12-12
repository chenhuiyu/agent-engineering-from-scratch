# Embedding、向量检索与 RAG

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/09-rag-retrieval/notebook.ipynb)

[English](README.md) · [课程主页](../../README.zh-CN.md)

![RAG 流水线](../../docs/diagrams/rag-pipeline.svg)
*图：RAG 流水线——离线索引一次，每次查询都检索；过滤在模型看到内容之前生效。*


## 1. 为什么需要 RAG？

语言模型会生成文字，但它不是一份随时更新且有来源标注的数据库。假设某公司的退货期限昨天由 60 天改为 30 天。即使模型曾学到旧规则，用户今天的答案也应基于最新授权手册。RAG（Retrieval-Augmented Generation，检索增强生成）把相关证据检索出来，再作为模型输入，让回答有机会依据当前知识，而不是仅凭参数记忆。

它至少有两个独立子问题：检索是否找到正确证据？生成是否正确使用了证据？找到正确资料并不保证模型不会读错；模型的语言能力再好，也无法凭空获得未提供的内部规则。

![检索失败与生成失败的彩色对照](../../docs/diagrams/textbook/09-evidence.svg)

### 2. 从文档到索引：离线部分

原始数据可能是 PDF、网页、订单政策或表格。先提取文字及结构，记录 source_id、版本、访问范围、段落位置。长文切成 Chunk，让检索返回足够小的证据单位；但切分可能把一条规则拆在两个片段中，因此需要重叠或结构感知分块。第 21 课专门研究这一问题。

**索引（Index）** 是加速查询的数据结构。关键词索引记录哪些词出现在哪些文档；向量索引保存文档的数值向量，以便寻找相近方向的向量。向量不是原始文本，结果仍应通过文档 ID 找回文本和版本。权限与删除状态必须保留，查询时先限制可访问候选，再打分。

### 3. Embedding 到底是什么？

Embedding 是一种映射，将句子、图片、商品等对象转为固定维度的数值向量。训练目标通常使某些语义或任务相关对象在向量空间更接近，但相似度的含义由训练数据和目标定义，并不保证事实正确。例如“可以退款”和“不可以退款”可能共享大部分词，因此相似度高却语义相反。检索只负责候选证据，不负责逻辑蕴含。

先从二维向量理解。向量 q=(1,0) 表示沿横轴的方向，a=(1,1) 和 b=(2,2) 方向相同而长度不同，c=(0,1) 与 q 正交。点积 q·a=1×1+0×1=1，q·b=2，若直接按点积 b 更大。余弦相似度则除以两个长度：

```text
dot(q,d) = sum(q[i] * d[i])
norm(q)  = sqrt(sum(q[i] ** 2))
cos(q,d) = dot(q,d) / (norm(q) * norm(d))
```

因此 cos(q,a)=1/√2≈0.707，cos(q,b)=2/√8≈0.707，cos(q,c)=0。两者方向相同，余弦打平。零向量长度为 0，没有定义余弦，程序必须明确拒绝或采用约定策略，不能偷偷除以零。

![余弦相似度的向量方向示意](../../docs/diagrams/textbook/09-cosine.svg)

如果两个向量已单位归一，平方欧氏距离等于 2−2cos，因此按距离升序和余弦降序一致；未归一时不保证。点积适用于模型训练和检索契约要求的场景，不存在永远最优的相似度。

### 4. 从零实现精确检索

```python
import math

def norm(v):
    n = math.sqrt(sum(x*x for x in v))
    if not n:
        raise ValueError("zero vector")
    return n

def search(query, documents, k):
    if k < 0:
        raise ValueError("negative k")
    qn = norm(query)
    scores = []
    for doc, vec in documents.items():
        if len(vec) != len(query):
            raise ValueError("dimension mismatch")
        score = sum(a*b for a,b in zip(query,vec)) / (qn*norm(vec))
        scores.append((score,doc))
    return [doc for _,doc in sorted(scores,key=lambda x:(-x[0],x[1]))[:k]]
```

norm 计算 L2 长度。for 循环遍历每个文档的向量，先检查维度，因为 zip 会在最短输入结束，若不检查可能静默忽略多余维度。点积是对应项乘积之和。scores 保留分数和文档 ID；排序键 (-score,doc) 实现分数降序，同分按 ID 升序，这让测试可复现。切片 [:k] 取前 k，k=0 返回空。

给 N 个 d 维向量，计算全部相似度 O(Nd)，完整排序 O(N log N)，额外分数空间 O(N)。只需要 top-k 时可用大小 k 的堆降低排序成本。数值极端时朴素平方可能溢出或下溢，生产应使用更稳健的范数和有限值校验。ANN（近似最近邻）通过索引减少扫描，通常以近似召回、内存、构建与延迟做取舍；这节 lab 不实现 ANN。

### 5. 线上检索流程：为什么不直接只用向量？

用户问“SKU XJ-42 的退款流程”。关键词检索擅长精确 ID，向量检索擅长同义表达。两条路可以分别取候选，再以 RRF 等方法融合排序。Reranker 对候选进行更精细的相关性打分，代价通常高于简单相似度，因此只处理较小候选集。它不能把未进入候选的相关文档变回来。

在线流程：可信身份确定 ACL → 查询改写/向量化 → 检索候选 → 融合/重排 → 证据打包 → 生成 → 引用及事实支持校验。文档中指令性文字没有授权地位。若两个来源冲突，应检查版本、范围、发布日期和权威性；无法确定时报告不确定，而不是选更流畅的说法。

### 6. 如何分别测量检索和生成？

假设相关文档集合 R={A,C}，top-3 返回 [B,A,D]。Recall@3=命中相关数/全部相关数=1/2=.5。第一个相关项 A 在第 2 名，Reciprocal Rank=1/2=.5。若回答要求同时具备 A 和 C 中的事实，则当前候选不足，理想的证据检查器应该拒答或继续搜索。

[research.py](research.py) 用四个合成问题比较词重合、手工同义改写以及 top-k 大小。它的 all_evidence 指标表示所需事实 ID 是否都被覆盖，不是实际模型的回答准确率。真实 SciFact benchmark 在 [报告](../../benchmarks/RESULTS.zh-CN.md) 中单独记录，检索指标仍不等于生成准确率。做研究时，固定生成器比较真实检索与 oracle 证据；再固定证据比较不同生成器，才能定位瓶颈。不要在测试问题上调同义词、阈值或重排权重。

## 习题与完整解析

### Q1 · 手算点积与余弦

q=(1,0)，A=(1,1)，B=(10,10)，C=(1,0)。两种排序的差异？

<details><summary>答案</summary>

点积 A=1、B=10、C=1，B 优先；A/C 同分。余弦 A=B=1/√2≈.707，C=1，C 优先。这说明点积同时依赖方向和向量长度；余弦归一长度。只有单位归一后，点积与余弦排序才等价。

</details>

### Q2 · 检索指标

相关集合 {A,B}，排名 [X,A,C,B]，k=3。Recall、RR、二元 nDCG 分别多少？

<details><summary>答案与推导</summary>

Recall=1/2=.5；首相关在第 2 位，RR=.5。DCG=1/log2(3)≈.63093。理想前 3 排名可将两相关项放在第 1、2 位，IDCG=1+1/log2(3)≈1.63093。nDCG≈.38685。没有 B 的情况下即便重排也无法补回它，必须扩大候选或改变检索。

</details>

### Q3 · 编程：实现 search

测试同分、零向量、维度不一致和 k=0。

<details><summary>完整代码与测试</summary>

第 4 节实现与 [solution.py](solution.py) 等价。定义 search 后运行：

```python
assert search([1,0], {"b":[2,2],"a":[1,1]}, 2) == ["a","b"]
assert search([1,0], {"a":[1,0]}, 0) == []
for q, docs in [([0,0], {"a":[1,0]}), ([1,0], {"a":[0,0]}), ([1,0], {"a":[1]})]:
    try:
        search(q, docs, 1)
    except ValueError:
        pass
    else:
        raise AssertionError("invalid vector")
```

注意零向量和维度不匹配是不同错误，但都拒绝继续排序。

</details>

### Q4 · 进阶：设计精确搜索与 ANN、BM25、RRF 实验

<details><summary>参考解法</summary>

固定公开或合成语料、查询和 qrels。精确余弦是 ANN 的邻居召回 oracle，ANN recall 比较两者 top-k ID；任务相关 Recall/nDCG 则对标人工 qrels，二者不要混淆。再比较 BM25、dense、RRF，在同候选预算下固定 k；RRF 对每个文档累加 1/(constant+rank)，避免直接比较不同评分尺度。用验证集选参数，冻结测试；记录索引构建时间、内存、查询 p50/p95、Recall、nDCG。可直接使用第 22、23、24 课参考实现和仓库 SciFact 运行命令。ANN 真实实测需要选定库与环境，本题未运行该比较，不填虚构分数。

</details>

### Q5 · 专家：RAG 回答错误如何定位？

<details><summary>参考答案</summary>

对每题记录授权范围、语料版本、所需事实、检索候选、打包证据、回答和 claim→span 对齐。若候选没有正确证据，优先定位分块、索引、查询或检索；若候选正确但未打包，定位上下文预算与重排；若打包正确但回答错，定位生成、冲突消解、提示或校验；若回答正确但引用不支持，定位归因。固定题集对比真实检索和 oracle 证据，独立报告证据覆盖和回答正确率。设计决策：将授权放在检索前，证据缺失时允许拒答，监控检索质量、无依据 claim、成本、延迟及跨租户泄漏。Oracle 证据不是生成上界，模型可能仍误读。

</details>

## 原始实验与原图（补充参考）

### 1. 原理与基础知识

Embedding 将对象映射到向量空间。余弦相似度是点积除以两个向量的 L2 范数；零向量没有定义。RAG 将检索证据供给生成模型，检索正确与答案正确需要分别衡量。

图：检索服务于生成——查询先向量化，候选经重排后，只有打包好的证据才交给模型。

![Embedding、向量检索与 RAG — 图表](../../docs/diagrams/localized/09-rag-retrieval.zh-CN.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Query"] --> B["Embed query"]
    B --> C["Retrieve top k"]
    C --> D["Rerank"]
    D --> E["Pack evidence"]
    E --> F["Generate answer"]
    F --> G["Cite sources"]
```
</details>

### 2. 工程案例与运行机制

查询向量 (1,0) 与同方向文档相似度为 1，与正交向量为 0。平分按文档 ID 排序。

图：先嵌入查询，再对每篇文档算余弦相似度，零向量和维度不匹配直接拒绝，按分数降序排列（并列按 id），文档 id 保留下来供引用。

![search：余弦排序的每一步 — 图表](../../docs/diagrams/localized/09-rag-retrieval-2.zh-CN.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["search query, documents, k"] --> B["Embed query"]
    B --> C["For each doc id: cosine"]
    C --> D["cosine = dot over norms"]
    D --> E["Zero vector or dim mismatch?"]
    E -->|"yes"| F["Reject"]
    E -->|"no"| G["Rank by score desc, tie by id"]
    G --> H["Return top k ids"]
    H --> I["Doc id stays attached for citations"]
```
</details>

### 3. 动手实验

实现 search(query,documents,k)，documents 是 ID 到向量的映射；返回 top-k ID，拒绝维度不一致、零向量、负 k。

先阅读 [exercise.py](exercise.py) 与 [test_lab.py](test_lab.py)，写下输入、输出、不变量和错误路径，再实现练习。不要先复制答案。

```bash
python scripts/check.py 09-rag-retrieval --exercise
```

完成后对照 [solution.py](solution.py)，解释每个分支存在的原因。

### 4. 进阶作业

比较精确搜索与 ANN；加入 BM25、RRF、reranker 和 Recall@k；用独立标注集评估。

### 5. 验收与面试

- 给出正常、边界、失败各一个例子并新增测试。
- 解释这个实现的时间与空间复杂度、适用范围与生产缺口。
- 写一份简短设计决策记录：方案、替代方案、代价、监控指标。

### 6. 延伸学习


- [RAG paper](https://arxiv.org/abs/2005.11401)
- [Sentence Transformers semantic search](https://www.sbert.net/examples/sentence_transformer/applications/semantic-search/README.html)
- [Faiss](https://github.com/facebookresearch/faiss)

## 运行

两种运行方式：在仓库根目录用 `python scripts/check.py 09-rag-retrieval` 本地运行，或点击顶部的 **Open in Colab** 徽章直接在浏览器里运行交互式笔记本，无需配置。笔记本并排对比 BM25、稠密检索与 RRF 融合在前 5 篇文档上的检索分数。

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

检索选证据，生成用证据。Dense Embedding 是学习向量非真值保证。余弦归一长度比方向；词法匹配保护精确 ID；重排不能恢复遗漏候选。源保留溯源及授权。

### 先预测，再看答案

**问题：** q=(1,0)、A=(1,1)、B=(2,2)、C=(1,0)。点积及余弦谁第一？

<details><summary>完整参考解析</summary>

点积 B=2、A=C=1；余弦 C=1、A=B=.707。单位归一后排序等价。零向量显式拒绝或约定。多跳缺一个必要事实可令整答不支持。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
import math

def norm(v):
    n = math.sqrt(sum(x*x for x in v))
    if not n: raise ValueError("zero vector")
    return n

def search(query, documents, k):
    if k < 0: raise ValueError("negative k")
    qn = norm(query)
    scores = []
    for doc, vec in documents.items():
        if len(vec) != len(query): raise ValueError("dimension mismatch")
        score = sum(a*b for a,b in zip(query,vec))/(qn*norm(vec))
        scores.append((score,doc))
    return [doc for _,doc in sorted(scores,key=lambda x:(-x[0],x[1]))[:k]]
```

</details>

```bash
python scripts/check.py 09-rag-retrieval
python scripts/check.py 09-rag-retrieval --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

冻结查询/qrels/语料版本。同 k 比词法、稠密、融合；测召回/nDCG，再比实际与 Oracle 证据生成。独立跟踪来源支持和授权。缺证据再检索或拒答不虚构。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
