# 持久化任务检查点

[English](README.md) · [课程主页](../../README.zh-CN.md)

**L4 · 60–120 min**

## 1. 原理、数学与取舍

检查点记录已完成任务与恢复所需状态。成功后持久化，不可提前标记；外部执行与检查点间崩溃仍有歧义。本实验假设函数纯且确定；实际需要持久存储、版本与对账。

图：每步在继续前持久化状态，崩溃后从最近的检查点恢复，而不是重头开始。

```mermaid
graph TD
    A["Run step"] --> B["Persist checkpoint"]
    B --> C["Advance"]
    C --> D["Crash?"]
    D -->|"no"| A
    D -->|"yes"| E["Load checkpoint"]
    E --> F["Verify state"]
    F --> G["Resume next step"]
```

## 2. 工程案例

三阶段流水线第二步失败，恢复时复用第一步并重新执行第二步。

## 3. 动手实验与契约

实现 execute(steps,state)，steps 为有序 (name,fn)，fn 接收先前结果的副本；跳过已完成项，成功后才更新 state。

先写正常、边界、失败测试，再实现练习；通过后比较参考答案。 [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 27-checkpoint --exercise
```

## 4. 进阶研究作业

用 SQLite 原子持久化，在每次状态转换注入崩溃，解释非幂等外部工具为何需要对账。

## 5. 验收与阅读

交付：测试通过、一个新增反例、一份设计决策记录（假设、复杂度、失败模式、生产缺口及验证指标）。阅读一手资料并记录版本。

- https://www.anthropic.com/research/effective-harnesses-for-long-running-agents
