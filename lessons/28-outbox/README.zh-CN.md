# 事务 Outbox 与去重

[English](README.md) · [课程主页](../../README.zh-CN.md)

**L4 · 60–120 min**

## 1. 原理、数学与取舍

数据库与消息系统双写可能不一致。在一个本地事务中保存业务变更与 outbox 事件，relay 重试未发送消息。除非证明更强保证，否则至少一次投递。消费者按稳定 ID 去重，远程服务需支持自身幂等。

图：副作用走 outbox——意图与投递在同一事务里，收到 ack 才算完成。

![事务 Outbox 与去重 — 图表](../../docs/diagrams/mermaid/28-outbox.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Intent"] --> B["Write outbox row"]
    B --> C["Commit transaction"]
    C --> D["Deliver message"]
    D --> E["Ack received?"]
    E -->|"yes"| F["Mark delivered"]
    E -->|"no"| G["Retry delivery"]
    G --> D
```
</details>

## 2. 工程案例

relay 发送后未标记即崩溃，重试不得重复增加积分。

图：重试再次投递同一事件 ID；消费者只应用一次。

![中继在标记已发送前崩溃：去重保住余额](../../docs/diagrams/mermaid/28-outbox-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
sequenceDiagram
    participant R as Relay
    participant C as Consumer
    participant DB as Balance DB
    R->>C: deliver event e1, delta +10
    C->>DB: apply once, record e1
    DB-->>C: balance updated
    Note over R: relay crashes before marking sent
    R->>C: retry deliver e1, delta +10
    C->>DB: e1 already seen
    DB-->>C: skip, return balance
    C-->>R: ack, no double credit
```
</details>

## 3. 动手实验与契约

实现 consume(db,event_id,delta)，SQLite 原子增加一次积分；相同 ID 不同 delta 拒绝，返回余额。

先写正常、边界、失败测试，再实现练习；通过后比较参考答案。 [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 28-outbox --exercise
```

## 4. 进阶研究作业

增加 producer outbox、relay、consumer 与 ack 前后故障模拟，解释保障范围。

图：双写可能不一致；Outbox 让业务变更与事件处于同一事务中。

![双写与 Outbox 对比](../../docs/diagrams/mermaid/28-outbox-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Dual write"] --> B["DB commit ok"]
    A --> C["Broker publish fails"]
    B --> D["Diverged state"]
    C --> D
    E["Outbox"] --> F["Business change + outbox row"]
    F --> G["One local transaction"]
    G --> H["Relay retries pending"]
    H --> I["At-least-once delivery"]
```
</details>

## 5. 验收与阅读

交付：测试通过、一个新增反例、一份设计决策记录（假设、复杂度、失败模式、生产缺口及验证指标）。阅读一手资料并记录版本。

- https://microservices.io/patterns/data/transactional-outbox.html

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

Outbox 把发消息意图和业务更新绑同本地事务。Worker 后续投递，可在发后标记前崩溃；通常至少一次投递，消费者按消息身份在效果边界去重。

### 先预测，再看答案

**问题：** 同事务更新余额并插 E，Worker 发 E 崩溃再发 E。消费者应执行几次效果？

<details><summary>完整参考解析</summary>

一次，前提稳定事件 ID、消费者原子提交去重和效果。sent 标志不能跨远端确认丢失；先去重后非原子执行也可丢效果。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def consume(db,event_id,delta):
    with db:
        db.execute('CREATE TABLE IF NOT EXISTS received(id TEXT PRIMARY KEY, delta INTEGER)')
        db.execute('CREATE TABLE IF NOT EXISTS total(id INTEGER PRIMARY KEY, value INTEGER)')
        db.execute('INSERT OR IGNORE INTO total VALUES(1,0)')
        cur=db.execute('INSERT OR IGNORE INTO received VALUES(?,?)',(event_id,delta))
        if cur.rowcount: db.execute('UPDATE total SET value=value+? WHERE id=1',(delta,))
        elif db.execute('SELECT delta FROM received WHERE id=?',(event_id,)).fetchone()[0]!=delta: raise ValueError('conflict')
        return db.execute('SELECT value FROM total WHERE id=1').fetchone()[0]
```

</details>

```bash
python scripts/check.py 28-outbox
python scripts/check.py 28-outbox --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

生产 DB、队列、消费 DB 分边界；注入业务提交后、发后、消费提交后、生产标记前故障。验每消息一个预期效果及有界重试最终进展。加坏消息和重放审计，不无条件声称分布式 Exactly-once。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
