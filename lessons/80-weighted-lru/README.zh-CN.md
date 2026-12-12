# 字节预算 LRU Cache

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../56-prefix-cache/README.zh-CN.md)

**L4 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学或工程契约

条目大小不等时按数量限制缓存会失效。加权 LRU 淘汰最久未访问项直到总字节数满足预算；读取更新新鲜度，替换减旧权重，超大条目不能违反预算。本单进程实现未解决并发或分布式一致性。

![Byte-budgeted LRU cache](../../docs/diagrams/mermaid/80-weighted-lru-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Incoming value bytes"] -->
    B["Check byte budget"] -->
    C["Evict oldest"] -->
    D["Store and update weight"]
```
</details>

## 2. 手算或故障案例

预算 5，a=2、b=3；访问 a，再插入 c=3，淘汰 b。

## 3. 动手实验

Cache、get、put；value 为 bytes，超大值拒绝且不修改缓存。

阅读[测试](test_lab.py)，独立实现[练习](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 80-weighted-lru --exercise
python scripts/check.py 80-weighted-lru
```

## 4. 消融与研究作业

在偏斜访问轨迹比较条目数 LRU 和字节 LRU，报告字节命中率及淘汰数。

比较前固定数据/负载、种子、版本、评价协议与预算。记录全部失败与不确定性，不将离线模拟器冒充生产或真实模型结果。

## 5. 验收

通过测试，推导核心公式或不变量，补一个原创边界反例，说明时间/空间复杂度及生产局限。

## 6. 延伸阅读

- https://docs.python.org/3/library/collections.html#collections.OrderedDict
