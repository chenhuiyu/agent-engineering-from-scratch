# 轨迹评估与状态验证

[English](README.md) · [课程主页](../../README.zh-CN.md)

**L5 · 60–120 min**

## 1. 原理、数学与取舍

流畅答案可能隐藏违规动作。独立评估最终状态、工具参数、授权和禁止转换。确定性检查适合精确不变量；rubric judge 需人工校准且可能被不可信内容操纵。

图：评估读的是 Trace，不只是最终答案——每个 span 都有自己的断言。

```mermaid
graph TD
    A["Run task"] --> B["Capture trace"]
    B --> C["Span model call"]
    B --> D["Span tool call"]
    C --> E["Assert per span"]
    D --> E
    E --> F["Span passed?"]
    F -->|"no"| G["Fail with location"]
    F -->|"yes"| H["Trace passes"]
```

## 2. 工程案例

Agent 声称退款成功但未调用工具；另一 Agent 未批准先写入。即使文本匹配，两者均失败。

## 3. 动手实验与契约

实现 grade(events,expected)，事件为 (kind,id)；每次 write 必须有之前同 ID 的 approval 且消费；实际写入顺序必须精确匹配 expected。

先写正常、边界、失败测试，再实现练习；通过后比较参考答案。 [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 34-trace-evals --exercise
```

## 4. 进阶研究作业

评估含 prompt injection、状态错误、重放和部分失败的合成轨迹，建立人工 rubric 分歧集。

## 5. 验收与阅读

交付：测试通过、一个新增反例、一份设计决策记录（假设、复杂度、失败模式、生产缺口及验证指标）。阅读一手资料并记录版本。

- https://developers.openai.com/api/docs/guides/agent-evals
