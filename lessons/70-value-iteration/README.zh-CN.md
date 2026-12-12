# MDP 价值迭代与 Bellman 最优性

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../47-discounted-returns/README.zh-CN.md)

**L5 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学或工程契约

有限折扣 MDP 中 V(s)=max_a ΣP(s'|s,a)[r+γV(s')]。γ<1 时 Bellman 算子在 sup norm 下收缩，同步迭代收敛。无动作终止状态价值为零。模型式规划假定转移概率已知，与从采样轨迹学习的策略梯度不同。

![MDP value iteration and Bellman optimality](../../docs/diagrams/mermaid/70-value-iteration-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Transition model"] -->
    B["Expected action values"] -->
    C["Bellman max"] -->
    D["Repeated update"]
```
</details>

## 2. 手算或故障案例

自环奖励 1、γ=.5 的状态价值为 2；无动作终止状态为 0。

## 3. 动手实验

value_iteration：状态→动作→(概率、下状态、奖励) 列表；从零同步更新。

阅读[测试](test_lab.py)，独立实现[练习](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 70-value-iteration --exercise
python scripts/check.py 70-value-iteration
```

## 4. 消融与研究作业

实现策略提取及残差停止，对 γ=.5、.9、.99 测收敛并比较 Model-free 更新。

比较前固定数据/负载、种子、版本、评价协议与预算。记录全部失败与不确定性，不将离线模拟器冒充生产或真实模型结果。

## 5. 验收

通过测试，推导核心公式或不变量，补一个原创边界反例，说明时间/空间复杂度及生产局限。

## 6. 延伸阅读

- https://www.andrew.cmu.edu/course/10-703/textbook/BartoSutton.pdf
