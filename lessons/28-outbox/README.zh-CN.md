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
