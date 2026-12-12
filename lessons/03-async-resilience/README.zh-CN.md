# 异步 I/O、超时与并发

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/03-async-resilience/notebook.ipynb)

[English](README.md) · [课程主页](../../README.zh-CN.md)

## 1. 原理与基础知识

并发是交错推进任务，并行是同时执行。asyncio 协程主动让出事件循环，阻塞 I/O 会拖慢其他协程。信号量限制活跃请求数，但不限制排队任务数；超时并不证明远端写入失败。

图：并发请求经信号量限流并带超时——慢请求会被取消，不会无限挂起。

![异步 I/O、超时与并发 — 图表](../../docs/diagrams/localized/03-async-resilience.zh-CN.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Requests"] --> B["Semaphore"]
    B --> C["Run up to N"]
    C --> D["Timeout?"]
    D -->|"no"| E["Collect result"]
    D -->|"yes"| F["Cancel task"]
    F --> G["Reconcile before retry"]
    E --> H["Ordered results"]
```
</details>

## 2. 工程案例与运行机制

并发检索多个独立文档，使用 semaphore 限制并发，并保持输入顺序。慢请求超时后取消其他未完成任务。

图：每次调用先拿信号量，最多 3 个同时跑，结果按输入顺序返回，慢调用会被 wait_for 取消。

![fetch_all：信号量与超时 — 图表](../../docs/diagrams/localized/03-async-resilience-2.zh-CN.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
sequenceDiagram
    participant C as Caller
    participant S as Semaphore limit 3
    participant F as fetch
    C->>S: acquire per call
    S->>F: run up to 3 at once
    F-->>C: results in input order
    Note over C,F: wait_for timeout 1s cancels a slow call
    C->>C: reconcile before retrying a write
```
</details>

## 3. 动手实验

实现 fetch_all(items, fetch, limit=3, timeout=1)，保持输入顺序，限制活跃请求数，每次调用有超时，非正限制抛 ValueError。

先阅读 [exercise.py](exercise.py) 与 [test_lab.py](test_lab.py)，写下输入、输出、不变量和错误路径，再实现练习。不要先复制答案。

```bash
python scripts/check.py 03-async-resilience --exercise
```

完成后对照 [solution.py](solution.py)，解释每个分支存在的原因。

## 4. 进阶作业

用有界队列与固定 worker 处理百万条任务；加入全局 deadline、重试抖动和取消传播。

## 5. 验收与面试

- 给出正常、边界、失败各一个例子并新增测试。
- 解释这个实现的时间与空间复杂度、适用范围与生产缺口。
- 写一份简短设计决策记录：方案、替代方案、代价、监控指标。

图：一次 spawn 全部 n 个任务会让内存随 n 增长并冲垮远端配额；信号量限定在途 I/O，其余排队等待。

![无界并发 vs 有界并发 — 图表](../../docs/diagrams/localized/03-async-resilience-3.zh-CN.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Unbounded: spawn all n tasks"] --> B["Memory grows with n"]
    A --> C["Remote quota blown"]
    D["Bounded: semaphore limit 3"] --> E["At most 3 active calls"]
    D --> F["Rest wait in queue"]
    D --> G["Backpressure, not pile-up"]
    H["Rule"] --> I["Bound active I/O, not just tasks"]
```
</details>

## 6. 延伸学习


- [asyncio tasks](https://docs.python.org/3/library/asyncio-task.html)
- [Synchronization primitives](https://docs.python.org/3/library/asyncio-sync.html)

## 运行

两种运行方式：在仓库根目录用 `python scripts/check.py 03-async-resilience` 本地运行，或点击顶部的 **Open in Colab** 徽章直接在浏览器里运行交互式笔记本，无需配置。笔记本对比串行与并发的总延迟，并画出随时间变化的在途请求数。

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

并发重叠等待，Parallelism 同时做 CPU 工作。异步在 await 让出执行，慢网络调用无需阻塞另一个。无界 gather 产生过多排队请求与对象；Semaphore 限活跃而非必然限创建任务数。取消需传播子任务和清理资源，远端副作用可能继续。

### 先预测，再看答案

**问题：** 四个独立请求各100ms，最多两活跃调用。理想最短耗时多少？实测为何可能更大？

<details><summary>完整参考解析</summary>

两波共200ms，假设等时长无开销。调度、排队、连接限制及尾延迟可增加。Semaphore 单独仍可有许多等待任务；用有界队列和固定 Worker 限积压。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
import asyncio

async def fetch_all(items, fetch, limit=3, timeout=1):
    if limit < 1 or timeout <= 0:
        raise ValueError("invalid limits")
    sem = asyncio.Semaphore(limit)
    async def one(item):
        async with sem:
            return await asyncio.wait_for(fetch(item), timeout)
    tasks = [asyncio.create_task(one(item)) for item in items]
    try:
        return await asyncio.gather(*tasks)
    finally:
        for task in tasks:
            if not task.done(): task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
```

</details>

```bash
python scripts/check.py 03-async-resilience
python scripts/check.py 03-async-resilience --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

同合成延迟和假并发计数比较串行、无界、有界。断言活跃峰≤上限，已接收任务均完成或取消，无 Worker 残留。测排队、服务、超时和拒绝，不从 sleep 推 CPU 加速。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
