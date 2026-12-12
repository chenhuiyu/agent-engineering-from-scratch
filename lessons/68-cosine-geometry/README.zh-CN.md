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

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

点积含方向长度，余弦除范数；单位向量 dot=cos、平方欧距=2−2cos。零向量余弦未定义；指标匹配训练索引契约。

### 先预测，再看答案

**问题：** a=(3,4)、b=(6,8)、q=(1,0)，算余弦点积排序。

<details><summary>完整参考解析</summary>

余弦均.6，点积3/6偏 b；归一 a/b 同、距离0。某模型长度有信息，训练期望点积不盲归一。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def cosine(u,v):
    import math
    if not u or len(u)!=len(v) or not all(math.isfinite(x) for x in (*u,*v)):
        raise ValueError("invalid vectors")
    a=max(map(abs,u));b=max(map(abs,v))
    if not a or not b:raise ValueError("zero vector")
    x=[z/a for z in u];y=[z/b for z in v]
    return max(-1.,min(1.,sum(i*j for i,j in zip(x,y))/(math.hypot(*x)*math.hypot(*y))))
```

</details>

```bash
python scripts/check.py 68-cosine-geometry
python scripts/check.py 68-cosine-geometry --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

测单位归一、尺度不变、反向/正交、零极值稳定范数。冻结标注语料比点/余弦排名，报检索及数误。相似非概率除非校准。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
