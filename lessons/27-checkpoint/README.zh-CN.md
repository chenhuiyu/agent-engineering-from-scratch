# 持久化任务检查点

[English](README.md) · [课程主页](../../README.zh-CN.md)

**L4 · 60–120 min**

## 1. 原理、数学与取舍

检查点记录已完成任务与恢复所需状态。成功后持久化，不可提前标记；外部执行与检查点间崩溃仍有歧义。本实验假设函数纯且确定；实际需要持久存储、版本与对账。

图：每步在继续前持久化状态，崩溃后从最近的检查点恢复，而不是重头开始。

![持久化任务检查点 — 图表](../../docs/diagrams/mermaid/27-checkpoint.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Run step"] --> B["Persist checkpoint"]
    B --> C["Advance"]
    C --> D["Crash?"]
    D -->|"no"| A
    D -->|"yes"| E["Load checkpoint"]
    E --> F["Verify state"]
    F --> G["Resume next step"]
```
</details>

## 2. 工程案例

三阶段流水线第二步失败，恢复时复用第一步并重新执行第二步。

图：第 1 步的检查点被复用，只需重新执行第 2 步。

![三阶段流水线：第 2 步崩溃后恢复](../../docs/diagrams/mermaid/27-checkpoint-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
sequenceDiagram
    participant R as Runner
    participant S as State store
    R->>R: step 1 ok
    R->>S: checkpoint after step 1
    R->>R: step 2 fails
    Note over R: crash
    R->>S: load checkpoint
    S-->>R: step 1 result
    R->>R: skip step 1, rerun step 2
    R->>S: checkpoint after step 2
    R->>R: step 3 ok
```
</details>

## 3. 动手实验与契约

实现 execute(steps,state)，steps 为有序 (name,fn)，fn 接收先前结果的副本；跳过已完成项，成功后才更新 state。

先写正常、边界、失败测试，再实现练习；通过后比较参考答案。 [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 27-checkpoint --exercise
```

## 4. 进阶研究作业

用 SQLite 原子持久化，在每次状态转换注入崩溃，解释非幂等外部工具为何需要对账。

图：副作用已发生、检查点未写入时崩溃，恢复时无法确定该步是否执行过。

![歧义窗口：副作用与检查点之间的崩溃](../../docs/diagrams/mermaid/27-checkpoint-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Execute step"] --> B["External effect happens"]
    B --> C["Crash before checkpoint"]
    C --> D["Resume sees step as not done"]
    D --> E["Re-run duplicates the effect"]
    F["Rule: update state only after success"] --> G["Gap remains: effect vs checkpoint"]
    E --> G
    G --> H["Needs idempotent tools + reconciliation"]
```
</details>

## 5. 验收与阅读

交付：测试通过、一个新增反例、一份设计决策记录（假设、复杂度、失败模式、生产缺口及验证指标）。阅读一手资料并记录版本。

- https://www.anthropic.com/research/effective-harnesses-for-long-running-agents
