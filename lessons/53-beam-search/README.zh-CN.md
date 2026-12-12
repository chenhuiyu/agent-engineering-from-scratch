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

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

Beam Search 保固定数量按累计 log 概率评分的前缀，是近似搜索。低概率前缀后来可成最佳完整序列。EOS、长度归一及完成候选记账影响选取。贪心为宽1。

### 先预测，再看答案

**问题：** 首 token A=.6、B=.4，A 后最佳完成.5，B 后1。哪整序列最优？贪心选？

<details><summary>完整参考解析</summary>

A 路 .3、B 路 .4；贪心首步丢 B 漏最优，宽2在小例保二者。log 分相加，EOS 不再扩。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def search(tree,start,width,depth):
    if type(width) is not int or width<1 or type(depth) is not int or depth<0:
        raise ValueError("invalid search budget")
    beam=[(0,(start,))]
    for _ in range(depth):
        candidates=[(s+w,p+(v,)) for s,p in beam for v,w in tree.get(p[-1],[])]
        beam=sorted(candidates,key=lambda x:(-x[0],x[1]))[:width]
        if not beam:return None
    return beam[0]
```

</details>

```bash
python scripts/check.py 53-beam-search
python scripts/check.py 53-beam-search --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

造有限概率树精确穷举 oracle，扫宽/长度罚；报完整序列概率、差、扩节点、内存含早 EOS/平局。模型质量独立，Beam 非一般采样器。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
