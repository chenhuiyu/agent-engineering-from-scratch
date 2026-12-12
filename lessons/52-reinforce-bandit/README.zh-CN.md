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

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

策略梯度按奖/回报加权采样动作 score 梯度 ∇logπ(a)。归一策略下 score 期望零，减与动作独立基线不改梯度期望，可降方差；依动作基线可引偏。

### 先预测，再看答案

**问题：** Bernoulli a∈{0,1}、p=.25、奖=a、logit θ，精确期望奖励梯度？

<details><summary>完整参考解析</summary>

E[r(a−p)]=p(1−p)=.1875；a1贡献 .25×.75，a0奖零；常基线 b 期望项零。枚举两动作为采样估计 oracle。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def train(seed,steps,lr,baseline=0):
    import random,math
    if type(steps) is not int or steps<0 or not math.isfinite(lr) or lr<=0 or not math.isfinite(baseline):
        raise ValueError("invalid training settings")
    rng=random.Random(seed)
    theta=0.
    def sigmoid(x):
        return 1/(1+math.exp(-x)) if x>=0 else math.exp(x)/(1+math.exp(x))
    for _ in range(steps):
        p=sigmoid(theta)
        a=int(rng.random()<p)
        theta+=lr*(a-baseline)*(a-p)
    return sigmoid(theta)
```

</details>

```bash
python scripts/check.py 52-reinforce-bandit
python scripts/check.py 52-reinforce-bandit --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

冻结 θ/奖表，多种子比无基线、常数和刻意依动作基线，估均偏方差对精确梯度。再独立固定 LR 训练报回报曲线；训练改变策略，不等同固定策略方差。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
