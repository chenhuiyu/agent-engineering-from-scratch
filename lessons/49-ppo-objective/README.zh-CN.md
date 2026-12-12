# PPO 裁剪代理目标

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../48-gae/README.zh-CN.md)

**L5 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学

重要性比率 r=exp(logπ_new−logπ_old)。PPO 最大化 min(rA,clip(r,1−ε,1+ε)A)。正优势限制增加概率的激励，负优势限制降低概率的激励。裁剪不保证 KL 有界或单调改进。

![PPO clipped surrogate](../../docs/diagrams/mermaid/49-ppo-objective-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Old and new log-probability"] -->
    B["Importance ratio"] -->
    C["Clip with signed advantage"] -->
    D["Surrogate"]
```
</details>

## 2. 手算案例

比率 1.5、优势 2、ε=.2 时目标 2.4；比率 .5、优势 -2 时目标 -1.6。

## 3. 动手实验

实现需要最大化的标量目标，验证输入。

先阅读[测试](test_lab.py)，独立完成[练习代码](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 49-ppo-objective --exercise
python scripts/check.py 49-ppo-objective
```

## 4. 消融与进阶研究

绘制 A=±1 时目标随比率变化曲线，解释价值损失、熵和 KL 监测为何是独立训练组件。

固定种子、输入及预算，先定义基线和成功指标；记录失败样本与所有版本。明确教学组件与真实生产系统或完整论文复现的差别。

## 5. 验收

通过测试、补充一个边界反例、提交手算推导及可复现实验报告。解释时间/空间复杂度、假设与生产缺口。

## 6. 一手阅读

- https://arxiv.org/abs/1707.06347
