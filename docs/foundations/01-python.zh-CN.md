# Python 工程基础：从一次请求到一个可靠函数

[English](01-python.md) · [基础导航](README.zh-CN.md)

## 本讲义分篇

- [第 1 部分：这是什么，为什么重要; 对象与数据结构](01-python.zh-CN.md)
- [第 2 部分：可变默认值与 agent 循环里的别名问题; 函数、契约与异常; JSON 是一道边界](01-python-part-2.zh-CN.md)
- [第 3 部分：单元测试与依赖注入; 复杂度; 常见故障模式; 实践](01-python-part-3.zh-CN.md)

本文配合第 1–3 课。假设你会安装 Python，但不假设你写过后端服务。内容对应 [第 01 课](../../lessons/01-python-data/README.md)、[第 06 课](../../lessons/06-agent-loop/README.md) 和 [第 13 课](../../lessons/13-harness/README.md)；校验与授权部分会在 [第 16 课](../../lessons/16-security/README.md) 再次出现。

对这些前置知识不熟？先读配套页面 [Python 基础](../basics/python-basics.zh-CN.md)，它用大白话加小例子讲清变量、函数调用和 JSON 对象，再回到本文。

## 这是什么，为什么重要

Agent 本质上是一个循环：读一条消息、决定做什么、调用一个函数（即“工具”）、读结果、重复。循环的每一步都是普通 Python——一个消息列表、一个参数字典、一个返回值的函数。本文没有 agent 专属的魔法，讲的是构成这个循环的那一小套 Python 技能，以及每个技能第一次出问题的地方。

为什么重要：循环是无人值守运行的。人看到一个错误的数字会停下来问；agent 用 `True` 而不是 `3` 算出一个价格，会直接照此行动，错误要埋进十轮之后的历史记录里才会被发现。所以本文不是教你写更多 Python，而是写出“失败时大声报错、数据不会被链上某个函数悄悄改掉、测试不用花钱调模型”的 Python。做到这一点，本课程剩下的内容就是“往循环里放什么”，而不是“怎么让它不散架”。

![纯 Python 的 agent 循环：消息 dict 的列表、工具参数 dict，以及返回值的函数。](../diagrams/mermaid/foundations-01-python-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart LR
    A["User message<br/>dict: role, content"] --> B["messages: list of dicts<br/>history keeps event order"]
    B --> C["Model decides<br/>the next step"]
    C --> D{"Tool call?"}
    D -- Yes --> E["args: dict<br/>e.g. order_id = A100"]
    E --> F["Function call<br/>returns a value"]
    F --> B
    D -- No --> G["Final answer<br/>appended to history"]
```
</details>

*图 1：纯 Python 的 agent 循环：消息 dict 的列表、工具参数 dict，以及返回值的函数。*

## 对象与数据结构

变量是绑定到对象上的名字。列表是有序集合；字典把键映射到值；集合存放唯一的可哈希元素。Agent 记录工具历史时，列表保留事件顺序；集合适合检查已访问过的游标；字典承载工具的具名参数。

```python
messages = [{"role": "user", "content": "Where is my order?"}]
seen = set()
args = {"order_id": "A100"}
messages.append({"role": "assistant", "content": "Please provide an order ID."})
assert args.get("order_id") == "A100"
assert args.get("missing") is None
```

赋值不会复制可变对象。`b = a` 表示两个名字指向同一个对象。浅拷贝只复制外层容器，内层对象仍共享。把历史交给模型适配器或 worker 时，这一点很关键。试试：

```python
from copy import deepcopy
original = [{"content": "hello"}]
copy = deepcopy(original)
copy[0]["content"] = "changed"
assert original[0]["content"] == "hello"
```

### 复制一份历史到底要花多少钱

Agent 循环每轮都把完整消息历史交给模型适配器，每轮都要付一次复制成本。实测一条 10,000 条消息的历史（每条是 `{"role": ..., "content": ...}`，正文 200 字符）：

| 操作 | 每次调用 | 100 轮累计 |
|---|---|---|
| 浅拷贝（`list(history)`） | 约 35 微秒，新增约 80 KB 指针 | 约 3.5 毫秒 |
| 深拷贝（`copy.deepcopy(history)`） | 约 35 毫秒，重建每个内层字典和字符串 | 约 3.5 秒 |

浅拷贝便宜，因为它只复制外层列表；内层字典仍共享，所以 worker 一改消息字典，你的历史就被改了。深拷贝安全，但慢约 1,000 倍，且成本随历史长度线性增长：10 万条消息时深拷贝每轮约 350 毫秒，而模型调用本身才 1–2 秒。实用规则是：只在另一个组件可能修改数据的边界处复制；只读共享用浅拷贝；只读的历史永远不要深拷贝。[第 10 课](../../lessons/10-memory/README.md) 讲历史持久化与重载时会回到这一点。

![10,000 条消息历史上的浅拷贝与深拷贝：成本相差约 1,000 倍，只有深拷贝能防嵌套修改。](../diagrams/mermaid/foundations-01-python-2.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TB
    A["History: 10,000 messages<br/>200-char bodies each"] --> B["Shallow copy<br/>list(history)"]
    A --> C["Deep copy<br/>copy.deepcopy(history)"]
    B --> D["35 microseconds per call<br/>80 KB of new pointers<br/>100 turns: 3.5 ms total"]
    C --> E["35 ms per call<br/>rebuilds every nested dict<br/>100 turns: 3.5 s total"]
    D --> F["About 1,000x cheaper<br/>but nested dicts still shared"]
    E --> G["Safe, but at 100,000 messages<br/>about 350 ms per turn"]
    F --> H["Rule: copy at the boundary<br/>where another component<br/>may mutate"]
    G --> H
```
</details>

*图 2：10,000 条消息历史上的浅拷贝与深拷贝：成本相差约 1,000 倍，只有深拷贝能防嵌套修改。*

### 查找成本，用数字说话

扫描 n 条记录的列表是 O(n)；字典查找在普通哈希表假设下平均 O(1)。查找发生在循环里时，常数项也重要。n = 10,000 条工具调用记录时：

- 列表扫描找一条记录，平均比较 (n + 1) / 2 ≈ 5,000 次；最坏 10,000 次。
- 按记录 ID 建字典查找，约 1 次哈希加 1 次比较。
- 每轮扫一次、共 100 轮，约 500,000 次比较；字典约 100 次。

所以要建索引：记录 ID 到记录的字典，或游标到页面的字典，建一次，随记录到达而更新。排序 n 个候选是 O(n log n)：排 10,000 个候选约 10,000 × log2(10,000) ≈ 133,000 次比较，所以排一次、保留结果，别每轮重排。游标收集器用 O(n) 输出内存和 O(p) 游标内存（p 为页数）。如果不需要把整个集合放进内存，就流式处理。要分清渐近复杂度与墙钟延迟（网络往往占主导）：一次触发数据库往返的 O(1) 字典查找，比扫描内存里已有的 100 条记录的 O(n) 还慢。

### 字符串、字节与编码

程序内处理的文本是 `str`（Unicode）；线上传输的文本是 `bytes`。边界是显式的：`"café".encode("utf-8")` 得到 5 个字节，而不是 4 个字符，因为 `é` 在 UTF-8 里占 2 字节。常见错误是用错编解码器（乱码），以及在多字节字符中间切分字节串。规则只有一条：输入边界解码成 `str`，内部全用 `str`，只在输出边界编码成 `bytes`。JSON 永远是文本，`json.loads` 接受 `str`（或 UTF-8 字节）；模型返回的字节要先解码再解析，`UnicodeDecodeError` 是输入错误，不是重试的理由。

```python
text = "café"
raw = text.encode("utf-8")
assert len(text) == 4 and len(raw) == 5
assert raw.decode("utf-8") == text
```

### 结构化记录：dataclass

一条记录超过两三个字段后，光秃秃的字典就不再能自我说明。dataclass 提供命名字段、可读的构造器和基于值的 `__eq__`，全部免费：

```python
from dataclasses import dataclass

@dataclass(frozen=True)
class ToolCall:
    id: str
    name: str
    arguments: str  # 原始 JSON 文本，在边界处校验

call = ToolCall(id="c1", name="get_order", arguments='{"order_id": "A100"}')
assert call.name == "get_order"
```

`frozen=True` 让记录不可变，消灭一整类别名 bug：交给 worker 的冻结记录无法被原地修改。事件（消息、工具调用、工具结果）用不可变记录；只有刻意累积的状态（比如工作用的历史列表本身）才用可变容器。[第 06 课](../../lessons/06-agent-loop/README.md) 的 agent 循环事件日志用的就是同一纪律。

![str/bytes 边界：输入时解码、内部全用 str、输出时编码；记录用 frozen dataclass。](../diagrams/mermaid/foundations-01-python-3.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart LR
    A["Bytes on the wire<br/>UTF-8: 5 bytes, not 4 chars"] --> B["Decode at the<br/>input boundary"]
    B --> C["Work in str<br/>everywhere inside"]
    C --> D["Encode at the<br/>output boundary"]
    D --> E["Bytes on the wire"]
    C --> F["Records: frozen dataclass<br/>ToolCall(id, name, arguments)<br/>immutable events, no aliasing"]
    B --> G["Wrong codec = mojibake<br/>slicing mid-character breaks"]
```
</details>

*图 3：str/bytes 边界：输入时解码、内部全用 str、输出时编码；记录用 frozen dataclass。*

---

[基础导航](README.zh-CN.md) · [下一部分：第 2 部分](01-python-part-2.zh-CN.md) →
