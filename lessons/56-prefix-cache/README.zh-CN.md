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
