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

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

价值迭代 Bellman max 算最优折扣状态价值。V=max_a ΣP[r+γVnext]；γ<1有界奖时 sup 范数压缩收敛唯一点。需知转移/奖。

### 先预测，再看答案

**问题：** 单状态 stay 每步奖1、γ=.9，值？从0前三更新？

<details><summary>完整参考解析</summary>

V=10；更新1、1.9、2.71。两动作比即时+未来非仅即时；γ1持续正奖无有限值。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def value_iteration(mdp,gamma,steps):
    import math
    if not 0<=gamma<1 or type(steps) is not int or steps<0:raise ValueError("invalid settings")
    for actions in mdp.values():
        for transitions in actions.values():
            if not transitions or not math.isclose(sum(p for p,_,_ in transitions),1,abs_tol=1e-9) or any(not math.isfinite(p) or p<0 or s not in mdp or not math.isfinite(r) for p,s,r in transitions):
                raise ValueError("invalid transition")
    values={s:0. for s in mdp}
    for _ in range(steps):
        values={s:max((sum(p*(r+gamma*values[t]) for p,t,r in tr) for tr in actions.values()),default=0.) for s,actions in mdp.items()}
    return values
```

</details>

```bash
python scripts/check.py 70-value-iteration
python scripts/check.py 70-value-iteration --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

有限 MDP 真解析最优，比同步/异步、扫γ残差/迭代；验概率终态不可达，V取贪心策略。报收敛误差非模型训练收益。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
