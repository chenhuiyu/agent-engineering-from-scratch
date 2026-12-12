# 表格 Q-learning 更新

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../70-value-iteration/README.zh-CN.md)

**L5 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学或工程契约

Q-learning 更新 Q(s,a)←Q(s,a)+α[r+γmax Q(s',a')−Q(s,a)]。它是 off-policy：即使行为策略探索，目标用贪心动作。真实终止省略 bootstrap；时间截断需判断延续价值。收敛需要访问、步长及平稳环境等假设。

![Tabular Q-learning update](../../docs/diagrams/mermaid/71-q-learning-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Observed transition"] -->
    B["Greedy next value"] -->
    C["TD error"] -->
    D["Q update"]
```
</details>

## 2. 手算或故障案例

旧值 2、奖励 1、下一最大 4、γ=.5、α=.1 得 2.1；终止得 1.9。

## 3. 动手实验

q_update 返回更新标量，非终止状态拒绝空下一动作价值。

阅读[测试](test_lab.py)，独立实现[练习](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 71-q-learning --exercise
python scripts/check.py 71-q-learning
```

## 4. 消融与研究作业

小网格使用 ε-greedy 训练，在相同种子比较 Q-learning 与 SARSA。

比较前固定数据/负载、种子、版本、评价协议与预算。记录全部失败与不确定性，不将离线模拟器冒充生产或真实模型结果。

## 5. 验收

通过测试，推导核心公式或不变量，补一个原创边界反例，说明时间/空间复杂度及生产局限。

## 6. 延伸阅读

- https://www.andrew.cmu.edu/course/10-703/textbook/BartoSutton.pdf
