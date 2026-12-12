# Python 工程基础：从一次请求到一个可靠函数

[English](01-python.md) · [基础导航](README.zh-CN.md)

本文配合第 1–3 课。假设你会安装 Python，但不假设你写过后端服务。内容对应 [第 01 课](../../lessons/01-python-data/README.md)、[第 06 课](../../lessons/06-agent-loop/README.md) 和 [第 13 课](../../lessons/13-harness/README.md)；校验与授权部分会在 [第 16 课](../../lessons/16-security/README.md) 再次出现。

对这些前置知识不熟？先读配套页面 [Python 基础](../basics/python-basics.zh-CN.md)，它用大白话加小例子讲清变量、函数调用和 JSON 对象，再回到本文。

## 这是什么，为什么重要

Agent 本质上是一个循环：读一条消息、决定做什么、调用一个函数（即“工具”）、读结果、重复。循环的每一步都是普通 Python——一个消息列表、一个参数字典、一个返回值的函数。本文没有 agent 专属的魔法，讲的是构成这个循环的那一小套 Python 技能，以及每个技能第一次出问题的地方。

为什么重要：循环是无人值守运行的。人看到一个错误的数字会停下来问；agent 用 `True` 而不是 `3` 算出一个价格，会直接照此行动，错误要埋进十轮之后的历史记录里才会被发现。所以本文不是教你写更多 Python，而是写出“失败时大声报错、数据不会被链上某个函数悄悄改掉、测试不用花钱调模型”的 Python。做到这一点，本课程剩下的内容就是“往循环里放什么”，而不是“怎么让它不散架”。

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

## 可变默认值与 agent 循环里的别名问题

Agent 代码里反复出现两个别名陷阱。第一是可变默认参数：`def run(history=[])` 会在每次调用间共享同一个列表，于是新对话的第 2 轮会悄悄继承第 1 轮的历史。第二是把循环的实时历史列表交给一个会往里追加的组件——“摘要”步骤追加自己的摘要消息，或 worker 原地裁剪旧消息。两者症状相同：没人要求时历史却在增长或变化。

```python
def run_turn(history=None, new_message=None):
    history = list(history) if history is not None else []
    history.append(new_message)
    return history

h1 = run_turn(None, {"role": "user", "content": "hi"})
h2 = run_turn(None, {"role": "user", "content": "hi"})
assert len(h1) == 1 and len(h2) == 1  # 没有共享状态
```

两种情况的修复方法相同：永远不用可变对象做默认参数，所有权交接的边界处做复制。函数收到一份不属于它的历史，先复制再修改；返回历史时，调用方拥有返回的列表。历史每次跨越函数边界时，用一行注释写清所有权规则。

## 函数、契约与异常

函数接受参数、返回结果。类型注解提高可读性并支持静态分析，但 Python 运行时一般不强制执行。在边界处校验不受信任的输入。函数尽量小、数据依赖显式，这样测试才能注入假服务。

```python
def price(quantity: int, unit_price: int) -> int:
    if type(quantity) is not int or quantity < 0:
        raise ValueError("quantity must be a nonnegative integer")
    return quantity * unit_price
```

`bool` 是 `int` 的子类，所以严格的 JSON 整数检查有时用 `type(value) is int`。这不是吹毛求疵：模型输出 `{"quantity": true}` 时给出的是 JSON 布尔值，而 Python 里 `True * 100` 会悄悄算出 `100`，因为 `True == 1`。用 `isinstance(value, int)` 的校验器会放行它；用 `type(value) is int` 的会拒绝。在信任边界要拒绝——模型本意是布尔值，或者 schema 错了，无论哪种，用 `True` 算出的价格都是一个能通过所有 happy-path 测试的 bug。

异常要窄捕：无效输入不应与网络中断或程序 bug 混淆。`finally` 适合在异常发生时做清理。`with` 块管理资源生命周期，例如打开文件。异常层级本身就是契约：坏输入抛 `ValueError`，让 `KeyError`/`TypeError` 暴露程序错误，永远不要捕获裸 `Exception` 然后返回一个成功值——那样一次失败的工具调用就会变成 agent 历史里一条伪造的工具结果。[第 16 课](../../lessons/16-security/README.md) 会在此基础上展开：在授权边界吞掉异常是安全漏洞，不是健壮性。

```python
def read_first_line(path):
    with open(path, encoding="utf-8") as f:
        return f.readline().strip()
```

## JSON 是一道边界

JSON 的值是对象、数组、字符串、数字、布尔值和 null。Python 用 `True`、`False`、`None`；JSON 用 `true`、`false`、`null`。`json.loads` 解析，`json.dumps` 序列化。解析不校验业务规则。一个格式正确的 JSON 对象仍可能请求未授权的操作。

```python
import json
request = json.loads('{"order_id":"A100"}')
assert request == {"order_id": "A100"}
assert json.loads(json.dumps(request)) == request
```

解析只是第一步。边界校验器按顺序检查：(1) 文本能解析为 JSON；(2) 顶层值形状符合预期（对象而非列表）；(3) 每个必填字段都在；(4) 每个字段类型符合预期，整数里排除 `bool`；(5) 字符串长度与数值范围在限制内；(6) 请求的操作对已认证的操作者已授权。第 6 步不是 schema 问题——任何 JSON schema 都表达不了“这个用户能不能读那个订单”——把两者混为一谈是工具调用 agent 里最常见的授权 bug。Schema 校验回答“格式是否良好”；授权回答“这个操作者能不能做这件事”，且身份必须来自认证，绝不能来自模型生成的参数。

```python
def validate_order_request(raw, actor):
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError(f"malformed JSON: {exc}") from exc
    if not isinstance(data, dict) or type(data.get("order_id")) is not str:
        raise ValueError("order_id must be a string")
    if not data["order_id"].startswith(actor + ":"):
        raise PermissionError("order belongs to another user")
    return data["order_id"]
```

两个实践中会咬人的 JSON 细节：`json.dumps` 处理 `0.1` 这样的 `float` 可以往返，但很大的整数若被下游按 IEEE-754 双精度解析会丢精度（JavaScript 的 `Number` 只在 2^53 ≈ 9.0 × 10^15 以内精确），所以 ID 应该用字符串；`json.loads` 默认接受 `NaN` 和 `Infinity`，尽管它们不是合法 JSON——严格解析时可传 `parse_constant` 拒绝它们。

整个流程如下：

```mermaid
flowchart LR
    A["JSON text from model or user"] --> B["json.loads: parse"]
    B --> C{"Shape and types valid?"}
    C -- No --> D["Reject with ValueError"]
    C -- Yes --> E{"Actor authorized?"}
    E -- No --> F["Reject with PermissionError"]
    E -- Yes --> G["dict of validated arguments"]
    G --> H["Function call: price(3, 100)"]
    H --> I["Return value recorded in history"]
```

*图 1：JSON 消息只有依次经过解析、形状校验和授权之后，才能变成一次函数调用。*

## 单元测试与依赖注入

确定性测试验证的是一份契约。注入依赖，而不是每次测试都发起真实 API 请求：

```python
def order_status(fetch, order_id):
    return fetch(order_id)["status"]

assert order_status(lambda _: {"status": "shipped"}, "A100") == "shipped"
```

测试 happy path、缺失字段、错误类型、空输入和失败情况。断言最好写出期望值与实际值。标准库 `unittest` 支持 fixture 与异常断言。之后再区分纯单元测试、集成测试与端到端评测。

### 测试要写多少：一个测试矩阵

写之前先数矩阵。工具参数校验器有 3 种参数形状（合法、缺字段、类型错误）× 2 种角色（本人、陌生人）× 2 种传输（格式良好的 JSON、畸形 JSON），完整笛卡尔积是 3 × 2 × 2 = 12 个用例——少到可以穷举，而穷举正是关键：“陌生人 + 合法形状”就是授权测试，也是最容易被漏掉的那个。分页收集器有 4 种页面形状（正常、空页、重复游标、缺失游标）× 3 种结果（成功、429、超时），是 12 个用例；再加第 5 种页面形状（过期游标）就变成 15 个。矩阵超过约 30 个用例时，别再手写枚举，改用属性式检查（例如“收集器在随机页面序列上永不返回重复 ID”）或表驱动测试，每行一个用例。

注入的不只是网络：时钟和随机数生成器也要注入。真实睡眠的重试测试要跑几秒，还会在负载下抖动；注入假时钟和带种子的 `random.Random(42)` 的测试几毫秒跑完且确定。[第 03 课](../../lessons/03-async-resilience/README.md) 与 [第 13 课](../../lessons/13-harness/README.md) 都依赖这一点：harness 重放录制的工具结果而不是调用真实服务，这就是整个 agent 运行层面的依赖注入。

```python
import unittest

class TestPrice(unittest.TestCase):
    def test_bool_is_not_an_int(self):
        with self.assertRaises(ValueError):
            price(True, 100)

    def test_negative_rejected(self):
        with self.assertRaises(ValueError):
            price(-1, 100)

    def test_zero_is_free(self):
        self.assertEqual(price(0, 100), 0)

if __name__ == "__main__":
    unittest.main()
```

## 复杂度

扫描 n 条记录的列表是 O(n)；字典查找在普通哈希表假设下平均 O(1)。排序 n 个候选是 O(n log n)。游标收集器用 O(n) 输出内存和 O(p) 游标内存（p 为页数）。如果不需要把整个集合放进内存，就流式处理。要分清渐近复杂度与墙钟延迟（网络往往占主导）。

还有两个对 agent 重要的复杂度事实。第一，agent 每轮的成本由模型调用主导，而模型调用本身随上下文长度增长：历史翻倍，每轮处理的 token 大致翻倍——50 轮对话、每轮 10,000 token 历史，若从不摘要，模型要处理约 50 × 10,000 = 500,000 token 的上下文，这就是 [第 26 课](../../lessons/26-compaction/README.md) 压缩工作的一行算术论证。第二，循环里拼接字符串是 O(n²) 的总复制量：用 `s += chunk` 拼 1 MB 转录文本、共 10,000 个块，每次追加平均复制 500 KB，总计约 5 GB 的复制；`"".join(chunks)` 每个字符只复制一次。拼转录、日志和提示词时用 `join`。

## 常见故障模式

每条遵循同一格式：症状 → 根本原因 → 如何发现 → 如何修复或预防。

1. **Agent 循环里的可变历史别名。**
   症状：某次对话的历史里出现另一场对话的消息，或只读组件每次运行历史就多一条。根本原因：共享的可变列表（默认参数，或交给会追加的 worker 的列表）。发现：测试里在调用每个组件前后断言 `len(history)`；只读调用不得改变长度。修复：`history=None` 加函数内复制，在每个所有权边界复制；事件用冻结 dataclass。

2. **JSON schema 通过了，授权没做。**
   症状：用户读到或退掉别人的订单；所有测试都通过，因为测试只用本人的数据。根本原因：把“合法 JSON”等同于“允许的操作”——校验只查了形状，没查操作者。发现：测试矩阵里加“陌生人 + 合法请求”用例，必须抛 `PermissionError`。修复：在边界处先校验形状、再按已认证操作者的身份授权，按此顺序——见 [第 16 课](../../lessons/16-security/README.md)。

3. **布尔值被当成整数接受。**
   症状：`quantity: true` 算出一件的价格，或 `true` 做 limit 只取一页，全程没有任何错误。根本原因：`isinstance(True, int)` 是 `True`，因为 `bool` 是 `int` 的子类。发现：写一个传 `True` 期待 `int` 的测试用例，必须被拒绝。修复：信任边界用 `type(value) is int`。

4. **替身（test double）掩盖真实失败。**
   症状：测试全绿，agent 第一次真实调用就失败——替身返回字典，真实服务返回列表；或替身从不抛超时。根本原因：替身与真实契约漂移，或替身太宽容、根本不会失败。发现：每个边界至少跑一个针对真实（或录制）服务的集成测试；把替身输出与录制的真实响应做 diff。修复：替身由录制的真实响应生成，替身契约只放一处，定时任务里用真实服务检验替身本身。这是 [第 13 课](../../lessons/13-harness/README.md) 的 harness 纪律。

5. **裸 `except` 把失败变成伪造的成功。**
   症状：agent 历史里出现一条从未发生的工具结果，模型据此用编造的数据继续推理。根本原因：工具边界写了 `except Exception: return {"status": "ok"}`，更糟的是裸 `except:`。发现：在代码库里搜 `except Exception` 和裸 `except`；每一处都必须在注释里说明理由。修复：窄捕（输入用 `ValueError`，网络用 `TimeoutError`），把失败如实记进历史，让程序错误向上传播。

6. **提示词组装时的平方级字符串拼接。**
   症状：长对话里组装提示词要花几秒，模型调用本身反而很快。根本原因：几千条消息上循环 `prompt += chunk`——O(n²) 复制。发现：对 10,000 条消息的组装做性能分析；`join` 在这个量级快约 100 倍。修复：把块收进列表，最后 `"".join()` 一次。

7. **浅拷贝其实不是拷贝。**
   症状：用 `history.copy()`“修”别名 bug 毫无变化——worker 仍在改你的消息字典。根本原因：浅拷贝共享内层字典。发现：测试里通过拷贝修改一个内层字段，断言原对象不变。修复：可能发生内层修改时用 `deepcopy`，或更好——让事件不可变，共享就天然安全。

## 实践

1. 解析一个 JSON 消息数组；在外部边界拒绝任何非 user 角色。
2. 对记录 ID 去重，同时保留顺序。
3. 为缺失字段、畸形 JSON、嵌套修改和重复 ID 写测试。
4. 解释为什么依赖注入让 agent 测试不用花钱调模型。
5. 写一个校验器：拒绝 `{"quantity": true}` 但接受 `{"quantity": 3}`；加上完整 12 用例测试矩阵（3 种形状 × 2 种角色 × 2 种传输），全部通过。
6. 在你的机器上测量 10,000 条消息历史的浅拷贝与深拷贝时间并记录比值；然后把消息字典换成冻结 dataclass，证明不用任何复制也能通过别名测试。
7. 用 `+=` 和 `"".join()` 各拼一份 10,000 块的转录文本；计时并用一段话解释差异。
8. 写一个假时钟和带种子的随机数生成器，再写一个不睡眠、10 毫秒内跑完的重试延迟测试——[第 03 课](../../lessons/03-async-resilience/README.md) 调退避用的就是同一技术。

资源：[Python 教程](https://docs.python.org/zh-cn/3/tutorial/)、[unittest](https://docs.python.org/zh-cn/3/library/unittest.html)、[JSON](https://docs.python.org/zh-cn/3/library/json.html)。
