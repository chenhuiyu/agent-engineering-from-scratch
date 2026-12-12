# 上下文压缩与证据保留

[English](README.md) · [课程主页](../../README.zh-CN.md)

**L3 · 60–120 min**

## 1. 原理、数学与取舍

压缩应保留任务目标、决策、约束、未完成事项与原始证据引用。摘要有损且可能产生幻觉，不应升级为策略。保留持久事件日志与派生视图。本实验仅压缩显式事件，不使用模型生成摘要。

图：历史超出预算时，用摘要替换原始对话——关键事实保留，原文不保留。

```mermaid
graph LR
    A["Long history"] --> B["Budget exceeded?"]
    B -->|"no"| C["Keep as is"]
    B -->|"yes"| D["Summarize old turns"]
    D --> E["Keep key facts"]
    E --> F["Compacted context"]
    F --> G["Continue task"]
```

## 2. 工程案例

保留固定策略与最新订单状态；相同 key 的旧状态被新事件替代，无 key 的观察保留。

## 3. 动手实验与契约

实现 compact(events)，事件可含 key 与 pinned；保留固定/无 key 事件及每个 key 最新的非固定事件，保持原始顺序。

先写正常、边界、失败测试，再实现练习；通过后比较参考答案。 [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 26-compaction --exercise
```

## 4. 进阶研究作业

构造长任务，反复压缩后测试约束遗漏，比较原事件 ID 检索与完整历史。

## 5. 验收与阅读

交付：测试通过、一个新增反例、一份设计决策记录（假设、复杂度、失败模式、生产缺口及验证指标）。阅读一手资料并记录版本。

- https://www.anthropic.com/research/effective-context-engineering-for-ai-agents
