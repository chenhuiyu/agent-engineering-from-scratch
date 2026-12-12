# KV Cache 显存与分页碎片

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../54-online-attention/README.zh-CN.md)

**L5 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学

Decoder Attention 的每 token KV 字节数为 2×层数×KV 头数×头维度×元素字节数。GQA 比 MHA 减少 KV 头；TP 可能分片或复制 KV，依实现而定。固定页预留 ceil(T/B)×B 个槽位，无前缀共享时每请求至多浪费 B−1。忽略元数据、激活及量化开销。

![KV cache memory and page fragmentation](../../docs/diagrams/mermaid/55-kv-memory-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Model geometry"] -->
    B["KV bytes per token"] -->
    C["Round lengths to pages"] -->
    D["Used and allocated bytes"]
```
</details>

## 2. 手算案例

32 层、8 KV 头、头维度 128、bf16：131072 字节/token。长度 [17,32]、页 16，分配 64 槽，浪费 15。

## 3. 动手实验

实现返回实际及预留字节数的内存估算。

先阅读[测试](test_lab.py)，独立完成[练习代码](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 55-kv-memory --exercise
python scripts/check.py 55-kv-memory
```

## 4. 消融与进阶研究

固定长度直方图扫描页大小，比较碎片与元数据取舍，再单独验证真实引擎显存。

固定种子、输入及预算，先定义基线和成功指标；记录失败样本与所有版本。明确教学组件与真实生产系统或完整论文复现的差别。

## 5. 验收

通过测试、补充一个边界反例、提交手算推导及可复现实验报告。解释时间/空间复杂度、假设与生产缺口。

## 6. 一手阅读

- https://arxiv.org/abs/2309.06180
