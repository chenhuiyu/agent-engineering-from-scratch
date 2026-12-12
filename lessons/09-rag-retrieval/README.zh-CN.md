# Embedding、向量检索与 RAG

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/09-rag-retrieval/notebook.ipynb)

[English](README.md) · [课程主页](../../README.zh-CN.md)

![RAG 流水线](../../docs/diagrams/rag-pipeline.svg)
*图：RAG 流水线——离线索引一次，每次查询都检索；过滤在模型看到内容之前生效。*

## 1. 原理与基础知识

Embedding 将对象映射到向量空间。余弦相似度是点积除以两个向量的 L2 范数；零向量没有定义。RAG 将检索证据供给生成模型，检索正确与答案正确需要分别衡量。

图：检索服务于生成——查询先向量化，候选经重排后，只有打包好的证据才交给模型。

![Embedding、向量检索与 RAG — 图表](../../docs/diagrams/mermaid/09-rag-retrieval.svg)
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

## 2. 工程案例与运行机制

查询向量 (1,0) 与同方向文档相似度为 1，与正交向量为 0。平分按文档 ID 排序。

图：先嵌入查询，再对每篇文档算余弦相似度，零向量和维度不匹配直接拒绝，按分数降序排列（并列按 id），文档 id 保留下来供引用。

![search：余弦排序的每一步 — 图表](../../docs/diagrams/mermaid/09-rag-retrieval-2.svg)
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

## 3. 动手实验

实现 search(query,documents,k)，documents 是 ID 到向量的映射；返回 top-k ID，拒绝维度不一致、零向量、负 k。

先阅读 [exercise.py](exercise.py) 与 [test_lab.py](test_lab.py)，写下输入、输出、不变量和错误路径，再实现练习。不要先复制答案。

```bash
python scripts/check.py 09-rag-retrieval --exercise
```

完成后对照 [solution.py](solution.py)，解释每个分支存在的原因。

## 4. 进阶作业

比较精确搜索与 ANN；加入 BM25、RRF、reranker 和 Recall@k；用独立标注集评估。

## 5. 验收与面试

- 给出正常、边界、失败各一个例子并新增测试。
- 解释这个实现的时间与空间复杂度、适用范围与生产缺口。
- 写一份简短设计决策记录：方案、替代方案、代价、监控指标。

## 6. 延伸学习


- [RAG paper](https://arxiv.org/abs/2005.11401)
- [Sentence Transformers semantic search](https://www.sbert.net/examples/sentence_transformer/applications/semantic-search/README.html)
- [Faiss](https://github.com/facebookresearch/faiss)

## 运行

两种运行方式：在仓库根目录用 `python scripts/check.py 09-rag-retrieval` 本地运行，或点击顶部的 **Open in Colab** 徽章直接在浏览器里运行交互式笔记本，无需配置。笔记本并排对比 BM25、稠密检索与 RRF 融合在前 5 篇文档上的检索分数。
