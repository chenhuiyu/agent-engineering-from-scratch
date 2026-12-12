# Harness、事务与幂等

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/13-harness/notebook.ipynb)

[English](README.md) · [课程主页](../../README.zh-CN.md)

## 1. 原理与基础知识

Harness 管理模型之外的状态、工具、检查点和执行环境。幂等键确保重复请求不会重复改变状态；键相同而参数不同是冲突。单数据库事务可以原子提交操作记录与业务状态。

图：每一步都幂等——相同 key 重放得到相同结果，检查点在确认进度前持久化。

![Harness、事务与幂等 — 图表](../../docs/diagrams/mermaid/13-harness.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Step with op id"] --> B["Checkpoint state"]
    B --> C["Execute once"]
    C --> D["Persist result"]
    D --> E["Acknowledge"]
    F["Retry same op id"] --> G["Return stored result"]
    G --> E
```
</details>

## 2. 工程案例与运行机制

积分增加 10 后客户端超时，使用相同 op_id 重试不会再次增加；改成增加 20 应冲突。

图：远端操作成功了，但响应在崩溃中丢失；用同一个操作 ID 重试会返回已存的结果，而不是重复执行。

![用同一个操作 ID 恢复崩溃 — 图表](../../docs/diagrams/mermaid/13-harness-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
sequenceDiagram
    participant C as Client
    participant R as Remote system
    participant L as Local checkpoint
    C->>R: execute op id 7, delta 10
    R-->>C: success, but response lost
    Note over C: crash before persist
    C->>R: retry same op id 7
    R-->>C: stored result, no double apply
    C->>L: persist, then acknowledge
```
</details>

## 3. 动手实验

实现 apply(db,op_id,delta)，在 SQLite 事务内记录操作并更新积分，重复同参数返回当前余额，不同参数抛 ValueError。

先阅读 [exercise.py](exercise.py) 与 [test_lab.py](test_lab.py)，写下输入、输出、不变量和错误路径，再实现练习。不要先复制答案。

```bash
python scripts/check.py 13-harness --exercise
```

完成后对照 [solution.py](solution.py)，解释每个分支存在的原因。

## 4. 进阶作业

分析崩溃点；实现 outbox 及下游去重，区分本地事务与外部副作用。

## 5. 验收与面试

- 给出正常、边界、失败各一个例子并新增测试。
- 解释这个实现的时间与空间复杂度、适用范围与生产缺口。
- 写一份简短设计决策记录：方案、替代方案、代价、监控指标。

图：新操作 id 在一个 SQLite 事务内执行；同一 id 同一 delta 返回已存积分，同一 id 不同 delta 抛 ValueError。

![apply：幂等的积分更新 — 图表](../../docs/diagrams/mermaid/13-harness-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["apply db, op_id, delta"] --> B["op_id seen before?"]
    B -->|"no"| C["Apply in one SQLite transaction"]
    C --> D["Store op_id and delta, update balance"]
    D --> E["Return current points"]
    B -->|"yes"| F["Same delta?"]
    F -->|"yes"| G["Return stored points, no double apply"]
    F -->|"no"| H["ValueError: conflicting delta"]
```
</details>

## 6. 延伸学习


- [SQLite transactions](https://docs.python.org/3/library/sqlite3.html)
- [AWS idempotent APIs](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/)
- [OpenAI Agents SDK](https://openai.github.io/openai-agents-python/)

## 运行

两种运行方式：在仓库根目录用 `python scripts/check.py 13-harness` 本地运行，或点击顶部的 **Open in Colab** 徽章直接在浏览器里运行交互式笔记本，无需配置。笔记本画出每步的重试次数，以及一次模拟崩溃前后的检查点/恢复时间线。

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

Harness 管模型外围：状态、检查点、工具、重试、权限、终止。幂等为重复同逻辑操作不重复效果。事务原子提交本地态；外部服务独立提交界。未知效果需对账。

### 先预测，再看答案

**问题：** 余额0，apply(op1,10)、apply(op1,10)、apply(op2,5)、apply(op1,20)，发生什么？

<details><summary>完整参考解析</summary>

余额10、10、15，最后冲突且15不变。原 lab 重复返回当前余额，经过其他操作后未必是原回执。生产回执重放需存原结果。键绑定参数。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def apply(db, op_id, delta):
    with db:
        db.execute("CREATE TABLE IF NOT EXISTS operations(id TEXT PRIMARY KEY, delta INTEGER NOT NULL)")
        db.execute("CREATE TABLE IF NOT EXISTS balance(id INTEGER PRIMARY KEY, points INTEGER NOT NULL)")
        db.execute("INSERT OR IGNORE INTO balance VALUES(1,0)")
        cur = db.execute("INSERT OR IGNORE INTO operations VALUES(?,?)",(op_id,delta))
        if cur.rowcount == 1:
            db.execute("UPDATE balance SET points=points+? WHERE id=1",(delta,))
        else:
            prior = db.execute("SELECT delta FROM operations WHERE id=?",(op_id,)).fetchone()[0]
            if prior != delta: raise ValueError("idempotency conflict")
        return db.execute("SELECT points FROM balance WHERE id=1").fetchone()[0]
```

</details>

```bash
python scripts/check.py 13-harness
python scripts/check.py 13-harness --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

外调前持久意图、稳定键、效果边界原子去重。Outbox 与业务事务记录发信意图；Worker 可重复投递，消费者持久去重。测效果/确认前后崩溃。远端无查/幂等则未知不盲重试。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
