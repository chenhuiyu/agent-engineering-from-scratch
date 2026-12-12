# 后交互 Token 检索 MaxSim

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../09-rag-retrieval/README.zh-CN.md)

**L3 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学

ColBERT 风格 MaxSim 对每个 query token 取与文档 token 最大点积再求和。即使无关 token 稀释平均 Embedding，也保留 token 级匹配。无索引时复杂度 O(QDdim)，归一化、学习编码器和压缩是独立组件。

![Late-interaction token retrieval](../../docs/diagrams/mermaid/63-maxsim-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Query token vectors"] -->
    B["Document token vectors"] -->
    C["Max per query token"] -->
    D["Sum maxima"]
```
</details>

## 2. 手算案例

q=[[1,0],[0,1]], d=[[1,0],[0,1],[-1,0]] 得 MaxSim=2。

## 3. 动手实验

实现点积 MaxSim，拒绝空向量或维度不匹配。

先阅读[测试](test_lab.py)，独立完成[练习代码](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 63-maxsim --exercise
python scripts/check.py 63-maxsim
```

## 4. 消融与进阶研究

控制干扰 token 比较均值池化和 MaxSim，除排序外报告延迟和内存。

固定种子、输入及预算，先定义基线和成功指标；记录失败样本与所有版本。明确教学组件与真实生产系统或完整论文复现的差别。

## 5. 验收

通过测试、补充一个边界反例、提交手算推导及可复现实验报告。解释时间/空间复杂度、假设与生产缺口。

## 6. 一手阅读

- https://arxiv.org/abs/2004.12832

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

Late Interaction 为文档/查询保多向量非单压缩。MaxSim 对每 query token 取文档 token 最大相似再和。保局部匹配却可多 query 共用 doc token，存算成本高。

### 先预测，再看答案

**问题：** 相似矩阵行 query [[.9,.2],[.3,.8]]，MaxSim？删第二 doc token 呢？

<details><summary>完整参考解析</summary>

.9+.8=1.7；删后 .9+.3=1.2。和受 Query 长度影响，Padding Mask；m/n 个 d 维朴素 O(mnd)。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def maxsim(query,doc):
    import math
    if not query or not doc or not query[0]:
        raise ValueError("empty vectors")
    dim=len(query[0])
    if any(len(v)!=dim or not all(math.isfinite(x) for x in v) for v in [*query,*doc]):
        raise ValueError("invalid dimensions")
    return sum(max(sum(a*b for a,b in zip(q,d)) for d in doc) for q in query)
```

</details>

```bash
python scripts/check.py 63-maxsim
python scripts/check.py 63-maxsim --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

需不同局部事实查询，比 pooled cosine/MaxSim，固定向量候选。测空、padding、维度、平局；报相关指标索引延迟，Late Interaction 非逻辑蕴含证明。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
