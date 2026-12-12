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

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

数量缓存变尺寸可超内存。Weighted LRU 记总字节，淘汰最久未用至可装。超大对象应无损拒；真实内存含元数据/Pin 引用。

### 先预测，再看答案

**问题：** 容量10、a/b/c各3，插 x9 淘汰啥？x11呢？

<details><summary>完整参考解析</summary>

x9需全淘；x11单独也超，无变更拒。价值低 x9 可准入拒。Hash+有序链命中及每淘均摊 O(1)。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
class Cache:
    def __init__(self,capacity):
        from collections import OrderedDict
        if type(capacity) is not int or capacity<1:raise ValueError("invalid capacity")
        self.capacity=capacity;self.size=0;self.data=OrderedDict()
    def get(self,key):
        if key not in self.data:return None
        self.data.move_to_end(key);return self.data[key]
    def put(self,key,value):
        if type(value) is not bytes:raise ValueError("bytes required")
        if len(value)>self.capacity:return False
        if key in self.data:self.size-=len(self.data.pop(key))
        while self.size+len(value)>self.capacity:
            _,old=self.data.popitem(last=False);self.size-=len(old)
        self.data[key]=value;self.size+=len(value);return True
```

</details>

```bash
python scripts/check.py 80-weighted-lru
python scripts/check.py 80-weighted-lru --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

混尺寸 Zipf/扫描/重复大对象，等字节比数量/字节/尺寸准入。报对象/字节命中、节工淘汰；测替换尺寸超大零 Pin，区分 payload/实际内存。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
