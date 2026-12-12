# 流式响应与事件组装

[English](README.md) · [课程主页](../../README.zh-CN.md)

**L1 · 60–120 min**

## 1. 原理、数学与取舍

网络分块不等于逻辑事件；UTF-8 字符与 JSON 可跨分块。流式输出改善首 token 延迟，不一定降低总时延。缓存未完成记录、限制缓冲区、要求结束信号，禁止执行不完整工具参数。SSE 有自己的格式，本实验使用更简单的 NDJSON。

图：传输分块不是事件——缓存不完整的行，只解码完整的行，并等待明确的结束信号。

![流式响应与事件组装 — 图表](../../docs/diagrams/mermaid/19-streaming.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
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
</details>

## 2. 工程案例

汉字被拆在两个 bytes 分块，完成事件和最后一个 delta 在同一包，必须等完整行才解码。

图：第一个字节先到，留在缓冲区等待；只有完整的行才解码成 delta 事件，done 帧结束流。

![一个 UTF-8 字符被切在两个 chunk 里 — 图表](../../docs/diagrams/mermaid/19-streaming-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
sequenceDiagram
    participant T as Transport
    participant B as Byte buffer
    participant D as Decoder
    T->>B: chunk 1: first byte of UTF-8 char
    B->>B: hold, line incomplete
    T->>B: chunk 2: rest of char plus newline
    B->>D: complete line only
    D-->>B: event delta
    T->>B: done true frame
    B->>D: final output
```
</details>

## 3. 动手实验与契约

实现 assemble(chunks,max_line=4096)，解析 bytes NDJSON 的 delta 和 done 事件，返回文本；拒绝超长行、done 缺失及完成后的事件。

先写正常、边界、失败测试，再实现练习；通过后比较参考答案。 [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 19-streaming --exercise
```

## 4. 进阶研究作业

按 call ID 组装工具参数，对照 SSE 规范并处理取消。

图：超过 max_line=4096 的行拒绝，done 之后的事件拒绝，没有 done 就结束的流拒绝；不完整的工具参数绝不执行。

![流式传输的失败模式 — 图表](../../docs/diagrams/mermaid/19-streaming-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["assemble chunks, max_line 4096"] --> B["Buffer bytes, split on newline"]
    B --> C["Line over max_line?"]
    C -->|"yes"| D["Reject"]
    C -->|"no"| E["Parse NDJSON event"]
    E --> F["done true seen?"]
    F -->|"yes"| G["Events after done?"]
    G -->|"yes"| D
    G -->|"no"| H["Return assembled text"]
    F -->|"no"| I["More chunks?"]
    I -->|"no"| J["Reject: missing done"]
    I -->|"yes"| B
    K["Rule"] --> L["Never execute partial tool arguments"]
```
</details>

## 5. 验收与阅读

交付：测试通过、一个新增反例、一份设计决策记录（假设、复杂度、失败模式、生产缺口及验证指标）。阅读一手资料并记录版本。

- https://html.spec.whatwg.org/multipage/server-sent-events.html

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

流式在完整响应前发事件。传输块可拆 Event/UTF-8；语义 token 非网络包。积完整帧、跟踪工具 ID、最终参数校验后执行。取消终态不同于连接关闭。

### 先预测，再看答案

**问题：** 工具 JSON 分两片 {"sku": 与 "A1"}，任一片能执行吗？

<details><summary>完整参考解析</summary>

不能。按 Call ID 积累、等协议完成、增量 UTF-8 解码、完整后解析校验结构权限。半途断连是不完整非成功。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
import json
def assemble(chunks,max_line=4096):
    buf=b''; out=[]; done=False
    for chunk in chunks:
        buf+=chunk
        while b'\n' in buf:
            line,buf=buf.split(b'\n',1)
            if len(line)>max_line or done: raise ValueError('invalid frame')
            event=json.loads(line.decode('utf8'))
            if not isinstance(event,dict): raise ValueError('event')
            if set(event)=={'delta'} and isinstance(event['delta'],str): out.append(event['delta'])
            elif set(event)=={'done'} and event['done'] is True: done=True
            else: raise ValueError('event')
        if len(buf)>max_line: raise ValueError('line limit')
    if buf or not done: raise ValueError('incomplete')
    return ''.join(out)
```

</details>

```bash
python scripts/check.py 19-streaming
python scripts/check.py 19-streaming --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

同字节流每个切分边界重放，交错两工具、重复终态、中途取消。断言无半截执行、完成事件稳定、缓冲有界、清理。首事件和完成分别量。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
