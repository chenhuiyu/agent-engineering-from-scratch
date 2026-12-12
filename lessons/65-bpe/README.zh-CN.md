# BPE 分词：单步合并

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../04-llm-foundations/README.zh-CN.md)

**L1 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学或工程契约

BPE 反复统计语料中的相邻符号对，合并频率最高者，计数按词频加权。本教学变体不跨词边界，平局必须确定性处理。这是符号元组上的单步训练，而非完整 Byte-level Tokenizer。

![Byte-pair encoding: one merge step](../../docs/diagrams/mermaid/65-bpe-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Weighted word counts"] -->
    B["Adjacent pairs"] -->
    C["Deterministic max"] -->
    D["Merge occurrences"]
```
</details>

## 2. 手算或故障案例

('a','b') 词频 3 与 ('a','c') 词频 1 时选 ('a','b')；从左到右非重叠合并。

## 3. 动手实验

merge_step(corpus)：符号元组到正整数词频；返回所选 pair 与新语料，无 pair 时返回 None 与原计数。

阅读[测试](test_lab.py)，独立实现[练习](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 65-bpe --exercise
python scripts/check.py 65-bpe
```

## 4. 消融与研究作业

在多语玩具语料训练十次合并，比较 token 数，讨论 byte fallback 与词表冲突。

比较前固定数据/负载、种子、版本、评价协议与预算。记录全部失败与不确定性，不将离线模拟器冒充生产或真实模型结果。

## 5. 验收

通过测试，推导核心公式或不变量，补一个原创边界反例，说明时间/空间复杂度及生产局限。

## 6. 延伸阅读

- https://arxiv.org/abs/1508.07909
