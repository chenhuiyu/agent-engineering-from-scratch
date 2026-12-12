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
