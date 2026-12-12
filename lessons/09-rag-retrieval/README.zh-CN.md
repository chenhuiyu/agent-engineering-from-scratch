# Embedding、向量检索与 RAG

<!-- landing-page -->
[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/09-rag-retrieval/notebook.ipynb)

[English](README.md) · [课程主页](../../README.zh-CN.md)

**难度：** 核心课 · **建议时间：** 60–120 分钟 · **前置：** 前面的课，尤其是上一课的实验

**基础阅读：** [扩展笔记](../../docs/foundations/04-retrieval.md)

## 读完整教材

先读这里：**[完整教材（中文）](TEXTBOOK.zh-CN.md)**——书式长篇：从一个答案已经过期的提问讲起，把检索失败和生成失败分开，完整走一遍检索流程，讲清 Embedding 是什么，再从零搭一个精确余弦检索器。

然后用一个研究实验说明一个同义词如何改变一切，讲如何用召回、排名与折损增益度量检索、为什么词法检索与稠密检索要结合、所有可能出错的地方和五个常见误解，最后是带完整解答的习题。([English textbook](TEXTBOOK.md))

学完这一课，你能搭一个小型精确检索器、判断它的证据够不够好、并说清一个错误的 RAG 答案是在哪一步出问题的——标准见下面的“验收”。

![RAG 流水线](../../docs/diagrams/rag-pipeline.svg)
*图：RAG 流水线——离线索引一次，每次查询都检索；过滤在模型看到内容之前生效。*

## 动手实验

在 [exercise.py](exercise.py) 里实现 `search(query, documents, k)`。`documents` 是文档 ID 到 Embedding 向量的映射。

- 返回按余弦相似度降序排列的前 k 个文档 ID，同分按 ID 升序。
- 负 `k`、零查询向量或零文档向量、维度不一致都抛 `ValueError`。
- `k=0` 返回空列表。

先阅读 [exercise.py](exercise.py) 与 [test_lab.py](test_lab.py)，写下输入、输出、不变量和错误路径，再实现练习，不要先复制答案。

本实验只用合成向量来隔离算法本身，不依赖任何向量数据库；之后可以换成真实 Embedding 服务再对比 BM25。

```bash
# 在仓库根目录运行——先跑参考检查
python scripts/check.py 09-rag-retrieval
# 再用验收测试检查你自己的实现
python scripts/check.py 09-rag-retrieval --exercise
```

也可以点顶部的 **Open in Colab** 徽章，直接在浏览器里运行交互式笔记本，无需配置。笔记本并排对比 BM25、稠密检索与 RRF 融合在前 5 篇文档上的检索分数。

完成后对照 [solution.py](solution.py)，解释每个分支存在的原因。

再跑 [research.py](research.py) 里的研究实验：它在四个合成问题上比较词重合、手工同义改写与 top-k，报告所需事实是否都被覆盖。它的 all_evidence 指标衡量的是事实覆盖，不是回答准确率——教材里讲了如何分别固定生成器和证据来定位真正的瓶颈。

**进阶作业：** 给十个带标注的查询实现 recall@k；比较稀疏关键词排序、稠密向量与倒数排名融合（RRF）。再扩展到 BM25、reranker 与 ANN 索引的对比，用独立标注集评估。给测试加至少两个负向或边界用例。

## 验收

- 给出正常、边界、失败各一个例子并新增测试。
- 解释这个实现的时间与空间复杂度、适用范围与生产缺口。
- 写一份简短设计决策记录：方案、替代方案、代价、监控指标。

## 链接

- **教材：** [中文](TEXTBOOK.zh-CN.md) · [English](TEXTBOOK.md)
- **实验：** [练习](exercise.py) · [参考实现](solution.py) · [测试](test_lab.py) · [研究代码](research.py)
- **更多：** [进阶研读](DEEP_DIVE.zh-CN.md) · [核心笔记本](notebook.ipynb) · [研究笔记本](research.ipynb) · [基础阅读](../../docs/foundations/04-retrieval.md)
- **延伸学习：** [RAG paper](https://arxiv.org/abs/2005.11401) · [Sentence Transformers semantic search](https://www.sbert.net/examples/sentence_transformer/applications/semantic-search/README.html) · [Faiss](https://github.com/facebookresearch/faiss)
