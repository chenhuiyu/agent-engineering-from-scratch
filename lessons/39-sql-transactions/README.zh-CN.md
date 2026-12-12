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

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

事务将语句成原子单元，隔离/持久由 DB 决定。无保护读后写可丢并发更新。条件 UPDATE 用当前 DB 态决定改，查影响行数。本地事务不覆盖远端。

### 先预测，再看答案

**问题：** 余额10，两并发提7，各读10写3，错在哪？更新条件？

<details><summary>完整参考解析</summary>

两者貌似成功却仅一扣体现。事务 UPDATE ... SET balance=balance−7 WHERE balance>=7 且 rowcount1；第二余额不足。忙/序列化冲突有界重试。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def debit(db, op, amount):
    if type(amount) is not int or amount <= 0 or not op:
        raise ValueError("invalid debit")
    db.execute("BEGIN IMMEDIATE")
    try:
        old = db.execute("SELECT amount FROM operations WHERE id=?", (op,)).fetchone()
        if old is not None:
            if old[0] != amount:
                raise ValueError("conflicting operation")
            db.commit()
            return True
        cur = db.execute("UPDATE account SET balance=balance-? WHERE id=1 AND balance>=?", (amount, amount))
        if cur.rowcount != 1:
            db.rollback()
            return False
        db.execute("INSERT INTO operations VALUES (?,?)", (op, amount))
        db.commit()
        return True
    except BaseException:
        db.rollback()
        raise
```

</details>

```bash
python scripts/check.py 39-sql-transactions
python scripts/check.py 39-sql-transactions --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

临时 DB 双连接交错读写，比朴素与条件/事务。注入回滚进程中断，验余额不变量及 ID。声明隔离和忙处理，外部调用独立对账。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
