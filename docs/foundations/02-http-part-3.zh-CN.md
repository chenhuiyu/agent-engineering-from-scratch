# HTTP、API、数据库与异步基础（第 3 部分，共 3 部分）

[English](02-http-part-3.md)

第 3 部分，共 3 部分。[← 第 2 部分](02-http-part-2.zh-CN.md) · [基础导航](README.zh-CN.md)

## 数据库基础

一行是一条记录；主键唯一标识它。索引加速合适的查询，代价是存储与更新工作。事务把必须同成功或同失败的操作编组。不要拼接不受信任的字符串，改用参数化查询。按用户过滤的查询里，操作者身份来自认证，而不是模型生成的参数。

```python
import sqlite3
with sqlite3.connect(":memory:") as db:
    db.execute("CREATE TABLE orders(owner TEXT, id TEXT, PRIMARY KEY(owner,id))")
    db.execute("INSERT INTO orders VALUES (?,?)", ("alice", "A100"))
    assert db.execute("SELECT id FROM orders WHERE owner=?", ("bob",)).fetchall() == []
db.close()
```

### 索引、事务及其背后的数字

索引是某一列的第二份副本，按排序存放以便查找。1,000,000 个订单的表，没有索引按 ID 找一个订单平均扫描 500,000 行；有 B 树索引约 log2(1,000,000) ≈ 20 次比较。代价在每次写入时支付：每次插入要更新表加每个索引，5 个索引的表每次插入约做 6 次写；每个索引还占存储——16 字节的 ID 在百万行上建索引约 16 MB 加开销。只给过滤或连接用的列建索引，其他不要。
![1,000,000 个订单上的索引查找：无索引平均扫描 500,000 行，B 树索引约 20 次比较，代价在每次写入时支付。](../diagrams/mermaid/foundations-02-http-part-3-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["Table: 1,000,000 orders"] --> B["Find one order by ID<br/>no index: scan about 500,000 rows<br/>on average"]
    A --> C["With B-tree index:<br/>about log2(1,000,000)<br/>= 20 comparisons"]
    C --> D["Price of the index:<br/>paid on every write"]
    D --> E["5 indexes = about 6 writes<br/>per insert"]
    E --> F["16-byte ID x 1M rows<br/>= about 16 MB per index"]
    F --> G["Index only the columns<br/>you filter or join on"]
```
</details>

*图 1：1,000,000 个订单上的索引查找：无索引平均扫描 500,000 行，B 树索引约 20 次比较，代价在每次写入时支付。*


事务让多次写原子化：要么全部提交，要么全部不提交。对 agent 的规则是作用域：数据库事务只覆盖数据库，不覆盖世界。先在 SQLite 里记“已发起退款”再调支付 API 不是原子的——进程死在两者之间，数据库与支付服务商就不一致，任何事务都修不好。能修好它的是 outbox 模式：把意图（“给 A100 退款”）和记录写在同一个事务里，再由独立 worker 投递意图并标记已投递——正是 [第 28 课](../../lessons/28-outbox/README.md) 实现的模式。上面查询里的租户规则是绝对的：`WHERE` 子句里的 `owner` 来自已认证会话，绝不能来自模型生成的字符串。模型能设定 `owner` 就能读任何人的订单；[第 30 课](../../lessons/30-tenant-isolation/README.md) 就是围绕这个 bug 建的。
![事务只覆盖数据库，不覆盖世界：outbox 把意图和记录写进同一个事务，再由 worker 投递。](../diagrams/mermaid/foundations-02-http-part-3-2.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["Refund order A100"] --> B["One DB transaction:<br/>record the refund<br/>and write the outbox intent"]
    B --> C["Commit: both or neither"]
    C --> D["Separate worker reads the outbox<br/>and calls the payment API"]
    D --> E["Mark the intent delivered"]
    E --> F["Process dies between DB and API?<br/>Worker retries from the outbox<br/>no double refund, no lost refund"]
    G["A transaction covers the database,<br/>not the world"] --> B
```
</details>

*图 2：事务只覆盖数据库，不覆盖世界：outbox 把意图和记录写进同一个事务，再由 worker 投递。*


### 连接池与背压

连接池是数据库的信号量：池里 10 个连接、50 个并发请求时，40 个请求在等连接。每次查询 200 毫秒，池每秒服务 10 / 0.2 = 50 次查询，排在 40 深队列末尾的请求在查询开始前要等约 40 / 10 × 0.2 = 0.8 秒——这段延迟查询本身永远看不到。池耗尽时正确的做法是短暂等待、快速失败并给出清晰错误，或 shedding load——绝不能无限制地开新连接，因为每个连接都要数据库的内存与文件描述符，无界的池会把一个变慢的数据库变成一个崩溃的数据库。按 Little's Law（速率 × 延迟）定池大小，给 checkout 设等待超时，把池等待时间作为独立指标记录。

![连接池：10 个连接、50 个并发请求时 40 个在等待，队尾约等 0.8 秒。](../diagrams/mermaid/foundations-02-http-part-3-3.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["Pool: 10 connections<br/>50 concurrent requests"] --> B["10 requests run queries<br/>40 wait for a connection"]
    B --> C["Each query 200 ms<br/>pool serves 10 / 0.2<br/>= 50 queries per second"]
    C --> D["Request at the back of the queue<br/>waits about 40 / 10 x 0.2<br/>= 0.8 s before its query starts"]
    D --> E["Fix: size the pool from<br/>rate x latency, set a checkout<br/>timeout, fail fast"]
    E --> F["Never open unbounded<br/>connections: each costs the DB<br/>memory and file descriptors"]
    F --> G["Log pool wait time separately<br/>from query time"]
```
</details>

*图 3：连接池：10 个连接、50 个并发请求时 40 个在等待，队尾约等 0.8 秒。*

## 常见故障模式

每条遵循同一格式：症状 → 根本原因 → 如何发现 → 如何修复或预防。

1. **重试风暴。**
   症状：服务商从 30 秒故障中恢复后立刻再次倒下，请求量是平时的 5–10 倍。根本原因：每个客户端都按固定计划重试且无抖动，重试同步成波。发现：画出故障期间与恢复后的请求速率图；固定间隔的同步尖峰就是特征。修复：带全抖动的指数退避、限制尝试次数、设总截止时间；再加熔断器，让失败的依赖在冷却期内完全停止调用。见 [第 20 课](../../lessons/20-retry/README.md)。

2. **把写操作超时当成失败。**
   症状：响应变慢后出现重复扣费或重复退款；客户端日志写“失败”，服务端日志写“成功”。根本原因：超时写操作无幂等键就重试，或把未知结果报告为失败。发现：对账——按订单统计退款数；一个请求对应两笔退款就是这个 bug。修复：每个逻辑操作一个幂等键，重试时复用；先按引用对账，再判定结果是否为失败。

3. **游标循环：永远跑不完的收集器。**
   症状：分页任务跑几小时，反复取同一批页面，返回列表里重复越来越多。根本原因：服务端重复返回某个游标（bug，或游标过期后重置到更早的页），客户端无限跟进。发现：用 `visited` 游标集合——重复是硬失败，不是警告——再加页数预算。修复：重复游标显式失败，限制总页数与总时间，入库时按 ID 去重。

4. **Offset 分页悄悄跳过记录。**
   症状：报表合计 97 个订单，数据库里有 100 个，没有任何错误。根本原因：翻页之间删除行导致之后每个 offset 移位，3 条记录永远不会被返回（见上文算例）。发现：服务端提供总数时与收集数比对；用第二来源对 ID 做 reconciling。修复：用稳定排序键的游标分页，或对查询做快照；没有总数时要对账，而不是信任计数。

5. **把信号量当速率限制器。**
   症状：明明“并发只有 5”，10 QPS 的服务商还是限流了客户端。根本原因：延迟 20 毫秒时信号量 5 允许 250 QPS——并发不是速率。发现：测量实际每秒请求数，而不是在途数。修复：在信号量之外加令牌桶或最小请求间隔（10 QPS 即每 100 毫秒一请求）；信号量保护你的 socket，令牌桶保护服务商。

6. **连接池耗尽。**
   症状：CPU 大量空闲时请求却超时，延迟随负载线性增长。根本原因：池小于 Little's Law 对当前负载的要求，请求在排队等连接。发现：把池 checkout 等待时间与查询时间分开记录；checkout 占主导时瓶颈就是池。修复：按速率 × 延迟定池大小，设 checkout 超时，快速失败而不是无界排队。

7. **幂等键冲突。**
   症状：两笔不同的退款返回第一笔退款的结果，第二笔退款从未发生。根本原因：键按*每次尝试*生成而非按*逻辑操作*生成——更糟的是所有操作复用 `"refund"` 这样的固定键。发现：把键、载荷哈希与结果一起记日志；一个键对应两个不同载荷就是冲突。修复：每个逻辑操作生成一个 UUID，重试时复用；服务端对携带不同载荷的复用键应拒绝，而不是悄悄返回存好的结果。

8. **把空页误认为结束。**
   症状：大数据集上收集提前停止，只返回一小部分记录。根本原因：客户端把“本页没有条目”当成“没有更多页”，但 API 返回了带 next 游标的空页（过滤后或最终一致的页面）。发现：记录每页大小；以带游标的空页结束的运行值得怀疑。修复：只在契约规定的结束信号出现时停止——即 next 游标缺失——并在页数预算内跟随游标穿过空页。

## 实践

1. 实现一个假分页端点与客户端。加入瞬时 429、重复游标、空页与慢响应。测量最大活跃调用数。
2. 设计一个带幂等键的 POST 退款请求，解释为什么服务端必须强制执行它。
3. 用 100 条的列表复现 offset 漂移算例：在页面之间从最前面插入 3 条，数重复数；删除 3 条，数跳过数。
4. 算一次重试预算：每次请求超时 2 秒、5 次尝试、上限 0.25/0.5/1/2/4 秒——最坏总时间是多少，你会设怎样的端到端截止时间？
5. 用 Little's Law 定池大小：50 QPS、延迟 200 毫秒——在途请求多少、信号量选多大？延迟翻倍到 400 毫秒时有何变化？
6. 写一个允许 10 QPS 的令牌桶限流器，用计数器证明：信号量 5 在 20 毫秒延迟下本可允许约 250 QPS。
7. 模拟一次超时写操作：假服务端执行退款但丢了响应。证明盲目重试会重复扣费，而复用同一个幂等键不会。
8. 写一个收集器：重复游标时大声失败、到页数预算时停止；用第 3 页后循环游标的假端点测试它。

阅读 [RFC 9110](https://www.rfc-editor.org/rfc/rfc9110)、[Python asyncio](https://docs.python.org/zh-cn/3/library/asyncio.html) 与 [sqlite3](https://docs.python.org/zh-cn/3/library/sqlite3.html)。

---

← [上一部分：第 2 部分](02-http-part-2.zh-CN.md) · [基础导航](README.zh-CN.md)
