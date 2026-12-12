# 有界队列与背压

[English](README.md) · [课程主页](../../README.zh-CN.md)

**L4 · 60–120 min**

## 1. 原理、数学与取舍

Little 定律 L=λW 描述稳定系统中平均在途量、吞吐与停留时间。无界队列将过载转化为内存增长和延迟。采用有界准入、固定 worker、取消和显式拒绝。本实验用有界 asyncio 队列处理有限 iterable，不是消息中间件。

图：队列超过上限时系统开始减载——新工作被拒绝，而不是无限制堆积。

![有界队列与背压 — 图表](../../docs/diagrams/mermaid/38-backpressure.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Work arrives"] --> B["Queue depth"]
    B --> C["Over limit?"]
    C -->|"no"| D["Accept work"]
    C -->|"yes"| E["Shed load"]
    E --> F["Reject or delay"]
    D --> G["Worker processes"]
    G --> B
```
</details>

## 2. 工程案例

3 个 worker、队列容量 2，活跃任务不超过 3，排队不超过 2。

图：运行中的任务不超过 3 个，等待的任务不超过 2 个，结果按输入顺序返回。

![3 个工作者、容量 2：边界成立](../../docs/diagrams/mermaid/38-backpressure-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["process(items, fn, workers=3, capacity=2)"] --> B["Bounded queue, capacity 2"]
    B --> C["Waiting jobs never exceed 2"]
    A --> D["3 workers"]
    D --> E["Active jobs never exceed 3"]
    C --> F["Results in input order"]
    E --> F
    F --> G["Failure: propagate, cancel remaining"]
```
</details>

## 3. 动手实验与契约

实现 async process(items,fn,workers=3,capacity=2)，有界队列保持输入顺序，失败传播并取消其余任务。

先写正常、边界、失败测试，再实现练习；通过后比较参考答案。 [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 38-backpressure --exercise
```

## 4. 进阶研究作业

分离排队与服务时延，加入 deadline 拒绝与租户公平性。

图：按 L = lambda x W，无界队列会把过载变成内存增长与延迟爆炸。

![Little 定律与无界队列的失败](../../docs/diagrams/mermaid/38-backpressure-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Littles Law: L = lambda * W"] --> B["In-flight work grows with arrival rate"]
    C["Unbounded queue"] --> D["Memory growth"]
    C --> E["Latency explosion"]
    D --> F["Bounded admission + fixed workers"]
    E --> F
    F --> G["Explicit rejection, cancellation"]
```
</details>

## 5. 验收与阅读

交付：测试通过、一个新增反例、一份设计决策记录（假设、复杂度、失败模式、生产缺口及验证指标）。阅读一手资料并记录版本。

- https://docs.python.org/3/library/asyncio-queue.html

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

有界队列限等待，满时生产者减速/阻塞/拒。Backpressure 保护内存下游。吞吐为处理工作，延迟含排队；有界不消灭过载只显式处理。

### 先预测，再看答案

**问题：** 队列3、Worker 停滞，来5，活跃不计队列，可等多少？

<details><summary>完整参考解析</summary>

3，2按策略阻塞或拒；若阻塞生产者自身无限保请求，内存仍增。入口、队列、活跃均有界并传播取消。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
import asyncio
async def process(items,fn,workers=3,capacity=2):
    if workers<1 or capacity<1: raise ValueError('bounds')
    q=asyncio.Queue(capacity); out={}; sentinel=object()
    async def produce():
        for i,item in enumerate(items): await q.put((i,item))
        for _ in range(workers): await q.put(sentinel)
    async def work():
        while True:
            job=await q.get()
            if job is sentinel: return
            i,item=job; out[i]=await fn(item)
    tasks=[asyncio.create_task(produce()),*[asyncio.create_task(work()) for _ in range(workers)]]
    try: await asyncio.gather(*tasks)
    finally:
        for t in tasks:
            if not t.done(): t.cancel()
        await asyncio.gather(*tasks,return_exceptions=True)
    return [out[i] for i in sorted(out)]
```

</details>

```bash
python scripts/check.py 38-backpressure
python scripts/check.py 38-backpressure --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

模拟尖峰慢消费，比无界、阻塞、拒、Deadline 卸载。报队列峰、对象、Goodput、拒、p95 等待；取消队列不执行，关停明确排空或标剩余。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
