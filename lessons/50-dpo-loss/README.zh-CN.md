# DPO 成对偏好损失

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../49-ppo-objective/README.zh-CN.md)

**L5 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学

DPO 将选中与拒绝序列的 log 概率差与冻结参考模型比较。margin m=(logπ_c−logπ_r)−(logπref_c−logπref_r)，损失 softplus(−βm)。使用 max(x,0)+log1p(exp(−abs(x))) 稳定计算，策略/参考的序列 tokenization 与 mask 必须一致。

![Direct preference optimization loss](../../docs/diagrams/mermaid/50-dpo-loss-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Chosen vs rejected"] -->
    B["Reference correction"] -->
    C["β scaled margin"] -->
    D["Stable softplus"]
```
</details>

## 2. 手算案例

策略和参考 margin 相同时损失 log(2)，大正 margin 的损失趋近零。

## 3. 动手实验

实现有限标量 log 概率与正 beta 的 DPO loss。

先阅读[测试](test_lab.py)，独立完成[练习代码](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 50-dpo-loss --exercise
python scripts/check.py 50-dpo-loss
```

## 4. 消融与进阶研究

比较不等长偏好对的序列总和与长度归一化 margin，说明目标差异而非声称两者等价。

固定种子、输入及预算，先定义基线和成功指标；记录失败样本与所有版本。明确教学组件与真实生产系统或完整论文复现的差别。

## 5. 验收

通过测试、补充一个边界反例、提交手算推导及可复现实验报告。解释时间/空间复杂度、假设与生产缺口。

## 6. 一手阅读

- https://arxiv.org/abs/2305.18290
