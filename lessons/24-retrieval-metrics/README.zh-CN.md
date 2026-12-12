# 召回、MRR 与 nDCG

[English](README.md) · [课程主页](../../README.zh-CN.md)

**L3 · 60–120 min**

## 1. 原理、数学与取舍

Recall@k=|检索∩相关|/|相关|；倒数排名为首次相关结果名次的倒数；nDCG 使用 log2(rank+1) 折扣分级相关性，再除理想排序 DCG。无相关标注需明确策略，本实验拒绝。按 query 宏平均及切片报告。

图：带标注的数据集把检索变成数字——召回率、MRR 与 nDCG 各自捕捉一种失败。

![召回、MRR 与 nDCG — 图表](../../docs/diagrams/mermaid/24-retrieval-metrics.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Labeled queries"] --> B["Run retrieval"]
    B --> C["Compare to labels"]
    C --> D["Recall at k"]
    C --> E["MRR"]
    C --> F["nDCG"]
    D --> G["Report per query"]
    E --> G
    F --> G
```
</details>

## 2. 工程案例

相关 {b,c}，结果 [a,b]，recall=.5、RR=.5；b 排第一会提高 RR，但未必提高召回。

图：把相关文档移到第 1 位可提升倒数排名，召回率不变。

![工程案例：召回率与倒数排名](../../docs/diagrams/mermaid/24-retrieval-metrics-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Relevant: {b, c}"] --> B["Retrieved: [a, b]"]
    B --> C["Recall = 1/2 = 0.5"]
    B --> D["RR = 1/2 = 0.5"]
    E["Retrieved: [b, a]"] --> F["Recall still 0.5"]
    E --> G["RR = 1/1 = 1.0"]
    C --> H["Rank matters: RR improves"]
    D --> H
    F --> H
    G --> H
```
</details>

## 3. 动手实验与契约

实现 metrics(ids,relevant,k)，relevant 为 ID 到非负整数相关性，返回 recall、rr、ndcg；去重。

先写正常、边界、失败测试，再实现练习；通过后比较参考答案。 [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 24-retrieval-metrics --exercise
```

## 4. 进阶研究作业

构建带 hard negatives 的标注集，按 query 类型分析并计算配对 bootstrap。

图：召回率、MRR 与 nDCG 各自捕捉一种失败——三个都要报告，空标注也要有明确策略。

![每个指标捕捉的失败](../../docs/diagrams/mermaid/24-retrieval-metrics-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Retrieval failure"] --> B["Misses relevant docs"]
    A --> C["Relevant doc ranked low"]
    A --> D["Top doc only partly relevant"]
    B --> E["Recall@k drops"]
    C --> F["MRR drops"]
    D --> G["nDCG drops"]
    E --> H["Report all three, per query, by slice"]
    F --> H
    G --> H
    I["Empty ground truth"] --> J["Declared policy: lab rejects it"]
    H --> J
```
</details>

## 5. 验收与阅读

交付：测试通过、一个新增反例、一份设计决策记录（假设、复杂度、失败模式、生产缺口及验证指标）。阅读一手资料并记录版本。

- https://nlp.stanford.edu/IR-book/

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

检索指标各目标不同。Recall@k 数找回相关量，Precision 数返回相关比例，RR 重首相关，nDCG 按排名加权分级相关。缺标注按 Benchmark 契约区分未知和不相关。

### 先预测，再看答案

**问题：** 相关 {A,C}，返回 [X,A,B]，k3。算 Recall、Precision、RR。

<details><summary>完整参考解析</summary>

一命中 Recall=1/2、Precision=1/3、RR=1/2。二元 nDCG=0.6309/1.6309≈.3869。首命中高不能证明多跳全证据。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
import math
def metrics(ids,relevant,k):
    if k<=0 or any(type(v) is not int or v<0 for v in relevant.values()): raise ValueError('labels')
    positives={i for i,v in relevant.items() if v>0}
    if not positives: raise ValueError('empty ground truth')
    ids=list(dict.fromkeys(ids))[:k]; gains=[relevant.get(i,0) for i in ids]
    dcg=lambda g:sum((2**v-1)/math.log2(j+2) for j,v in enumerate(g))
    return {'recall':len(set(ids)&positives)/len(positives),'rr':next((1/(j+1) for j,v in enumerate(gains) if v),0),'ndcg':dcg(gains)/dcg(sorted(relevant.values(),reverse=True)[:k])}
```

</details>

```bash
python scripts/check.py 24-retrieval-metrics
python scripts/check.py 24-retrieval-metrics --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

逐查询算再 Macro；定义空 qrels 并排名前去重。测分级相关、k0、平局无相关及重复 ID。回答准确独立，同查询配对不确定。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
