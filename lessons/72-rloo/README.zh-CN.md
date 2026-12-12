# 留一奖励基线 RLOO

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../51-grpo-advantages/README.zh-CN.md)

**L5 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学或工程契约

同一 Prompt 的 K 个独立样本，b_i=Σ_{j≠i}r_j/(K−1)，A_i=r_i−b_i。与包含自身均值不同，基线排除本样本奖励，在独立采样条件下与动作无关。优势和为零；相关回答会破坏独立性假设。

![Leave-one-out reward baselines](../../docs/diagrams/mermaid/72-rloo-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Independent completions"] -->
    B["Exclude own reward"] -->
    C["Leave-one-out mean"] -->
    D["Centered advantages"]
```
</details>

## 2. 手算或故障案例

奖励 [0,1,2] 得 [-1.5,0,1.5]；K=1 未定义。

## 3. 动手实验

rloo(rewards) 返回至少两个有限值的优势。

阅读[测试](test_lab.py)，独立实现[练习](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 72-rloo --exercise
python scripts/check.py 72-rloo
```

## 4. 消融与研究作业

对独立及人为相关样本估计梯度方差，比较包含自身均值与留一尺度。

比较前固定数据/负载、种子、版本、评价协议与预算。记录全部失败与不确定性，不将离线模拟器冒充生产或真实模型结果。

## 5. 验收

通过测试，推导核心公式或不变量，补一个原创边界反例，说明时间/空间复杂度及生产局限。

## 6. 延伸阅读

- https://arxiv.org/abs/2402.14740

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

留一基线用同组其他样本估期望奖，不含自身。IID 样本在给定 Prompt 下基线独立动作。中心分子是组均中心值 G/(G−1) 倍；相关可破独立。

### 先预测，再看答案

**问题：** 奖[0,0,1]，算 RLOO 与普通中心奖。

<details><summary>完整参考解析</summary>

RLOO=[−.5,−.5,1]；中心[−1/3,−1/3,2/3]，倍1.5。G1无他样，拒或另定义基线。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def rloo(rewards):
    import math
    r=list(rewards)
    if len(r)<2 or not all(math.isfinite(x) for x in r):raise ValueError("need finite group")
    total=math.fsum(r)
    return [x-(total-x)/(len(r)-1) for x in r]
```

</details>

```bash
python scripts/check.py 72-rloo
python scripts/check.py 72-rloo --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

冻结 Bernoulli 枚举真期望梯度，等 rollout 多种子比 REINFORCE/组均/LOO，报偏方差含相关失效。再独立训练比较回报，归一非完整算法。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
