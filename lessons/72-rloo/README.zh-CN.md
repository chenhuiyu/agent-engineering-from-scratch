# 留一奖励基线 RLOO

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../51-grpo-advantages/README.zh-CN.md)

**L5 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学或工程契约

同一 Prompt 的 K 个独立样本，b_i=Σ_{j≠i}r_j/(K−1)，A_i=r_i−b_i。与包含自身均值不同，基线排除本样本奖励，在独立采样条件下与动作无关。优势和为零；相关回答会破坏独立性假设。

![Leave-one-out reward baselines](../../docs/diagrams/mermaid/72-rloo-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Independent completions"] -->
    B["Exclude own reward"] -->
    C["Leave-one-out mean"] -->
    D["Centered advantages"]
```
</details>

## 2. 手算或故障案例

奖励 [0,1,2] 得 [-1.5,0,1.5]；K=1 未定义。

## 3. 动手实验

rloo(rewards) 返回至少两个有限值的优势。

阅读[测试](test_lab.py)，独立实现[练习](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 72-rloo --exercise
python scripts/check.py 72-rloo
```

## 4. 消融与研究作业

对独立及人为相关样本估计梯度方差，比较包含自身均值与留一尺度。

比较前固定数据/负载、种子、版本、评价协议与预算。记录全部失败与不确定性，不将离线模拟器冒充生产或真实模型结果。

## 5. 验收

通过测试，推导核心公式或不变量，补一个原创边界反例，说明时间/空间复杂度及生产局限。

## 6. 延伸阅读

- https://arxiv.org/abs/2402.14740
