# 短期、长期记忆与 SQLite

[English](README.md) · [课程主页](../../README.zh-CN.md)

![记忆系统](../../docs/diagrams/memory-system.svg)
*图：三层记忆——工作上下文是临时的，会话状态可重放，长期记忆带版本、有作用域。*

## 1. 原理与基础知识

工作记忆用于当前任务，情景记忆记录事件，语义记忆保存事实。持久化记忆需要用户隔离、来源、更新与删除机制。SQL 参数绑定防止将数据解释为 SQL。

图：写入与读取走不同路径——会话历史快速本地，持久事实带作用域、来源且可删除。

![短期、长期记忆与 SQLite — 图表](../../docs/diagrams/localized/10-memory.zh-CN.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["New fact"] --> B["Write path"]
    B --> C["Session store"]
    B --> D["Long term store"]
    E["Recall"] --> F["Read path"]
    F --> C
    F --> D
    D --> G["Scope by tenant"]
    G --> H["Return with source"]
```
</details>

## 2. 工程案例与运行机制

用户 A 的语言偏好不能被用户 B 读取；同一用户更新偏好后返回最新值。

图：put 按复合键 (user, key) 做 UPSERT，get 对不存在的事实返回 None，delete 只删该用户的事实，SQL 用参数化查询且租户写在查询里。

![记忆生命周期：put、get、delete — 图表](../../docs/diagrams/localized/10-memory-2.zh-CN.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
sequenceDiagram
    participant U as User code
    participant M as Memory SQLite
    U->>M: put user, key, value
    M-->>U: UPSERT, composite key user plus key
    U->>M: get user, key
    M-->>U: value, or None if absent
    U->>M: delete user, key
    M-->>U: fact removed, other users untouched
    Note over U,M: parameterized SQL, tenant in the query
```
</details>

## 3. 动手实验

实现 Memory(path)，支持 put(user,key,value)、get、delete、close；SQLite 以 (user,key) 为主键，get 缺失返回 None。

先阅读 [exercise.py](exercise.py) 与 [test_lab.py](test_lab.py)，写下输入、输出、不变量和错误路径，再实现练习。不要先复制答案。

```bash
python scripts/check.py 10-memory --exercise
```

完成后对照 [solution.py](solution.py)，解释每个分支存在的原因。

## 4. 进阶作业

加入版本、证据、时间有效性、冲突策略和遗忘测试；分析删除对索引、备份和摘要的影响。

## 5. 验收与面试

- 给出正常、边界、失败各一个例子并新增测试。
- 解释这个实现的时间与空间复杂度、适用范围与生产缺口。
- 写一份简短设计决策记录：方案、替代方案、代价、监控指标。

## 6. 延伸学习


- [SQLite Python docs](https://docs.python.org/3/library/sqlite3.html)
- [Generative Agents paper](https://arxiv.org/abs/2304.03442)
- [Awesome LLM Memory](https://github.com/chenhuiyu/awesome-llm-memory)

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

工作上下文单次调用，会话历史记对话，持久记忆跨会话保存事实。三者一致性及作用域不同。复合键防用户共享记录；参数 SQL 把输入当数据。单纯覆盖不足以阻止陈旧副本复活删除事实。

### 先预测，再看答案

**问题：** A 长期语言 en，s1 仅本轮 zh。新 s2 用什么？删除后呢？

<details><summary>完整参考解析</summary>

s2 用 en；s1 覆盖不得修改长期偏好。删除后无合格保存偏好，不隐含 en/zh。保墓碑版本应对迟到，失效派生记录。逻辑排除和物理清除独立。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
import sqlite3

class Memory:
    def __init__(self, path=":memory:"):
        self.db = sqlite3.connect(path)
        self.db.execute("CREATE TABLE IF NOT EXISTS facts(user TEXT, key TEXT, value TEXT, PRIMARY KEY(user,key))")
    def put(self,user,key,value):
        with self.db:
            self.db.execute("INSERT INTO facts VALUES(?,?,?) ON CONFLICT(user,key) DO UPDATE SET value=excluded.value",(user,key,value))
    def get(self,user,key):
        row = self.db.execute("SELECT value FROM facts WHERE user=? AND key=?",(user,key)).fetchone()
        return row[0] if row else None
    def delete(self,user,key):
        with self.db: self.db.execute("DELETE FROM facts WHERE user=? AND key=?",(user,key))
    def close(self): self.db.close()
```

</details>

```bash
python scripts/check.py 10-memory
python scripts/check.py 10-memory --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

扩记录 tenant,user,key,revision,source,expires。读先过滤授权/墓碑再排序，写条件版本更新。测删除后旧更正、跨租户同键、过期覆盖及摘要失效。备份独立定义保留删除。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
