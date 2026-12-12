# 混合检索与 RRF

[English](README.md) · [课程主页](../../README.zh-CN.md)

**L3 · 60–120 min**

## 1. 原理、数学与取舍

Lexical 与 dense 分数不能直接比较。RRF 用 score(d)=sum_i 1/(c+rank_i(d)) 融合排序，rank 从 1 开始。不依赖分数量纲，但忽略分数差距，重复结果需去重。Reranker 可提升精度，但增加计算成本。

图：稀疏检索与稠密检索并行运行，RRF 融合结果，重排器排出最终顺序。

![混合检索与 RRF — 图表](../../docs/diagrams/mermaid/23-hybrid.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Query"] --> B["BM25 search"]
    A --> C["Dense search"]
    B --> D["RRF fusion"]
    C --> D
    D --> E["Rerank top k"]
    E --> F["Final ranked list"]
```
</details>

## 2. 工程案例

两路检索都排第二的文档，可能超过只在一路排第一的文档。

图：文档 X 在两个检索器都排第 2，得分 1/(60+2) + 1/(60+2) = 0.0323，胜过只排一次第 1 的文档 Y（1/(60+1) = 0.0164）；排名从 1 开始，c = 60。

![RRF 示例：两次第二胜过一次第一 — 图表](../../docs/diagrams/mermaid/23-hybrid-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Doc X: rank 2 by BM25, rank 2 by dense"] --> B["1/(60+2) + 1/(60+2) = 0.0323"]
    C["Doc Y: rank 1 by BM25 only"] --> D["1/(60+1) = 0.0164"]
    B --> E["X beats Y"]
    D --> E
    F["Rule"] --> G["Ranks start at 1, c = 60"]
    G --> H["Deduplicate each list first"]
    H --> I["Deterministic tie-break"]
```
</details>

## 3. 动手实验与契约

实现 fuse(rankings,k,c=60)，每个列表去重保留首次位置，输出前 k 个 ID，平分按 ID。

先写正常、边界、失败测试，再实现练习；通过后比较参考答案。 [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 23-hybrid --exercise
```

## 4. 进阶研究作业

比较 RRF 与学习型重排的 recall@20、nDCG@10、延迟，只在开发集调参。

图：RRF 对分数尺度鲁棒但忽略幅度；分数融合要先归一化；重排用额外延迟和成本换精度。

![RRF vs 分数融合 vs 重排 — 图表](../../docs/diagrams/mermaid/23-hybrid-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["RRF"] --> B["Robust to score scaling"]
    A --> C["Ignores score magnitude"]
    D["Score fusion"] --> E["Needs normalization first"]
    F["Reranker"] --> G["Better precision"]
    F --> H["Extra latency and cost"]
    I["Rule"] --> J["Lexical and dense scores are not comparable"]
```
</details>

## 5. 验收与阅读

交付：测试通过、一个新增反例、一份设计决策记录（假设、复杂度、失败模式、生产缺口及验证指标）。阅读一手资料并记录版本。

- https://plg.uwaterloo.ca/~gvcormac/cormacksigir09-rrf.pdf
