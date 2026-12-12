# 流式响应与事件组装

[English](README.md) · [课程主页](../../README.zh-CN.md)

**L1 · 60–120 min**

## 1. 原理、数学与取舍

网络分块不等于逻辑事件；UTF-8 字符与 JSON 可跨分块。流式输出改善首 token 延迟，不一定降低总时延。缓存未完成记录、限制缓冲区、要求结束信号，禁止执行不完整工具参数。SSE 有自己的格式，本实验使用更简单的 NDJSON。

图：传输分块不是事件——缓存不完整的行，只解码完整的行，并等待明确的结束信号。

```mermaid
graph LR
    A["Token chunks"] --> B["Buffer bytes"]
    B --> C["Complete line?"]
    C -->|"no"| B
    C -->|"yes"| D["Decode event"]
    D --> E["Partial render"]
    E --> F["Done signal?"]
    F -->|"no"| B
    F -->|"yes"| G["Final output"]
```

## 2. 工程案例

汉字被拆在两个 bytes 分块，完成事件和最后一个 delta 在同一包，必须等完整行才解码。

## 3. 动手实验与契约

实现 assemble(chunks,max_line=4096)，解析 bytes NDJSON 的 delta 和 done 事件，返回文本；拒绝超长行、done 缺失及完成后的事件。

先写正常、边界、失败测试，再实现练习；通过后比较参考答案。 [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 19-streaming --exercise
```

## 4. 进阶研究作业

按 call ID 组装工具参数，对照 SSE 规范并处理取消。

## 5. 验收与阅读

交付：测试通过、一个新增反例、一份设计决策记录（假设、复杂度、失败模式、生产缺口及验证指标）。阅读一手资料并记录版本。

- https://html.spec.whatwg.org/multipage/server-sent-events.html
