# HTTP、API、数据库与异步基础（第 2 部分，共 3 部分）

[English](02-http-part-2.md)

第 2 部分，共 3 部分。[← 第 1 部分](02-http.zh-CN.md) · [基础导航](README.zh-CN.md)

## 重试与截止时间

只重试瞬时故障，不是所有异常。请求超时只是本地观察；服务端可能已经完成了写操作。安全重试写操作需要服务端去重契约或对账。带抖动的指数退避能减少同步重试风暴。限制尝试次数与总耗时。

```python
# 仅作延迟计划示例，不是完整的 HTTP 客户端。
import random
rng = random.Random(42)
delays = [rng.uniform(0, min(8, 0.25 * 2**i)) for i in range(5)]
```

### 算例：一次重试计划实际要等多久

上面那段是全抖动指数退避：第 `i` 次尝试等待 0 到 `min(8, 0.25 × 2^i)` 秒之间的均匀随机值。上限依次是 0.25、0.5、1、2、4 秒，5 次重试的最坏等待总和是 7.75 秒；种子为 42 时实际抽到的值是 0.16、0.01、0.28、0.45、2.95 秒，总计 3.84 秒。由此得出两个数字。第一，*最坏情况*比平均值更重要：每次请求超时 2 秒，5 次尝试最多花 5 × 2 秒请求时间加 7.75 秒退避，端到端约 17.75 秒——没有总截止时间的重试策略能把一个 2 秒的操作变成 18 秒，而截止时间正是 bound 住它的东西。第二，抖动让平均情况可以承受：如果 100 个客户端都在 0.25、0.5、1、2、4 秒整点重试，它们的重试会以 5 波、每波 100 请求的同步波形到达；全抖动后同样的 500 次重试分散在同一窗口内，恢复中的服务端峰值负载大约降低波次数的倍数。[第 20 课](../../lessons/20-retry/README.md) 会练习调这些数字。

![重试计划：退避上限 0.25/0.5/1/2/4 秒共 7.75 秒，5 次 2 秒尝试端到端可达 17.75 秒。](../diagrams/mermaid/foundations-02-http-part-2-2.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["Attempt 1, timeout 2 s"] --> B["Backoff cap 0.25 s<br/>seed 42 drew 0.16 s"]
    B --> C["Attempt 2, timeout 2 s"] --> D["Backoff cap 0.5 s<br/>drew 0.01 s"]
    D --> E["Attempt 3, timeout 2 s"] --> F["Backoff cap 1 s<br/>drew 0.28 s"]
    F --> G["Attempt 4, timeout 2 s"] --> H["Backoff cap 2 s<br/>drew 0.45 s"]
    H --> I["Attempt 5, timeout 2 s"] --> J["Backoff cap 4 s<br/>drew 2.95 s"]
    J --> K["Worst case: 5 x 2 s + 7.75 s<br/>= 17.75 s end to end<br/>actual draws total 3.84 s"]
    K --> L["A retry policy without<br/>an overall deadline turns<br/>a 2 s operation into 18 s"]
```
</details>

*图 2：重试计划：退避上限 0.25/0.5/1/2/4 秒共 7.75 秒，5 次 2 秒尝试端到端可达 17.75 秒。*

### 超时没有告诉你发生了什么

超时不是失败——它是信息的缺失。考虑 `POST /refunds`，超时 2 秒。请求在 t = 0.1 秒到达服务端，退款在 t = 0.5 秒写入，响应在回程丢了；t = 2 秒时客户端看到超时，一无所知。盲目重试会产生第二笔退款；不重试则用户不知道退款到底有没有发生。事后只有三条出路，其中只有一条是事前可用的：

1. **幂等键（事前）：** 第一次尝试就带上 `Idempotency-Key: <uuid>`，重试时复用同一个键。服务端把键与结果一起存下来，重复请求返回存好的结果。这是标准答案；[第 28 课](../../lessons/28-outbox/README.md) 展示服务端模式。
2. **对账（事后）：** 按客户端生成的引用查询退款状态，按服务端实际发生的情况行动。
3. **接受不确定性（绝不能用于钱）：** 把结果记为未知，交给人处理。对日志行可以，对扣费不行。

规则：结果未知的写操作，没有键绝不能重试，也绝不能报告为失败。它是*未知*。

```python
import uuid

def refund(client, order_id, amount_cents):
    key = str(uuid.uuid4())  # 每个逻辑退款一个键，重试时复用
    return client.post("/refunds",
                       json={"order_id": order_id, "amount_cents": amount_cents},
                       headers={"Idempotency-Key": key})
```

## 异步与并发

协程在 await 点挂起。信号量限制在途请求数；有界队列限制待处理工作量。`asyncio.gather` 按输入顺序返回结果，而非完成顺序。用单调时钟计量耗时。超时应包含端到端预算，而不只是各自独立的请求上限。服务允许 10 QPS 时，只靠并发限制并不能保证 QPS。

示例：10 个独立请求各耗时 100 毫秒。顺序延迟约 1000 毫秒；并发 5 时分两波，约 200 毫秒，忽略调度、排队与服务商限制。这些是示意计算，不是实测值。

![一次请求的生命周期——成功、可重试失败，以及超时分支：超时必须对账，而不是重试。](../diagrams/mermaid/foundations-02-http-part-2.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["Start request"] --> B["Send HTTP request"]
    B --> C{"Response received?"}
    C -- "Yes, 2xx" --> D["Return result"]
    C -- "Yes, 429 / 5xx" --> E{"Retries left and\nwithin deadline?"}
    E -- Yes --> F["Wait backoff + jitter"]
    F --> B
    E -- No --> G["Fail with last status"]
    C -- "Timeout" --> H["Outcome unknown:\ndo NOT retry blindly"]
    H --> I["Reconcile by idempotency key\nor reference lookup"]
```
</details>

*图 1：一次请求的生命周期——成功、可重试失败，以及超时分支：超时必须对账，而不是重试。*

### 算例：Little's Law，以及信号量真正限制的是什么

Little's Law 说，平均在途请求数等于到达速率 × 平均延迟：L = λW。服务允许每秒 10 请求、每次请求耗时 0.2 秒时，系统平均持有 10 × 0.2 = 2 个在途请求。100 QPS、延迟 0.5 秒时是 50 个在途——信号量为 10 会把你限流到 10 / 0.5 = 20 QPS，远低于配额；信号量为 50 刚好够。信号量限制的是*并发*，不是*速率*：信号量为 5、延迟 200 毫秒时，最大吞吐是 5 / 0.2 = 每秒 25 请求，无论服务商允许多高；延迟 20 毫秒时同一信号量允许 250 QPS，轻松冲破 10 QPS 的限制十倍还多。所以并发限制和速率限制是两种不同的工具：信号量保护你自己的资源（socket、内存），令牌桶或固定的请求间隔执行服务商的 QPS。两者都要用，选之前先算数字。[第 03 课](../../lessons/03-async-resilience/README.md) 练习的是测量真实在途数，而不是假设它。

![信号量限制并发数，不限制速率：信号量 5、延迟 20 毫秒时可达 250 QPS，远超 10 QPS 的限额。](../diagrams/mermaid/foundations-02-http-part-2-3.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["Service allows 10 QPS"] --> B["Semaphore = 5, latency 200 ms<br/>max throughput 5 / 0.2 = 25 QPS"]
    A --> C["Semaphore = 5, latency 20 ms<br/>max throughput 5 / 0.02 = 250 QPS"]
    C --> D["250 QPS blows past the<br/>10 QPS limit 25x over"]
    B --> E["Semaphore bounds concurrency,<br/>not rate"]
    E --> F["Token bucket or fixed delay<br/>enforces the provider QPS<br/>e.g. 1 request per 100 ms"]
    F --> G["Use both: semaphore protects<br/>your sockets, bucket protects<br/>the provider"]
    A --> H["Little's Law: L = rate x latency<br/>10 QPS x 0.2 s = 2 in flight<br/>100 QPS x 0.5 s = 50 in flight"]
```
</details>

*图 3：信号量限制并发数，不限制速率：信号量 5、延迟 20 毫秒时可达 250 QPS，远超 10 QPS 的限额。*

```python
import asyncio, time

async def fetch_all(urls, limit=5):
    sem = asyncio.Semaphore(limit)
    async def one(url):
        async with sem:
            await asyncio.sleep(0.1)  # 代替真实请求
            return url
    start = time.monotonic()
    results = await asyncio.gather(*(one(u) for u in urls))
    elapsed = time.monotonic() - start
    return results, elapsed

# 10 个请求，各 100 毫秒，并发 5 -> 约 0.2 秒，不是约 1.0 秒。
```

两个实践中会咬人的 `asyncio` 细节：`asyncio.gather` 按*输入*顺序返回结果，所以第一个请求再慢也不会拖住其他请求，但结果列表仍与输入列表对齐——想按完成顺序处理结果时用 `asyncio.as_completed`；超时必须用 `time.monotonic()` 计量，因为墙钟会往回跳（NTP 校正、夏令时），用 `time.time()` 算的截止时间可能永远等下去或瞬间过期。

---

← [上一部分：第 1 部分](02-http.zh-CN.md) · [基础导航](README.zh-CN.md) · [下一部分：第 3 部分](02-http-part-3.zh-CN.md) →
