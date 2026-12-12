# 03. Async I/O、有界并发与故障恢复

[English](README.md) · [课程首页](../../README.zh-CN.md) · [上一课](../02-http-pagination/README.zh-CN.md) · [下一课](../04-llm-foundations/README.zh-CN.md)

**基础篇 · 建议 90–120 分钟 · Python 3.11+**

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/03-async-resilience/notebook.ipynb)

> 一个检索 Agent 需要调用十个彼此独立的 API。每个 API 等待 200 毫秒。如何减少等待时间，同时不把远端服务压垮？

| 学习目标 | 本课产出 |
|---|---|
| 理解协程、事件循环与 await | 运行第一个异步程序 |
| 理解并发数、队列与反压 | 实现有界并发客户端 |
| 理解超时、取消与未知副作用 | 编写失败测试 |
| 区分计算复杂度和服务延迟 | 设计延迟与负载实验 |

**快速导航：** [直觉](#intuition) · [异步原理](#async) · [并发预算](#capacity) · [代码](#implementation) · [故障恢复](#failure) · [习题](#practice) · [进阶](#advanced)

---

<a name="intuition"></a>
## 1. 程序为什么会花时间等待？

想象你依次查询用户的订单、物流、退货政策。每次请求都要经过网络。

即使 CPU 只用了很少时间构造请求和解析响应，线程也可能等待服务器数百毫秒。这段时间不是大量计算，而是在等 I/O。

### 1.1 串行与并发的时间线

假设有 6 个独立任务，每个都等待 200ms，并且没有额外开销。

| 执行方式 | 0–200ms | 200–400ms | 400–600ms | 预计总耗时 |
|---|---|---|---|---|
| 串行 | A | B | C | 1200ms（还需 D、E、F） |
| 并发 2 | A、B | C、D | E、F | 600ms |
| 并发 6 | A–F | 完成 | 完成 | 200ms |

当任务主要在等待 I/O 时，重叠等待可能比串行执行更快。但无限并发会增加远端压力和本地资源占用。

**并发（concurrency）** 表示多个任务在相近的时间段内推进。**并行（parallelism）** 表示实际同时执行计算。单线程事件循环也能实现 I/O 并发，却不自动提供 CPU 并行。

<a name="async"></a>
## 2. 从普通函数到协程

### 2.1 同步函数

```python
def double(x):
    return x * 2

print(double(3))  # 6
```

调用普通函数通常直接执行其函数体并返回值。

### 2.2 异步函数

```python
async def double(x):
    return x * 2

coro = double(3)
# coro 是协程对象，不是整数 6
coro.close()
```

调用 async def 函数得到协程对象。要真正运行它，需要 await 或由事件循环调度。

```python
import asyncio

async def fetch(x):
    await asyncio.sleep(0.1)
    return x * 2

async def main():
    result = await asyncio.gather(fetch(1), fetch(2), fetch(3))
    print(result)

asyncio.run(main())
```

asyncio.run 创建并管理事件循环；gather 让多个 awaitable 一起推进，并按传入顺序收集结果。

### 2.3 await 为什么有用？

await 可能使当前协程暂停，将执行机会交给其他任务。等 I/O 就绪后，事件循环恢复对应协程。

注意 await 不是必然发生切换。如果等待对象已经完成，就可能立即继续。

| 操作 | 事件循环中的行为 |
|---|---|
| await asyncio.sleep(1) | 暂停当前协程，其他任务可运行 |
| time.sleep(1) | 阻塞当前线程，可能堵住整个事件循环 |
| 长时间 Python CPU 循环 | 持续占据线程，其他协程难以推进 |

对于阻塞 I/O，可以考虑 asyncio.to_thread。对于大量 CPU 计算，则需要根据实际工作负载选择进程、原生算子或其他并行机制。

<a name="capacity"></a>
## 3. 并发数不是越大越好

### 3.1 Semaphore：限制同时进行的操作

信号量（semaphore）管理有限的许可。若 limit=3，同时最多三项操作持有许可。第四项必须等待释放。

![异步请求、信号量、超时与终止](../../docs/diagrams/localized/03-async-resilience.zh-CN.svg)

**图 3.1.** 信号量约束活跃请求；超时后本地任务取消并不意味着远端效果被撤销。

### 3.2 先建立数学直觉

设有 n 个耗时均为 t 的独立请求，并发数上限 c。忽略调度、排队、网络争用等开销，理想完成时间为：

$$T_{ideal}=\left\lceil\frac{n}{c}\right\rceil t$$

n=10、t=0.2 秒、c=3 时，需要 4 批，因此理想耗时 0.8 秒。

| c | 理想批数 | 理想耗时 |
|---:|---:|---:|
| 1 | 10 | 2.0s |
| 2 | 5 | 1.0s |
| 3 | 4 | 0.8s |
| 5 | 2 | 0.4s |
| 10 | 1 | 0.2s |

真实请求耗时不同，调度也不必按批次整齐结束。这个公式只用于建立直觉，不能当作线上吞吐实测。

### 3.3 为什么还需要反压？

一次创建一百万个 Task，再让它们排队等待信号量，活跃请求虽少，Task 对象仍占据内存。

![活跃 I/O 限制与有界准入队列](../../docs/diagrams/localized/03-async-resilience-3.zh-CN.svg)

**图 3.2.** Semaphore 只限制持有许可的任务；Queue(maxsize) 和固定 worker 能进一步控制等待中的工作。

当消费者来不及处理时，生产者需要减速或拒绝额外负载，这就是反压（backpressure）。

<a name="implementation"></a>
## 4. 实现有界并发 fetch_all

### 4.1 定义契约

**输入：** items、异步 fetch 函数、并发 limit、单次操作 timeout。

**输出：** 与输入顺序一致的结果列表。

**失败：** 非法参数报错；任一操作异常或超时，清理尚未结束的任务并传播失败。

### 4.2 完整参考实现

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

这就是本仓库的 [solution.py](solution.py)。

### 4.3 三个关键部件

**Semaphore。** async with sem 在进入时获取许可，退出时释放。异常也会触发退出。

**wait_for。** 在持有许可之后，给 fetch 设置单次等待超时。它不包含等待信号量的时间，因此不是整个任务的全局 deadline。

**gather。** 返回列表按传入 Task 的顺序排列，而不是按实际完成顺序排列。若一个任务失败，gather 默认传播异常，但不会保证自动取消其他任务。

### 4.4 finally 为什么重要？

finally 块在正常退出或异常退出时执行。它取消仍未结束的任务，然后再等待这些任务完成取消或清理。

![一次 fetch_all 的执行和清理轨迹](../../docs/diagrams/localized/03-async-resilience-2.zh-CN.svg)

**图 3.3.** 许可、执行、结果收集与异常清理属于不同阶段。

如果下游协程不配合取消，清理可能继续消耗时间。wait_for 在某些情况下会等待取消完成，真实等待时间可能超过配置的 timeout。

> [!IMPORTANT]
> 取消 Python Task 只是本地控制流，不是远端事务回滚。若工具已经修改订单状态，本地 TimeoutError 不能证明远端未执行。

<a name="failure"></a>
## 5. 故障恢复：何时重试，何时停止？

### 5.1 分类错误

| 错误 | 典型恢复策略 |
|---|---|
| 参数非法 | 直接失败，修正输入 |
| 401/403 | 处理认证或授权，不能盲重试 |
| 瞬态网络故障 | 按预算重试安全操作 |
| 429 | 尊重服务端退避提示及限额 |
| 写请求超时 | 查询操作状态、对账或人工处理 |

### 5.2 超时与 Deadline

若请求本身超时为 1 秒，信号量排队却花了 10 秒，用户仍可能等待 11 秒。

因此真实系统需要一个绝对截止时刻：

$$remaining = deadline - now$$

每个阶段在操作之前重新计算剩余预算。等待信号量、退避和实际 I/O 都消耗同一预算。

### 5.3 重试可能放大负载

假设每次独立尝试失败概率为 p，最多允许 R 次额外重试。总尝试次数的期望为：

$$E[N]=1+p+p^2+\cdots+p^R$$

例如 p=0.5、R=2：

E[N]=1+0.5+0.25=1.75。

这个公式假设独立且固定失败概率。真实服务过载时，失败相关、重试增加负载，独立假设往往不成立。

<a name="practice"></a>
## 6. 习题与详细答案

先完成 [exercise.py](exercise.py)，然后运行：

```bash
python scripts/check.py 03-async-resilience --exercise
python scripts/check.py 03-async-resilience
```

### 练习 1 · 手算并发耗时

12 个等长 I/O 请求，每个 150ms，并发上限 5，理想耗时是多少？

<details>
<summary>展开答案</summary>

ceil(12/5)=3 批，理想耗时 450ms。最后一批只有两个请求。实际结果还受调度、连接池、网络竞争及任务长度影响。

</details>

### 练习 2 · 为什么结果不是完成顺序？

A 用时 300ms，B 用时 50ms。gather(A,B) 返回什么顺序？

<details>
<summary>展开答案</summary>

仍是 [A 的结果, B 的结果]。如果需要尽快处理已完成的任务，可以用 asyncio.as_completed，但必须另外维护结果与输入 ID 的对应关系。

</details>

### 练习 3 · 测量最大活跃并发数

构造 fake fetch，证明 limit=2 时最多有两个活跃调用。

<details>
<summary>展开可运行参考代码</summary>

```python
import asyncio
from solution import fetch_all

async def check():
    active = peak = 0

    async def fetch(x):
        nonlocal active, peak
        active += 1
        peak = max(peak, active)
        try:
            await asyncio.sleep(0.01)
            return x * 2
        finally:
            active -= 1

    assert await fetch_all(range(8), fetch, limit=2) == list(range(0, 16, 2))
    assert peak == 2
    assert active == 0

asyncio.run(check())
```

在本课程目录运行。finally 确保取消时也会减少计数。仓库已有类似测试；本片段额外检查清理后的 active 值。

</details>

### 练习 4 · 识别未知副作用

发起退款请求，远端已经提交事务，但响应在网络中丢失。客户端 timeout 后是否能直接重试？

<details>
<summary>展开答案</summary>

不能仅凭超时决定重试。应复用绑定同一逻辑操作的幂等键，或查询权威操作状态。若服务不支持去重和查询，应返回 UNKNOWN_EFFECT 并对账。信号量和本地取消无法保障外部恰好一次。

</details>

<a name="advanced"></a>
## 7. 进阶：固定 worker 与有界队列

### 7.1 把一百万个 Task 变成固定数量的 worker

生产者不断生成工作，将它们放入有界队列。队列满时，await queue.put 等待空位。消费者每完成一项再领取下一项。

### 7.2 研究练习与参考实现

实现 bounded_map：保留输入顺序，同时限制等待中的工作数量。

<details>
<summary>展开完整参考代码</summary>

```python
import asyncio

async def bounded_map(items, fetch, limit=3, queue_size=6):
    if limit < 1 or queue_size < 1:
        raise ValueError("invalid limits")
    queue = asyncio.Queue(maxsize=queue_size)
    result = []

    async def producer():
        for i, item in enumerate(items):
            result.append(None)
            await queue.put((i, item))
        for _ in range(limit):
            await queue.put(None)

    async def worker():
        while True:
            job = await queue.get()
            try:
                if job is None:
                    return
                i, item = job
                result[i] = await fetch(item)
            finally:
                queue.task_done()

    async with asyncio.TaskGroup() as group:
        group.create_task(producer())
        for _ in range(limit):
            group.create_task(worker())
    return result
```

TaskGroup 在子任务失败时会取消其余子任务并传播异常。这个版本只有固定数量的 worker 与一个 producer，但仍保留完整输出列表，内存并非与输入数量完全无关。它没有单次 timeout 或共享 deadline，属于扩展教学示例；尚未纳入自动化测试。

</details>

### 7.3 如何设计公平的性能实验？

| 控制变量 | 比较内容 |
|---|---|
| 固定任务长度、输入和种子 | 串行、无界、Semaphore、固定 worker |
| 固定服务限额 | 活跃请求数和排队长度 |
| 注入慢请求与异常 | p50/p95、超时、取消清理 |
| 大规模输入 | Task 数、队列峰值、内存 |

若使用 asyncio.sleep 模拟网络延迟，报告为本地模拟结果，不声称是生产服务性能。

### 本章验收

- [ ] 我能区分并发、并行与阻塞 I/O。
- [ ] 我能解释 Semaphore 与有界队列的区别。
- [ ] 我理解 gather 的结果顺序和失败语义。
- [ ] 我能说明单次 timeout 和共享 deadline 的不同。
- [ ] 我已运行实验并新增至少一个取消或超时测试。

**延伸阅读：** [进阶研读](DEEP_DIVE.zh-CN.md) · [Python asyncio Tasks](https://docs.python.org/3/library/asyncio-task.html) · [同步原语](https://docs.python.org/3/library/asyncio-sync.html) · [基础 HTTP 笔记](../../docs/foundations/02-http.zh-CN.md)

[下一课 → LLM、Token 与结构化输出](../04-llm-foundations/README.zh-CN.md)
