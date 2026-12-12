# 余弦几何与向量归一化

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../09-rag-retrieval/README.zh-CN.md)

**L1 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学或工程契约

余弦相似度为 dot(u,v)/(||u||₂||v||₂)。非零单位向量的欧氏平方距离=2−2cos，排序一致；原始点积还依赖模长。零向量余弦未定义。稳健范数计算避免不必要的溢出与下溢。

![Cosine geometry and normalization](../../docs/diagrams/mermaid/68-cosine-geometry-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Vector pair"] -->
    B["Stable L2 norm"] -->
    C["Normalize"] -->
    D["Dot product"]
```
</details>

## 2. 手算或故障案例

[3,4] 与 [6,8] 余弦 1，[1,0] 与 [0,1] 为 0。

## 3. 动手实验

cosine(u,v) 返回归一化点积，拒绝不兼容、非有限、零向量。

阅读[测试](test_lab.py)，独立实现[练习](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 68-cosine-geometry --exercise
python scripts/check.py 68-cosine-geometry
```

## 4. 消融与研究作业

构造方向相同模长不同的文档，比较原始点积与余弦检索，并写明归一化策略。

比较前固定数据/负载、种子、版本、评价协议与预算。记录全部失败与不确定性，不将离线模拟器冒充生产或真实模型结果。

## 5. 验收

通过测试，推导核心公式或不变量，补一个原创边界反例，说明时间/空间复杂度及生产局限。

## 6. 延伸阅读

- https://scikit-learn.org/stable/modules/generated/sklearn.metrics.pairwise.cosine_similarity.html
