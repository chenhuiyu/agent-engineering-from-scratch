# BM25 关键词检索

[English](README.md) · [课程主页](../../README.zh-CN.md)

**L3 · 60–120 min**

## 1. 原理、数学与取舍

BM25 使用逆文档频率 IDF=log(1+(N-df+0.5)/(df+0.5)) 与词频饱和 tf*(k1+1)/(tf+k1*(1-b+b*dl/avgdl))。相比 dense embedding，精确 ID 和罕见词是强信号。生产倒排索引避免扫描全部文档，本实验全扫描。

图：BM25 按词项匹配给每篇文档打分——稀有词权重更高，长文档做归一化，然后排序。

![BM25 关键词检索 — 图表](../../docs/diagrams/mermaid/22-bm25.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Query terms"] --> B["Term frequency"]
    A --> C["Document frequency"]
    B --> D["BM25 score"]
    C --> D
    D --> E["Length normalization"]
    E --> F["Rank documents"]
```
</details>

## 2. 工程案例

SKU123 查询优先短的精确匹配文档，重复出现的词频收益逐渐饱和。

图：含精确稀有词 SKU123 的短文档胜过长通用描述：IDF 高，加上长度归一化偏向短文档；重复匹配会饱和而非线性增长。

![BM25 示例：SKU123 — 图表](../../docs/diagrams/mermaid/22-bm25-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Query: SKU123"] --> B["Doc 1: short, exact SKU123"]
    A --> C["Doc 2: long generic description"]
    B --> D["High IDF: rare term"]
    C --> E["Low IDF: common terms"]
    D --> F["Length norm favors short doc"]
    E --> G["Long doc penalized"]
    F --> H["Doc 1 ranks first"]
    I["Repeated matches"] --> J["Saturate, not linear growth"]
```
</details>

## 3. 动手实验与契约

实现 rank(query,docs,k)，docs 为 ID 到文本，转小写后按空白分词，k1=1.2,b=.75，同分按 ID。

先写正常、边界、失败测试，再实现练习；通过后比较参考答案。 [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 22-bm25 --exercise
```

## 4. 进阶研究作业

实现倒排索引，比较错误码查询与同义改写的 lexical/dense 召回。

图：BM25 赢在精确 ID 和稀有词，但匹配不了同义改写；稠密向量赢在语义，但可能错过精确编码；生产用倒排索引而非全量扫描。

![BM25 vs 稠密检索 — 图表](../../docs/diagrams/mermaid/22-bm25-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["BM25 lexical"] --> B["Exact IDs and rare terms win"]
    A --> C["No paraphrase matching"]
    D["Dense embeddings"] --> E["Paraphrase and meaning win"]
    D --> F["Exact codes can be missed"]
    G["Lab"] --> H["Scan all documents"]
    I["Production"] --> J["Inverted index avoids full scan"]
```
</details>

## 5. 验收与阅读

交付：测试通过、一个新增反例、一份设计决策记录（假设、复杂度、失败模式、生产缺口及验证指标）。阅读一手资料并记录版本。

- https://nlp.stanford.edu/IR-book/
