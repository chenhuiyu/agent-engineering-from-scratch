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

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

BPE 反复合频繁相邻符号对建词表，语料词频加权计数。训练学合并规则，推理按 Tokenizer 规则确定应用。玩具词符号版非完整 Unicode/字节。

### 先预测，再看答案

**问题：** 语料 ('a','b','a','b')频2、('a','c')频3，最高加权对？

<details><summary>完整参考解析</summary>

('a','b')首词出现2×频2=4；('b','a')=2、('a','c')=3，合 a+b。左到右非重叠得 ('ab','ab')频2，平局确定。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def merge_step(corpus):
    from collections import Counter
    pairs=Counter()
    for word,n in corpus.items():
        if type(n) is not int or n<1:raise ValueError("invalid count")
        for p in zip(word,word[1:]):pairs[p]+=n
    if not pairs:return None,dict(corpus)
    pair=min(pairs,key=lambda p:(-pairs[p],p))
    result=Counter()
    for word,n in corpus.items():
        out=[];i=0
        while i<len(word):
            if tuple(word[i:i+2])==pair:
                out.append("".join(pair));i+=2
            else:
                out.append(word[i]);i+=1
        result[tuple(out)]+=n
    return pair,dict(result)
```

</details>

```bash
python scripts/check.py 65-bpe
python scripts/check.py 65-bpe --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

小多语符号训练多步、持规则顺序，比前后 token。测拼接碰撞、未见字、平局无对终止；解释字节回退归一，不称生产兼容。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
