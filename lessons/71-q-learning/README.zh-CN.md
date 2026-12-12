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

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

Q-learning 用观测奖和最佳下一动作估值更新 Q←Q+α[r+γ maxQnext−Q]。目标贪心行为可探索，Off-policy。表格收敛需访问/LR/平稳有限环境；函数近似改保证。

### 先预测，再看答案

**问题：** Q=2、奖1、next max4、γ.9、α.5，新 Q？终态呢？

<details><summary>完整参考解析</summary>

目标4.6，更新3.3；终态目标1、新 Q1.5。跨终态 Bootstrap 泄下 Episode 奖；探索影响覆盖。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def q_update(old,reward,next_values,done,alpha,gamma):
    import math
    if not 0<alpha<=1 or not 0<=gamma<=1 or not all(math.isfinite(x) for x in (old,reward)):
        raise ValueError("invalid settings")
    if not done and (not next_values or not all(math.isfinite(x) for x in next_values)):
        raise ValueError("missing next values")
    target=reward if done else reward+gamma*max(next_values)
    return old+alpha*(target-old)
```

</details>

```bash
python scripts/check.py 71-q-learning
python scripts/check.py 71-q-learning --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

小 Gridworld 价值迭代 oracle，扫 LR/ε-greedy/种子，记访问回报 Q误差、终态 mask 随机奖。探索与贪评独立，比固定衰减，不称神经 RL 泛收敛。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
