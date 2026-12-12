# 可验证 Bandit 上的 REINFORCE

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../47-discounted-returns/README.zh-CN.md)

**L5 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学

伯努利策略 p=sigmoid(θ) 的 log 策略梯度为 a−p。若基线 b 与动作独立，单样本 (R−b)(a−p) 是期望奖励的无偏梯度估计。一步环境将估计器与长程信用分配隔离。固定随机种子，不外推到 LLM 训练性能。

![REINFORCE on a verifiable bandit](../../docs/diagrams/mermaid/52-reinforce-bandit-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Bernoulli policy"] -->
    B["Sample action"] -->
    C["Verifiable reward"] -->
    D["Score gradient"]
```
</details>

## 2. 手算案例

动作 1 奖励 1，否则 0。精确梯度 p(1−p)，多次更新应增大 p。

## 3. 动手实验

实现从 θ=0 出发的训练，返回概率，使用局部 RNG 和稳定 sigmoid。

先阅读[测试](test_lab.py)，独立完成[练习代码](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 52-reinforce-bandit --exercise
python scripts/check.py 52-reinforce-bandit
```

## 4. 消融与进阶研究

基线 0 与 .5 各运行 30 个种子，比较平均最终奖励、标准差和学习曲线而非最佳种子。

固定种子、输入及预算，先定义基线和成功指标；记录失败样本与所有版本。明确教学组件与真实生产系统或完整论文复现的差别。

## 5. 验收

通过测试、补充一个边界反例、提交手算推导及可复现实验报告。解释时间/空间复杂度、假设与生产缺口。

## 6. 一手阅读

- https://arxiv.org/abs/2402.14740
