# GRPO 组相对优势

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../49-ppo-objective/README.zh-CN.md)

**L5 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学

同一 Prompt 的一组回答可使用教学变体 A_i=(r_i−mean(r))/(population_std(r)+ε)。完全相同奖励组的归一化优势为零。组大小和奖励方差影响梯度尺度与偏差；本实验仅计算优势，不包含完整 GRPO 的裁剪目标、token mask 和参考 KL。

![GRPO group-relative advantages](../../docs/diagrams/mermaid/51-grpo-advantages-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Sample same prompt"] -->
    B["Group rewards"] -->
    C["Mean and variance"] -->
    D["Relative advantages"]
```
</details>

## 2. 手算案例

[0,2] 的归一化结果趋近 [-1,1]；[3,3] 两项均为零。

## 3. 动手实验

实现非空有限奖励组的归一化优势。

先阅读[测试](test_lab.py)，独立完成[练习代码](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 51-grpo-advantages --exercise
python scripts/check.py 51-grpo-advantages
```

## 4. 消融与进阶研究

比较总体/样本标准差、组大小 2/8/32 和全零奖励组，区分 Prompt 级与 token 级加权。

固定种子、输入及预算，先定义基线和成功指标；记录失败样本与所有版本。明确教学组件与真实生产系统或完整论文复现的差别。

## 5. 验收

通过测试、补充一个边界反例、提交手算推导及可复现实验报告。解释时间/空间复杂度、假设与生产缺口。

## 6. 一手阅读

- https://arxiv.org/abs/2402.03300

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

组相对学习同一 Prompt 采多个回答比奖励。按组均值标准差归一使优势中心化，但同奖组无相对信号。组大小影响样本成本和有效组概率。策略目标、参考 KL、裁剪及 Token 加权独立。

### 先预测，再看答案

**问题：** 奖励 [0,0,0,1]，算均值、总体标准差和优势（忽略微小 epsilon）。

<details><summary>完整参考解析</summary>

μ=.25、σ=sqrt(.1875)=.433；优势[−.577,−.577,−.577,1.732]，和零。全对全错均零；独立成功 p 时零信号概率 p^G+(1−p)^G。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def advantages(rewards,eps=1e-8):
    import math,statistics
    r=list(rewards)
    if not r or not all(math.isfinite(x) for x in r) or not math.isfinite(eps) or eps<=0:
        raise ValueError("invalid rewards")
    mean=statistics.mean(r)
    std=statistics.pstdev(r)
    return [(x-mean)/(std+eps) for x in r]
```

</details>

```bash
python scripts/check.py 51-grpo-advantages
python scripts/check.py 51-grpo-advantages --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

固定 rollout 总数扫 G/p，分报有效组、梯度方差、成本。总体除 G、样本除 G−1，尺度不同；加相关回答证独立式失效。冻结策略比 RLOO 与组归一；标量归一非完整 GRPO。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
