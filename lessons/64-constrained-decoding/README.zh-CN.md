# 有限语言约束解码

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../04-llm-foundations/README.zh-CN.md)

**L2 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学

约束解码屏蔽不可能完成合法输出的下一 token。有限 token 序列集合可通过 Trie 精确查询下一步，包含显式 EOS 哨兵。语法合法不代表语义正确或有授权。本实验假设已 token 化的序列，而非完整 JSON Grammar。

![Finite-language constrained decoding](../../docs/diagrams/mermaid/64-constrained-decoding-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Finite valid sequences"] -->
    B["Match observed prefix"] -->
    C["Gather next IDs"] -->
    D["Allow explicit EOS"]
```
</details>

## 2. 手算案例

合法序列 [1,2] 与 [1,3]；前缀 [1] 允许 {2,3}，完整 [1,2] 允许 EOS。

## 3. 动手实验

实现下一 token 集合，拒绝序列或前缀包含 EOS。

先阅读[测试](test_lab.py)，独立完成[练习代码](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 64-constrained-decoding --exercise
python scripts/check.py 64-constrained-decoding
```

## 4. 消融与进阶研究

实现 Trie 缓存与 Grammar JSON Decoder，测试 token/前缀边界，并区分 schema 合法与业务规则。

固定种子、输入及预算，先定义基线和成功指标；记录失败样本与所有版本。明确教学组件与真实生产系统或完整论文复现的差别。

## 5. 验收

通过测试、补充一个边界反例、提交手算推导及可复现实验报告。解释时间/空间复杂度、假设与生产缺口。

## 6. 一手阅读

- https://arxiv.org/abs/2312.07104

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

约束解码在采样前 mask 违反语法/FSA 的 token，合法下 token 依 parser 态；token 可跨字符语法边。归一剩质量。语法约束非事实权限保证。

### 先预测，再看答案

**问题：** 概率 [.6,.3,.1] 首项非法，约束分布？

<details><summary>完整参考解析</summary>

余质量 .4，得[0,.75,.25]。全非法显式死端非静默解 Mask；EOS 仅接受态。合法 JSON 值仍可错。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def allowed_next(sequences,prefix,eos=-1):
    prefix=tuple(prefix)
    if eos in prefix:raise ValueError("prefix includes EOS")
    out=set()
    for seq in sequences:
        seq=tuple(seq)
        if eos in seq:raise ValueError("sequence includes EOS")
        if seq[:len(prefix)]==prefix:
            out.add(seq[len(prefix)] if len(seq)>len(prefix) else eos)
    return out
```

</details>

```bash
python scripts/check.py 64-constrained-decoding
python scripts/check.py 64-constrained-decoding --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

小语法枚举/字符串，比无约束+修复与 mask。测跨前缀 token、死端、转义、早 EOS。合法率/拒/延迟/正确独立；事后真实对象及权限校验。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
