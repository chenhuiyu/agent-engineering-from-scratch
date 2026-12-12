# SQL 事务与原子状态更新

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../01-python-data/README.zh-CN.md)

**L0 · 90–150 分钟 · Python 标准库**

## 1. 原理与工程价值

事务把多个修改组织为一次提交或回滚。Agent 记录决策与扣减预算不能留下半完成状态。原子性不同于隔离性，并发读写需要遵循数据库的隔离与锁语义。SQLite 串行化写入，并不是分布式事务管理器。条件 UPDATE 保证余额非负，唯一操作 ID 防止重试重复扣费；操作 ID 还必须绑定原始金额，避免冲突请求被误判为成功。

图：BEGIN IMMEDIATE、读余额、条件 UPDATE、一次提交或回滚——没有中间状态。

![debit() 在一个事务内：提交或回滚](../../docs/diagrams/mermaid/39-sql-transactions-1.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["debit(db, op, amount)"] --> B["BEGIN IMMEDIATE"]
    B --> C["Read balance"]
    C --> D["Balance >= amount?"]
    D -->|no| E["ROLLBACK, return False"]
    D -->|yes| F["Conditional UPDATE, record op id"]
    F --> G["COMMIT, return True"]
    E --> H["No partial state"]
    G --> H
```
</details>

## 2. 具体案例

初始余额 10，操作 a 扣 7 成功；a 重试扣 7 不再扣费，a 改扣 8 应报冲突，b 扣 4 失败且不应写入 b。BEGIN IMMEDIATE 在读操作记录前获得写入预留。

图：用 7 重放操作 a 返回此前的成功，用 8 重放则冲突，操作 b 因余额不足失败且不记录。

![工程案例：重放、冲突、余额不足](../../docs/diagrams/mermaid/39-sql-transactions-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Balance 10"] --> B["debit(a, 7): success, balance 3"]
    B --> C["Replay debit(a, 7): previous success"]
    C --> D["debit(a, 8): conflict, reject"]
    D --> E["debit(b, 4): insufficient, False"]
    E --> F["b is NOT recorded"]
    F --> G["One transaction: all or nothing"]
```
</details>

## 3. 动手实验

实现 debit(db, op, amount)，要求在空闲 SQLite 连接上使用单个事务。成功和相同重试返回 True，余额不足返回 False；拒绝非正整数金额及冲突 ID，异常时回滚。

先阅读[测试](test_lab.py)，独立完成[练习代码](exercise.py)，再查看[参考实现](solution.py)。

```bash
python scripts/check.py 39-sql-transactions --exercise
python scripts/check.py 39-sql-transactions
```

## 4. 故障驱动进阶作业

使用两个独立连接访问临时数据库；在 UPDATE 后注入故障并证明不存在部分扣款。比较乐观并发控制与 BEGIN IMMEDIATE 的锁等待。外部工具操作仍需 Outbox 或对账协议。

图：COMMIT 前崩溃不会留下部分扣款；原子性不等于隔离性。

![UPDATE 后崩溃：回滚证明原子性](../../docs/diagrams/mermaid/39-sql-transactions-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
sequenceDiagram
    participant C as Connection
    participant DB as SQLite
    C->>DB: BEGIN IMMEDIATE
    C->>DB: UPDATE balance, record op
    Note over C: crash before COMMIT
    C->>DB: reconnect, ROLLBACK
    DB-->>C: no partial debit
    Note over DB: atomicity holds, isolation needs strategy
```
</details>

## 5. 验收标准

提交通过的测试、至少一个原创反例、实验或故障轨迹，以及一份简短设计评审，说明假设、取舍和局限。区分代码已验证的性质与尚未具备的生产保证。

## 6. 一手参考资料

- https://docs.python.org/3/library/sqlite3.html

阅读官方资料并对比生产契约与教学实现，记录版本或访问日期。
