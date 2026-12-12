# TTL 与时间感知记忆检索

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../25-memory-versioning/README.zh-CN.md)

**L3 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学或工程契约

事实即使语义相关也可能过期。相对 TTL 使用显式观察时间、过期时间及调用方提供的单调时钟。过期值不能进入检索；TTL 不等于同意、物理删除或血缘传播。时间有效性与新鲜度排序分离。

![TTL and time-aware memory retrieval](../../docs/diagrams/mermaid/81-memory-ttl-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Write fact and expiry"] -->
    B["Trusted monotonic clock"] -->
    C["Expiration filter"] -->
    D["Return valid fact"]
```
</details>

## 2. 手算或故障案例

t=10 写入 TTL=5 的事实，14.9 有效，15 无效。

## 3. 动手实验

Memory.put 与 get；拒绝时间倒退、非法 TTL；缺失或过期返回 None。

阅读[测试](test_lab.py)，独立实现[练习](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 81-memory-ttl --exercise
python scripts/check.py 81-memory-ttl
```

## 4. 消融与研究作业

在合成变化事实比较 TTL 策略，报告陈旧回答率及不必要遗忘，并整合删除血缘。

比较前固定数据/负载、种子、版本、评价协议与预算。记录全部失败与不确定性，不将离线模拟器冒充生产或真实模型结果。

## 5. 验收

通过测试，推导核心公式或不变量，补一个原创边界反例，说明时间/空间复杂度及生产局限。

## 6. 延伸阅读

- https://docs.python.org/3/library/time.html#time.monotonic

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

TTL 相对时源限新鲜，非删除或同意政策。进程内相对用单调钟，跨重启用定义持久时间戳/权威时。排序前过滤过期；惰清仍物理留字节。

### 先预测，再看答案

**问题：** t10写 TTL5，14.999有效？15？过期等于清除？

<details><summary>完整参考解析</summary>

15前有效、15过期，半开[10,15)。逻辑排除非物理清除含缓存备份摘要。墙钟回退可延朴素 TTL，适当时钟明策。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
class Memory:
    def __init__(self):
        self.data={};self.last=float("-inf")
    def clock(self,now):
        import math
        if not math.isfinite(now) or now<self.last:raise ValueError("invalid clock")
        self.last=now
    def put(self,key,value,now,ttl):
        import math
        if not math.isfinite(ttl) or ttl<=0 or not math.isfinite(now+ttl):raise ValueError("invalid ttl")
        self.clock(now);self.data[key]=(value,now+ttl)
    def get(self,key,now):
        self.clock(now)
        row=self.data.get(key)
        if row is None or now>=row[1]:return None
        return row[0]
```

</details>

```bash
python scripts/check.py 81-memory-ttl
python scripts/check.py 81-memory-ttl --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

虚拟时钟测边界覆盖迟到回退。变化事实比无/固定/分类 TTL，报陈旧、误忘、刷新成本；过期失效缓存，记逻辑物理保留删除。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
