# 折扣回报与终止掩码

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../18-sampling/README.zh-CN.md)

**L5 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学

在 episodic MDP 中 G_t=r_t+γ(1-d_t)G_{t+1}。真实终止清空未来回报；时间限制截断可从价值估计 bootstrap。反向递推复杂度 O(T)，不必逐个求和后缀。

![Discounted returns and terminal masks](../../docs/diagrams/mermaid/47-discounted-returns-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Reward sequence"] -->
    B["Terminal mask"] -->
    C["Backward return"] -->
    D["Target"]
```
</details>

## 2. 手算案例

奖励 [1,2,3]、终止标记 [False,True,False]、γ=.5、bootstrap=4，回报 [2,2,5]。

## 3. 动手实验

实现 returns，校验长度和 gamma，按终止掩码递推。

先阅读[测试](test_lab.py)，独立完成[练习代码](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 47-discounted-returns --exercise
python scripts/check.py 47-discounted-returns
```

## 4. 消融与进阶研究

在截断链上比较 Monte Carlo 和 bootstrap 目标，观察错误价值估计带来的偏差。

固定种子、输入及预算，先定义基线和成功指标；记录失败样本与所有版本。明确教学组件与真实生产系统或完整论文复现的差别。

## 5. 验收

通过测试、补充一个边界反例、提交手算推导及可复现实验报告。解释时间/空间复杂度、假设与生产缺口。

## 6. 一手阅读

- https://www.andrew.cmu.edu/course/10-703/textbook/BartoSutton.pdf
