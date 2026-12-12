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
