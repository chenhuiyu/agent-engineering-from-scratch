# 02. HTTP、REST API 与游标分页

[English](README.md) · [课程首页](../../README.zh-CN.md) · [上一课](../01-python-data/README.zh-CN.md) · [下一课](../03-async-resilience/README.zh-CN.md)

**基础篇 · 建议 90–120 分钟 · Python 3.11+**

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/02-http-pagination/notebook.ipynb)

> 你正在开发一个能读取所有订单的 Agent。如果服务器每次只返回 100 条，怎样确保完整读取、不会无限循环，也不会因为一次超时就重复执行订单操作？

| 学习目标 | 实验 |
|---|---|
| HTTP 请求与响应 | 解读状态码及分页响应 |
| Offset、Keyset 与 Cursor | 手算并发插入的反例 |
| 终止条件、去重与预算 | 实现离线分页客户端 |
| 重试、幂等及一致性 | 设计可复现的故障实验 |

**快速导航：** [HTTP](#http) · [分页直觉](#pagination) · [一致性](#consistency) · [实现](#implementation) · [重试](#retry) · [习题与答案](#practice)

---

<a name="http"></a>
## 1. 从一次 API 请求认识 HTTP

Agent 不一定能直接访问数据库。通常它需要通过工具请求另一项服务。例如读取某个客户的订单，向订单服务发出 GET 请求：

```http
GET /orders?limit=2 HTTP/1.1
Host: api.example.com
Accept: application/json
Authorization: Bearer <token>
```

这是示意请求，example.com 不是本课的真实订单服务。

### 1.1 请求由哪些部分组成？

| 部分 | 例子 | 含义 |
|---|---|---|
| Method | GET | 希望服务执行什么类型的操作 |
| Path | /orders | 资源位置 |
| Query | limit=2 | 查询条件 |
| Headers | Authorization | 认证、内容类型等元数据 |
| Body | JSON | 请求携带的数据，可为空 |

服务端返回状态码、响应头和响应体。例如：

```json
{
  "items": [{"id": 101}, {"id": 102}],
  "next_cursor": "opaque-token-a"
}
```

REST 是组织资源和接口的一种架构风格；HTTP 是传输请求及响应的协议。不是所有 HTTP API 都严格符合 REST。

### 1.2 状态码决定下一步策略

![HTTP 状态码与处理策略](../../docs/diagrams/localized/02-http-pagination-2.zh-CN.svg)

**图 2.1.** 不同错误需要不同恢复策略，不能看到失败就机械地重试。

| 状态 | 含义 | 应用策略 |
|---|---|---|
| 2xx | 成功 | 按契约解析响应 |
| 401 | 缺少有效认证 | 检查凭证；必要时刷新 |
| 403 | 服务拒绝请求 | 停止并检查权限 |
| 429 | 限流 | 尊重有效 Retry-After 和预算 |
| 5xx | 服务端错误 | 判断是否暂时、操作是否可安全重试 |

> [!NOTE]
> 这些是常见策略，不是所有 API 的绝对约定。真实客户端必须阅读服务端契约。

<a name="pagination"></a>
## 2. 为什么 API 需要分页？

如果订单表有一百万条，一次返回全部数据会消耗网络、内存和处理时间。分页把响应分成有限大小的批次，客户端逐批读取。

### 2.1 Offset：按位置读取

数据库中当前有四条订单：

| 位置（从 0 开始） | 0 | 1 | 2 | 3 |
|---|---:|---:|---:|---:|
| 订单 ID | 10 | 20 | 30 | 40 |

请求 offset=0, limit=2，得到 [10,20]。下一页 offset=2，得到 [30,40]。

静态数据中逻辑很简单。但如果中途插入一条记录，索引位置会发生变化。

### 2.2 Keyset：从已知排序键之后读取

客户端记住最后一条记录的 ID=20。下一次读取 ID 大于 20 的前两条记录，而不是固定跳过两条。

这能避免插入边界前记录导致的某些重复，但并不保证能发现新插入边界前的记录。

### 2.3 Cursor：服务端提供续读凭证

Cursor 是服务端定义的继续读取标记，可能编码排序键、过滤条件、快照版本或其他状态。

客户端只需要保存并传回它。不要自行拆解、增加或修改不透明游标。

![Offset 与 Cursor 对比](../../docs/diagrams/localized/02-http-pagination-3.zh-CN.svg)

**图 2.2.** Offset 基于位置；Cursor 由服务端定义续读语义。游标本身并不自动提供快照一致性。

<a name="consistency"></a>
## 3. 纸笔推演：并发插入到底会怎样？

### Step 1 · 读取第一页

原数据为 [10,20,30,40]。页长 2，第一页读取 [10,20]。

### Step 2 · 另一进程插入 ID=5

| 位置 | 0 | 1 | 2 | 3 | 4 |
|---|---:|---:|---:|---:|---:|
| 插入后 | 5 | 10 | 20 | 30 | 40 |

### Step 3 · 比较三种读取方式

| 方法 | 下一页 | 重复 | 可能遗漏 |
|---|---|---|---|
| Offset=2 | [20,30] | 20 | 5 |
| Keyset >20 | [30,40] | 无 | 5 |
| 原始快照 | [30,40] | 无 | 新记录不属于快照 |

先问清楚「完整」的含义：是读取开始时存在的所有记录，还是读取结束时的全部记录？在数据持续变化的情况下，这不是同一个问题。

### 3.1 实验结果：不要把去重当作完整性保证

![三种方法重复记录数](../../docs/diagrams/textbook/02-quantitative.zh-CN.svg)

**图 2.3.** 仓库 research.py 的确定性列表实验。只统计重复记录数；零重复并不意味着零遗漏。

[完整研究教材](TEXTBOOK.zh-CN.md) · [可运行实验](research.py) · [研究 Notebook](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/02-http-pagination/research.ipynb)

若系统需要可靠增量同步，可以结合稳定 ID、更新时间、重叠时间窗口和幂等写入；若需要精确快照，就要求服务端提供快照或一致性契约。

<a name="implementation"></a>
## 4. 实现一个不会无限循环的分页客户端

### 4.1 定义接口

本课的 fetch(cursor) 返回 (items, next_cursor)。

| 条件 | 行为 |
|---|---|
| cursor 初始值 None | 请求第一页 |
| next_cursor 为 None | 正常结束 |
| items 为空但有新游标 | 继续 |
| 同一游标再次出现 | 抛出 RuntimeError |
| 达到页数上限且未结束 | 抛出 RuntimeError |

这是一种教学 API 契约，真实 API 可能使用 next URL、has_more 或其他终止条件。

![游标分页控制流程](../../docs/diagrams/localized/02-http-pagination.zh-CN.svg)

**图 2.4.** 空页可能继续，重复游标与预算耗尽则属于失败。图中的记录去重是可选生产扩展，基础实验只追加记录。

### 4.2 手工执行一次

```python
pages = {
    None: ([1], "a"),
    "a": ([], "b"),
    "b": ([2], None),
}
```

| 轮次 | 输入游标 | items | 新游标 | 累计结果 |
|---|---|---|---|---|
| 1 | None | [1] | a | [1] |
| 2 | a | [] | b | [1] |
| 3 | b | [2] | None | [1,2] |

第二页没有任何记录，但 b 表示后面还有页。若你写了 if not items: break，就会漏掉记录 2。

### 4.3 完整参考代码

```python
def collect(fetch, max_pages=100):
    cursor, seen, out = None, set(), []
    for _ in range(max_pages):
        if cursor in seen:
            raise RuntimeError("cursor cycle")
        seen.add(cursor)
        items, cursor = fetch(cursor)
        out.extend(items)
        if cursor is None:
            return out
    raise RuntimeError("page limit")
```

这是实际 [solution.py](solution.py)。注意它不包含 HTTP 客户端；fetch 作为参数传进来，让我们可以在没有网络的条件下测试逻辑。这是**依赖注入**最简单的用法。

### 4.4 逐步拆开代码

**初始化。** cursor=None 表示第一次请求；seen=set() 保存已见游标；out=[] 收集结果。

**循环守卫。** for range(max_pages) 定义最多多少次调用。先检查 cursor 是否重复，然后标记为已见。

**获取结果。** fetch(cursor) 返回当前批次和新游标，out.extend(items) 将批次中的元素依次加入结果。

**退出。** 只有新游标为 None 才视作正常终止；循环自然结束则说明预算耗尽，不能假装收集完整。

### 4.5 为什么不用递归？

分页天然可以用循环。递归也能表达「读取本页，然后递归读取下一页」，但长分页链会消耗调用栈。这里使用循环直接表达状态机，并且更容易管理页数预算。

设 P 为页数、N 为总记录数。假设游标哈希操作均摊 O(1)，忽略网络时间，客户端计算为 O(P+N)，存储为 O(P+N)。如果按页处理数据，结果缓冲可以显著降低，但仍需维护游标或其他终止检测机制。

<a name="retry"></a>
## 5. 从正常请求到可靠的故障处理

### 5.1 读超时和写超时完全不同

一次 GET 读取超时，可能只是返回没收到。重复读取通常可以接受，但结果可能因并发变化而不同。

一次 POST 创建退款超时，可能已成功执行、只是回执丢失。如果直接重试，可能造成重复操作。

| 情况 | 重试前要考虑什么 |
|---|---|
| 读取分页 | 同一游标是否可重放、是否仍有效 |
| 创建资源 | 是否支持幂等键、是否已有操作回执 |
| 修改状态 | 是否存在并发版本冲突 |
| 删除 | 应用契约及授权是否允许重复 |

### 5.2 指数退避

最简单的指数退避等待时间可写为：

$$d_i = \min(d_{\max}, d_0 2^i)$$

若初始等待 0.5 秒、最大等待 4 秒，理论序列为 0.5、1、2、4、4 秒。

| 第几次退避 i | 0 | 1 | 2 | 3 | 4 |
|---|---:|---:|---:|---:|---:|
| 等待 / 秒 | 0.5 | 1 | 2 | 4 | 4 |

真实分布式系统还会加入 jitter，避免大量请求在同一时刻一起重试。

### 5.3 共享 Deadline

假设全局任务预算 5 秒，某次请求与等待已经消耗 4.5 秒。下一次计算出来的退避为 2 秒，但剩余预算仅 0.5 秒。

此时必须先检查剩余时间，不能无条件 sleep(2)。重试次数上限与总时间上限是两个独立约束。只有前者，单次请求仍可能非常慢。

<a name="practice"></a>
## 6. 动手练习与完整答案

先完成 [exercise.py](exercise.py)，再运行：

```bash
python scripts/check.py 02-http-pagination --exercise
python scripts/check.py 02-http-pagination
```

### 练习 1 · 空页

给定第 4.2 节的 pages，程序应该输出什么？如果第二页为空就停止会怎样？

<details>
<summary>展开答案</summary>

正确输出 [1,2]；遇到空页就停止会只得到 [1]。终止条件是 next_cursor is None，而不是 items 为空。

</details>

### 练习 2 · 循环游标

```python
pages = {
    None: ([1], "a"),
    "a": ([2], "b"),
    "b": ([3], "a"),
}
```

<details>
<summary>展开答案与轨迹</summary>

前三次请求分别访问 None、a、b，下一游标再次为 a。第四轮开始前 seen 已包含 a，程序抛 RuntimeError("cursor cycle")，不再调用 fetch。没有 seen 时程序只能依赖 max_pages 停止，并产生重复记录。

</details>

### 练习 3 · 实现稳定 ID 去重

记录是字典，每条包含 id。保持第一次出现的记录顺序。

<details>
<summary>展开参考代码</summary>

```python
def unique_by_id(items):
    seen, out = set(), []
    for item in items:
        key = item["id"]
        if key not in seen:
            seen.add(key)
            out.append(item)
    return out

assert unique_by_id([
    {"id": 1}, {"id": 2}, {"id": 1}
]) == [{"id": 1}, {"id": 2}]
```

时间均摊 O(N)，空间 O(U)，U 为唯一 ID 数。若同一 ID 代表不同版本，先定义是保留首版本还是最新版本。去重不会找回从未读到的记录。

</details>

### 练习 4 · 页数预算

max_pages=1，第一页返回 [1] 和下一游标 a。函数应返回 [1] 还是异常？

<details>
<summary>展开答案</summary>

应抛出 RuntimeError("page limit")。因为契约要求收集所有页，当前仅获得部分结果。若业务允许部分结果，应更改接口契约，显式返回 incomplete 和 checkpoint，而不是悄悄返回列表。

</details>

### 练习 5 · 设计有界退避

实现一个纯函数，接收当前重试索引、剩余时间和服务端建议等待秒数。无法等待完整建议时间时返回 None。

<details>
<summary>展开参考代码</summary>

```python
def retry_delay(i, remaining, retry_after=None,
                base=0.5, cap=4.0):
    if i < 0 or remaining <= 0:
        return None
    delay = min(cap, base * (2 ** min(i, 30)))
    if retry_after is not None:
        if retry_after < 0:
            raise ValueError("negative retry-after")
        delay = max(delay, retry_after)
    return delay if delay < remaining else None

assert retry_delay(2, 5) == 2.0
assert retry_delay(2, 1) is None
assert retry_delay(0, 1, retry_after=2) is None
```

这里输入是已经验证过的有限数值，不解析 HTTP 日期、不包含 jitter，也没有真正执行网络请求。真实请求仍应获得独立的剩余时间超时。此扩展示例尚未加入自动测试。

</details>

## 7. 进阶研究：验证一致性而不是只测速度

使用 [research.py](research.py) 中的可复现实验：

```bash
python lessons/02-http-pagination/research.py
```

比较静态数据、并发插入与并发删除。记录重复数、相对原始快照的遗漏、相对最终集合的遗漏、网络调用数及终止原因。选择一致性目标后再解释结果，不能只用一个总记录数下结论。

<details>
<summary>研究题参考设计</summary>

建立带唯一 ID 的初始列表，固定页长，在第一页后执行指定插入或删除。对同一初始快照和变更序列运行 Offset、Keyset、Snapshot。用集合差计算两类遗漏，用列表长度减唯一 ID 数计算重复。再扫描页长和变更位置。Snapshot 对照的是开始时集合，不应因没读取新记录就判失败。

</details>

### 本章验收

- [ ] 我能解释 HTTP 请求与响应及常见状态码。
- [ ] 我能手算 Offset 和 Keyset 的并发插入反例。
- [ ] 我能说明空页、游标环与页数预算的不同终态。
- [ ] 我能区分读超时与可能产生副作用的写超时。
- [ ] 我已完成练习并添加至少一个边界测试。

**延伸阅读：** [进阶研读](DEEP_DIVE.zh-CN.md) · [MDN HTTP](https://developer.mozilla.org/en-US/docs/Web/HTTP/Overview) · [GitHub API 分页](https://docs.github.com/en/rest/using-the-rest-api/using-pagination-in-the-rest-api) · [RFC 9110](https://www.rfc-editor.org/rfc/rfc9110)

[下一课 → Async I/O 与有界并发](../03-async-resilience/README.zh-CN.md)
