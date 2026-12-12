# 有界 Beam Search 与规划

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../07-workflows-planning/README.zh-CN.md)

**L5 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学

Beam Search 每轮扩展后按排序函数保留 k 个部分状态，牺牲广度节省内存，但可能剪掉全局最优；并非 A*，一般不保证最优。本有限树使用可加边分数与固定深度预算，确定性平局规则支持复现。

![Bounded beam search and planning](../../docs/diagrams/mermaid/53-beam-search-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Expand states"] -->
    B["Accumulate scores"] -->
    C["Keep top k"] -->
    D["Repeat to depth"]
```
</details>

## 2. 手算案例

贪心选 A(+4) 后续 0；宽度 2 保留 B(+3) 后续 +10，总分 13。

## 3. 动手实验

实现返回 (分数,路径) 的固定深度搜索，无完整路径返回 None。

先阅读[测试](test_lab.py)，独立完成[练习代码](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 53-beam-search --exercise
python scripts/check.py 53-beam-search
```

## 4. 消融与进阶研究

在相同生成树比较宽度 1、2、4，用小树穷举计扩展状态数及最优差距。

固定种子、输入及预算，先定义基线和成功指标；记录失败样本与所有版本。明确教学组件与真实生产系统或完整论文复现的差别。

## 5. 验收

通过测试、补充一个边界反例、提交手算推导及可复现实验报告。解释时间/空间复杂度、假设与生产缺口。

## 6. 一手阅读

- https://arxiv.org/abs/2305.10601
