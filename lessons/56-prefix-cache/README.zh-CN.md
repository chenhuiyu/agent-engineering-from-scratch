# 前缀复用与缓存隔离

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../55-kv-memory/README.zh-CN.md)

**L5 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学

自回归因果 Attention 在模型权重、Tokenizer、位置和 Adapter 相同时允许复用相同前缀的 KV。缓存键必须包含执行命名空间；跨租户复用可能泄漏信息。本实验存 token 元组而非 KV 张量，最长缓存前缀在理想计数中节省对应预填充 token。

![Prefix reuse and cache isolation](../../docs/diagrams/mermaid/56-prefix-cache-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Trusted namespace"] -->
    B["Cached token prefix"] -->
    C["Longest match"] -->
    D["Prefill savings"]
```
</details>

## 2. 手算案例

缓存 (tenant-A, model-v1, [1,2,3])；[1,2,4] 仅在含该前缀、相同租户和模型时复用两 token。

## 3. 动手实验

实现添加和复用查询，命名空间为可信不可变身份，支持重叠前缀。

先阅读[测试](test_lab.py)，独立完成[练习代码](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 56-prefix-cache --exercise
python scripts/check.py 56-prefix-cache
```

## 4. 消融与进阶研究

用 Radix Trie 和 LRU 字节预算替代线性扫描，分别报告命中率、节省 token 和耗时。

固定种子、输入及预算，先定义基线和成功指标；记录失败样本与所有版本。明确教学组件与真实生产系统或完整论文复现的差别。

## 5. 验收

通过测试、补充一个边界反例、提交手算推导及可复现实验报告。解释时间/空间复杂度、假设与生产缺口。

## 6. 一手阅读

- https://arxiv.org/abs/2312.07104

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

Prefix Cache 仅有效前缀和模型执行配置匹配时复用 KV，非语义答案缓存。键含 tokenizer/model 版本、adapter、位置配置及租户。共享可变或越权态不安全。

### 先预测，再看答案

**问题：** 两请求共享首1000 token，后缀20/30，精确复用时第二省多少 prefill token？

<details><summary>完整参考解析</summary>

理想记账省1000重复前缀处理，非必然省1000/1030墙时。Tokenizer/adapter/model/范围不同可无效；身份基于精确 token 和配置。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
class Cache:
    def __init__(self):
        self.entries={}
    def add(self,namespace,tokens):
        t=tuple(tokens)
        self.entries.setdefault(namespace,set()).add(t)
    def reused(self,namespace,tokens):
        t=tuple(tokens);best=0
        for old in self.entries.get(namespace,()):
            n=0
            for a,b in zip(old,t):
                if a!=b:break
                n+=1
            best=max(best,n)
        return best
```

</details>

```bash
python scripts/check.py 56-prefix-cache
python scripts/check.py 56-prefix-cache --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

重放共享/近似/无关请求，比无缓存/精确前缀及字节预算。报复用 token、查淘汰成本、TTFT、隔离。版本变失效测租户冲突，不从命中推正确。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
