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
