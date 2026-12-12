# 广义优势估计 GAE

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../47-discounted-returns/README.zh-CN.md)

**L5 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学

TD 残差 δ_t=r_t+γ(1-d_t)V_{t+1}-V_t。GAE 以 γλ 和终止掩码反向累积残差。λ=0 为一步残差，λ=1 望远镜化为 bootstrap 回报减 V。真实收集器在截断边界要区分 bootstrap 与跨 episode trace 掩码。

![Generalized advantage estimation](../../docs/diagrams/mermaid/48-gae-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Rewards and values"] -->
    B["TD residual"] -->
    C["Backward γλ scan"] -->
    D["Advantages"]
```
</details>

## 2. 手算案例

奖励 [1,2]、价值 [.5,1,9]、终止 [False,True]、γ=.9 时残差 [1.4,1]，λ=.5 时优势 [1.85,1]。

## 3. 动手实验

实现 GAE，价值数组长度 T+1，终止处清空累积。

先阅读[测试](test_lab.py)，独立完成[练习代码](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 48-gae --exercise
python scripts/check.py 48-gae
```

## 4. 消融与进阶研究

在固定种子的噪声价值估计上扫描 λ，测相对于精确回报的方差和误差。

固定种子、输入及预算，先定义基线和成功指标；记录失败样本与所有版本。明确教学组件与真实生产系统或完整论文复现的差别。

## 5. 验收

通过测试、补充一个边界反例、提交手算推导及可复现实验报告。解释时间/空间复杂度、假设与生产缺口。

## 6. 一手阅读

- https://arxiv.org/abs/1506.02438

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

GAE 将 TD 残差 δ=r+γVnext−V 按 (γλ)^k 衰减和，λ 在短 TD 与长回报间插。价值不准有偏方差取舍；终态 mask 防混 Episode。

### 先预测，再看答案

**问题：** δ=[1,2,3]、γ=.9、λ=.5，末终止。A0？

<details><summary>完整参考解析</summary>

γλ=.45，A2=3、A1=3.35、A0=2.5075。λ0 为 δ；正确终值 λ1 望远镜为折扣回报减 V。截断另定义 Bootstrap。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def gae(rewards,values,done,gamma,lam):
    if len(values)!=len(rewards)+1 or len(done)!=len(rewards) or not (0<=gamma<=1 and 0<=lam<=1):
        raise ValueError("invalid trajectory")
    out=[0.0]*len(rewards)
    a=0
    for t in reversed(range(len(rewards))):
        m=not done[t]
        delta=rewards[t]+gamma*m*values[t+1]-values[t]
        a=delta+gamma*lam*m*a
        out[t]=a
    return out
```

</details>

```bash
python scripts/check.py 48-gae
python scripts/check.py 48-gae --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

逆扫比显式加权和，测终态截断 γ/λ 极值。模拟真价值及偏价值环境，多种子优势偏方差；冻结奖/值假设，数值验证区别训练收益。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
