# 在线 Softmax 与分块 Attention

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../18-sampling/README.zh-CN.md)

**L5 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学

对单 query 分数 s_i 与向量 v_i，维护最大值 m、归一化量 z 和分子 u。新最大值 m' 到来时以 exp(m−m') 重缩放历史状态再加 exp(s−m')。u/z 在浮点误差范围等价精确 Softmax Attention，无需物化概率向量。本实验是 CPU 递推而非 CUDA FlashAttention Kernel。

![Online softmax and tiled attention](../../docs/diagrams/mermaid/54-online-attention-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["New score and value"] -->
    B["Update running max"] -->
    C["Rescale old sums"] -->
    D["Return numerator / z"]
```
</details>

## 2. 手算案例

分数 [1000,1000] 对应值 [2,4] 得 3 且不溢出；新增 1001 必须重缩放历史项。

## 3. 动手实验

实现流式 Attention，拒绝空输入、非有限值、维度不一致。

先阅读[测试](test_lab.py)，独立完成[练习代码](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 54-online-attention --exercise
python scripts/check.py 54-online-attention
```

## 4. 消融与进阶研究

实现两个独立累积块的合并，验证浮点误差下结合律，解释 GPU IO 与 FLOPs 区别。

固定种子、输入及预算，先定义基线和成功指标；记录失败样本与所有版本。明确教学组件与真实生产系统或完整论文复现的差别。

## 5. 验收

通过测试、补充一个边界反例、提交手算推导及可复现实验报告。解释时间/空间复杂度、假设与生产缺口。

## 6. 一手阅读

- https://arxiv.org/abs/2205.14135
