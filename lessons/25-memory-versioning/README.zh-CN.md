# 版本化记忆与冲突处理

[English](README.md) · [课程主页](../../README.zh-CN.md)

**L3 · 60–120 min**

## 1. 原理、数学与取舍

记忆写入是事件处理，不是盲目追加模型推断。乐观并发控制在更新前验证 expected version，冲突时重新读取合并或拒绝。来源、同意、保留期限和删除属于元数据。本实验仅展示 CAS，不提供事务级并发保证。

图：每次写入产生一个新版本——并发编辑显式冲突，不会悄悄覆盖。

![版本化记忆与冲突处理 — 图表](../../docs/diagrams/mermaid/25-memory-versioning.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Write fact"] --> B["New version"]
    B --> C["Store with version"]
    D["Concurrent write"] --> E["Version conflict?"]
    E -->|"yes"| F["Resolve explicitly"]
    E -->|"no"| B
    F --> B
    C --> G["Read latest version"]
```
</details>

## 2. 工程案例

两个 worker 同时读版本 2；一个更新为 3，另一个不得用旧版本静默覆盖。

图：两个写者都读到版本 2；第二个写操作必须失败，而不是悄悄覆盖。

![两个写者、一个过期版本：冲突如何发生](../../docs/diagrams/mermaid/25-memory-versioning-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
sequenceDiagram
    participant W1 as Worker 1
    participant W2 as Worker 2
    participant S as Store
    W1->>S: read key, version 2
    W2->>S: read key, version 2
    W1->>S: update(expected=2, value A)
    S-->>W1: ok, now version 3
    W2->>S: update(expected=2, value B)
    S-->>W2: ValueError: version conflict
    W2->>S: reread, merge, update(expected=3)
    S-->>W2: ok, now version 4
```
</details>

## 3. 动手实验与契约

实现 update(store,user,key,expected,value,source)，缺失版本为 0；返回新版本，冲突或来源缺失抛 ValueError。

先写正常、边界、失败测试，再实现练习；通过后比较参考答案。 [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 25-memory-versioning --exercise
```

## 4. 进阶研究作业

用 SQLite 条件 UPDATE 与两个连接测试；增加删除墓碑、来源可信度、过期和隐私评估。

图：每次写操作产生一个新版本；历史保留来源信息，删除用墓碑标记。

![带来源信息的版本链](../../docs/diagrams/mermaid/25-memory-versioning-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["v0: empty"] --> B["v1: fact A, source S1"]
    B --> C["v2: fact B, source S2"]
    C --> D["v3: fact A updated, source S3"]
    D --> E["Read: latest version"]
    B --> F["History kept with provenance"]
    C --> F
    D --> F
    F --> G["Delete: tombstone, not silent erase"]
```
</details>

## 5. 验收与阅读

交付：测试通过、一个新增反例、一份设计决策记录（假设、复杂度、失败模式、生产缺口及验证指标）。阅读一手资料并记录版本。

- https://www.anthropic.com/engineering
