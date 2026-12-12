# HTTP、API、数据库与异步基础

[English](02-http.md) · [基础导航](README.zh-CN.md)

## 本讲义分篇

- [第 1 部分：这是什么，为什么重要; 请求与响应; Offset 分页与游标分页](02-http.zh-CN.md)
- [第 2 部分：重试与截止时间; 异步与并发](02-http-part-2.zh-CN.md)
- [第 3 部分：数据库基础; 常见故障模式; 实践](02-http-part-3.zh-CN.md)

本文配合第 2–3 课。假设你会写基础 Python，但不假设你调用过 Web API 或写过并发代码。内容对应 [第 02 课](../../lessons/02-http-pagination/README.md)、[第 03 课](../../lessons/03-async-resilience/README.md) 和 [第 20 课](../../lessons/20-retry/README.md)；幂等与租户隔离部分会在 [第 28 课](../../lessons/28-outbox/README.md) 和 [第 30 课](../../lessons/30-tenant-isolation/README.md) 再次出现。

对这些前置知识不熟？先读配套页面 [HTTP 基础](../basics/http-basics.zh-CN.md)，它用大白话加小例子讲清请求、URL 和状态码，再回到本文。

## 这是什么，为什么重要

Agent 几乎什么都不能独自完成。它通过 HTTP 请求读取世界——调模型 API、调工具服务器、查数据库——而每一次调用都可能很慢、可能中途失败，也可能在服务端成功了、客户端却没收到消息。本文讲的是如何让这些调用表现得体：取完整列表时不漏、不重复；重试失败时不把一次失败变成一百次；写操作超时时，知道它到底发生没发生。

为什么重要：这里的故障模式都是悄无声息的。分页 bug 不会抛异常——它悄悄返回 97 条记录（共 100 条），agent 就按错的 97 条做总结。重试风暴看起来也不像你的 bug——看起来像是服务商挂了，因为正是你的重试把它打挂的。而超时后重试的写操作，直到客户被重复扣费之前看起来完全不像 bug。本文里的数字就是重点：如果你能算出一次重试计划要花多久、一个并发限制实际允许多少请求、一次 offset 分页能跳过多少记录，你就能在故障发生前推理它们，而不是事后调试。

## 请求与响应

HTTP 请求由方法、目标 URL、请求头和可选的请求体组成。响应有状态码、响应头和可选的响应体。TLS 保护传输；它不决定某个用户能不能读另一个用户的订单。认证确认身份；授权决定允许的操作。Bearer token 属于 Authorization 请求头，绝不能进源代码或日志。

```http
GET /orders?limit=2 HTTP/1.1
Host: example.invalid
Accept: application/json
```

这个虚构端点可能返回 `{"items":[{"id":"A100"}],"next_cursor":"opaque-7"}`。续传 token 由服务端选择，客户端原样发回。

### 方法、幂等与状态码

方法表明意图。`GET` 读取且不得改变服务端状态；`POST` 通常创建；`PUT` 通常替换已知 URL 上的资源；`DELETE` 删除。幂等是*效果*的属性，不是响应的属性：重复执行幂等请求后，服务端状态与只执行一次相同，哪怕第二次响应不同（时间戳、“已创建”标志）。按约定 `GET`、`PUT`、`DELETE` 是幂等的；`POST` 不是，所以 `POST /refunds` 需要幂等键——正是这个键让一个非幂等方法可以安全重试。

状态码按类别划分：2xx 成功（200 OK、201 Created、204 No Content）、3xx 重定向、4xx 客户端错误（400 请求错误、401 未认证、403 禁止、404 未找到、429 限流）、5xx 服务端错误（500 内部错误、502/503/504 网关与可用性故障）。类别决定重试策略：永远不要重试 400 或 403——请求本身错了，再试还是错；429 只在等完 `Retry-After` 延迟后重试；5xx 或网络错误用退避重试。401 是“我不知道你是谁”，403 是“我知道你是谁，答案是不行”——用同一凭证重试 403 毫无意义，而把它放进重试循环是账号被锁的常见方式。

![状态码类别决定重试策略：400/403 绝不重试，429 只在 Retry-After 之后重试，5xx 用退避重试。](../diagrams/mermaid/foundations-02-http-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["Request: method + URL<br/>+ headers + body"] --> B["Response: status<br/>+ headers + body"]
    B --> C{"Status class?"}
    C -- "2xx success" --> D["200 OK, 201 Created<br/>204 No Content"]
    C -- "4xx client error" --> E["400 / 403: never retry<br/>the request itself is wrong"]
    C -- "429 rate-limited" --> F["Retry only after<br/>the Retry-After delay"]
    C -- "5xx server error" --> G["Retry with<br/>exponential backoff"]
    E --> H["401 = identity unknown<br/>403 = known, answer is no<br/>retrying 403 can lock the account"]
```
</details>

*图 1：状态码类别决定重试策略：400/403 绝不重试，429 只在 Retry-After 之后重试，5xx 用退避重试。*

### 承载契约的请求头

三个请求头承担大部分协调工作。`Authorization: Bearer <token>` 承载身份；`Idempotency-Key: <uuid>` 让写操作可安全重试；`Retry-After: 120` 精确告诉被限流的客户端要等多久，无视它的客户端等于选择再被限流一次。另外两个对 agent 很重要：`Content-Type: application/json` 说明如何解析请求体；客户端生成并发送的 `request-id` 让双方能在日志里关联同一次逻辑调用。记 request ID，绝不记 token。

## Offset 分页与游标分页

Offset：`GET /orders?offset=20&limit=10`。实现简单，但翻页之间插入或删除数据会让记录移位。游标：`GET /orders?cursor=opaque-7&limit=10`。它可以表示一个稳定的排序位置或快照；保证取决于 API。游标不一定是数字 ID。带 next 游标的空页不一定是终点。

| 故障 | 客户端应有的行为 |
|---|---|
| 缺失 next 游标 | 若契约规定缺失即结束，则停止 |
| 重复游标 | 显式失败，而不是循环 |
| 游标永不结束 | 按页数/时间预算停止 |
| 429 限流 | 支持时遵守 Retry-After；限制重试次数 |
| 游标过期 | 按 API 契约重启或上报错误 |
| 重复记录 | 需要时按稳定 ID 去重，并记录这个选择 |

### 算例：offset 漂移的代价

取 100 个订单，每页 10 条。读完第 2 页（已读 1–20 号）后，3 个新订单插到列表最前面。下一条请求 `offset=20` 返回的其实是原来排在 18–27 位的条目：18、19、20 号被读了第二遍。客户端最终仍拿到全部 100 条，但其中 3 条重复——如果客户端在累加订单金额，就有 3 笔被重复计算。再看反面：不是插入，而是翻第 3 页之前从最前面删掉 3 个订单。`offset=20` 返回的变成原来排在 24–33 位的条目，于是 21、22、23 号永远不会被返回。客户端以为自己拿到了 97 个订单（共 100 个），全程没有任何错误。这就是要记住的不对称性：插入导致重复，删除导致悄悄遗漏，只有删除会丢数据。固定在稳定排序键上的游标（例如“创建时间早于 T 的所有记录，按 ID 排序”）不会漂移，因为位置由数据本身定义，而不是由一个会在底下移位的计数定义。

收集器的防御手段既便宜又机械：维护一个 ID 的 `seen` 集合并统计重复数；维护一个游标的 `visited` 集合，重复即硬失败而非警告；限制总页数（100 条、每页 10 条，诚实页数是 10，50 页的预算给空页留了余地，同时仍能 bound 住失控循环）；限制总耗时。[第 02 课](../../lessons/02-http-pagination/README.md) 会练习这四项。
![100 个订单上的 offset 漂移：插入让 18–20 号重复，删除让 21–23 号悄悄丢失，客户端只看到 97/100 且无任何错误。](../diagrams/mermaid/foundations-02-http-2.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["100 orders, 10 per page<br/>pages 1-2 read: items 1-20"] --> B["3 new orders inserted<br/>at the top"]
    B --> C["offset=20 now returns<br/>old positions 18-27"]
    C --> D["Items 18, 19, 20 read twice<br/>order totals double-counted"]
    A --> E["3 orders deleted<br/>from the top"]
    E --> F["offset=20 now returns<br/>old positions 24-33"]
    F --> G["Items 21, 22, 23 never returned<br/>client believes it has 97 of 100<br/>no error anywhere"]
    D --> H["Inserts cause duplicates<br/>Deletes cause silent omissions<br/>only deletes lose data"]
    G --> H
```
</details>

*图 2：100 个订单上的 offset 漂移：插入让 18–20 号重复，删除让 21–23 号悄悄丢失，客户端只看到 97/100 且无任何错误。*


```python
def collect_pages(fetch, first_cursor=None, max_pages=50):
    seen, visited, out = set(), set(), []
    cursor = first_cursor
    for _ in range(max_pages):
        page = fetch(cursor)
        if page["cursor"] in visited:
            raise ValueError(f"cursor repeated: {page['cursor']!r}")
        visited.add(page["cursor"])
        for item in page["items"]:
            if item["id"] not in seen:
                seen.add(item["id"])
                out.append(item)
        cursor = page.get("next_cursor")
        if cursor is None:
            return out
    raise TimeoutError(f"pagination exceeded {max_pages} pages")
```
![收集器的四道防线：ID 的 seen 集合、游标的 visited 集合、50 页预算和时间上限。](../diagrams/mermaid/foundations-02-http-3.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["collect_pages(fetch, max_pages=50)"] --> B{"Cursor in visited set?"}
    B -- Yes --> C["Fail loudly<br/>ValueError: cursor repeated"]
    B -- No --> D["Add cursor to visited"]
    D --> E["For each item:<br/>id in seen set?"]
    E -- Yes --> F["Skip the duplicate"]
    E -- No --> G["Add id to seen, append item"]
    F --> H{"next_cursor is None?"}
    G --> H
    H -- Yes --> I["Return all items"]
    H -- No --> J{"Pages used up?"}
    J -- Yes --> K["TimeoutError:<br/>pagination exceeded 50 pages"]
    J -- No --> B
```
</details>

*图 3：收集器的四道防线：ID 的 seen 集合、游标的 visited 集合、50 页预算和时间上限。*


---

[基础导航](README.zh-CN.md) · [下一部分：第 2 部分](02-http-part-2.zh-CN.md) →
