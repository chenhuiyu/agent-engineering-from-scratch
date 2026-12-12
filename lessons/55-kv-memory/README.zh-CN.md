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

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

自回归解码缓存已处理 token 的 K/V 向量。KV 字节依层数、序长、KV 头、头维、批及 dtype；GQA 相对 Query 头减 KV 头。缓存与权重、临时激活、分配器开销不同。

### 先预测，再看答案

**问题：** 32层、8 KV头、头维128、BF16 2字节、4096 token、batch1，估 KV。

<details><summary>完整参考解析</summary>

2(K/V)×32×8×128×2×4096=536870912字节=512MiB。批或 token 翻倍理想缓存翻倍。16 token 页按序列向上取整；实际显存另有元数据/工作区。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def memory(lengths,layers,kv_heads,head_dim,element_bytes,block):
    args=(layers,kv_heads,head_dim,element_bytes,block)
    if any(type(x) is not int or x<=0 for x in args):
        raise ValueError("invalid model geometry")
    lengths=list(lengths)
    if any(type(x) is not int or x<0 for x in lengths):
        raise ValueError("invalid length")
    per=2*layers*kv_heads*head_dim*element_bytes
    return sum(lengths)*per,sum((t+block-1)//block*block for t in lengths)*per
```

</details>

```bash
python scripts/check.py 55-kv-memory
python scripts/check.py 55-kv-memory --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

扫序长/批/KV头/dtype公式，比页取整与真 token 报碎片。硬件固定模型引擎预热同步，测 allocated/reserved 峰，分权重 KV 临时；检查租户所有权及容量拒。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
