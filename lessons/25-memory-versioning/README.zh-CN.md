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

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

版本事实把值与生命周期分离。更新需可信版本或冲突规则；到达时间不同因果顺序。墓碑防陈旧记录删除后复活。版本过滤先于相关排序；历史问题明确授权时可读历史。

### 先预测，再看答案

**问题：** v1=en、v3=delete，迟到 v2=zh。zh 成当前值吗？

<details><summary>完整参考解析</summary>

否。v2<v3 陈旧；保墓碑或持久删除水位，物理删无元数据可复活。合法 v4 新写与陈旧重放不同。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def update(store,user,key,expected,value,source):
    if not user or not key or not source: raise ValueError('provenance')
    current=store.get((user,key),{'version':0})['version']
    if expected!=current: raise ValueError('conflict')
    store[(user,key)]={'version':current+1,'value':value,'source':source}
    return current+1
```

</details>

```bash
python scripts/check.py 25-memory-versioning
python scripts/check.py 25-memory-versioning --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

生成乱序更新、重复、删除重建。比到达最后与版本 Reducer。断言每键接受版本单调、陈旧不改当前、历史查询按明策。多写者定义版本权威或冲突解决，不信任模型时间戳。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
