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

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

回报按折扣 γ 加未来奖励，重近奖励且 γ<1、有界奖时无穷和有界。G_t=r_t+γG_{t+1}。真终态无未来奖，截断可显式 Bootstrap。奖励不同回报。

### 先预测，再看答案

**问题：** 奖励 [1,0,2]、γ=.5，算各位置回报。

<details><summary>完整参考解析</summary>

倒序 G2=2、G1=1、G0=1.5。终态重置续值，截断不总终态。逆扫 O(T) vs 全后缀 O(T²)。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def returns(rewards, done, gamma, bootstrap=0):
    if len(rewards)!=len(done) or not 0<=gamma<=1:
        raise ValueError("invalid trajectory")
    out=[]
    g=bootstrap
    for r,d in zip(reversed(rewards),reversed(done)):
        g=r+gamma*(not d)*g
        out.append(g)
    return out[::-1]
```

</details>

```bash
python scripts/check.py 47-discounted-returns
python scripts/check.py 47-discounted-returns --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

随机有限序列及 γ0/1 边界比逆递推与直接和。加 done mask/截断 Bootstrap，验下 Episode 奖不跨界。扫 γ 报有效 Horizon/数误差，不无训练称策略改善。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
