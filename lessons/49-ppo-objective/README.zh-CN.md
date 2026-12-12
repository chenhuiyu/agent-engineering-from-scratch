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

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

PPO 裁剪目标以 r=exp(new−old logp) 比同采动作概率。优势符号定期望方向。未裁与裁剪乘积取 min，移除过一边界激励；非 KL/参数硬界。

### 先预测，再看答案

**问题：** ε=.2、r1.5，A2 与−2 目标？r.5,A−2 呢？

<details><summary>完整参考解析</summary>

正 min(3,2.4)=2.4，负 min(−3,−2.4)=−3，r.5负 min(−1,−1.6)=−1.6。负 A 翻不等号，最小化 Loss 需取负。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def objective(ratio,advantage,epsilon):
    import math
    if not all(math.isfinite(x) for x in (ratio,advantage,epsilon)) or ratio<0 or not 0<=epsilon<1:
        raise ValueError("invalid surrogate inputs")
    clipped=max(1-epsilon,min(1+epsilon,ratio))
    return min(ratio*advantage,clipped*advantage)
```

</details>

```bash
python scripts/check.py 49-ppo-objective
python scripts/check.py 49-ppo-objective --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

画正负目标及非折点有限差分斜率，扫 ε。冻结旧 logp、mask 无效 token。玩具更新报各 epoch KL/回报/裁剪率；Value loss/熵/rollout 独立。组件非完整 PPO 复现。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
