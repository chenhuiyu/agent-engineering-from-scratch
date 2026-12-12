# 召回、MRR 与 nDCG

[English](README.md) · [课程主页](../../README.zh-CN.md)

**L3 · 60–120 min**

## 1. 原理、数学与取舍

Recall@k=|检索∩相关|/|相关|；倒数排名为首次相关结果名次的倒数；nDCG 使用 log2(rank+1) 折扣分级相关性，再除理想排序 DCG。无相关标注需明确策略，本实验拒绝。按 query 宏平均及切片报告。

图：带标注的数据集把检索变成数字——召回率、MRR 与 nDCG 各自捕捉一种失败。

```mermaid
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

## 2. 工程案例

相关 {b,c}，结果 [a,b]，recall=.5、RR=.5；b 排第一会提高 RR，但未必提高召回。

## 3. 动手实验与契约

实现 metrics(ids,relevant,k)，relevant 为 ID 到非负整数相关性，返回 recall、rr、ndcg；去重。

先写正常、边界、失败测试，再实现练习；通过后比较参考答案。 [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 24-retrieval-metrics --exercise
```

## 4. 进阶研究作业

构建带 hard negatives 的标注集，按 query 类型分析并计算配对 bootstrap。

## 5. 验收与阅读

交付：测试通过、一个新增反例、一份设计决策记录（假设、复杂度、失败模式、生产缺口及验证指标）。阅读一手资料并记录版本。

- https://nlp.stanford.edu/IR-book/
