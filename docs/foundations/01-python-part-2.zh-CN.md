# Python 工程基础：从一次请求到一个可靠函数（第 2 部分，共 3 部分）

[English](01-python-part-2.md)

第 2 部分，共 3 部分。[← 第 1 部分](01-python.zh-CN.md) · [基础导航](README.zh-CN.md)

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

![可变默认值陷阱：一个共享列表让第 2 轮继承第 1 轮的历史；修复是 history=None 加函数内拷贝。](../diagrams/mermaid/foundations-01-python-part-2-2.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["def run(history=[])<br/>one list shared by every call"] --> B["Call 1: fresh conversation<br/>history = [hi]"]
    B --> C["Call 2: a different conversation<br/>history already holds hi"]
    C --> D["Turn 2 inherits turn 1 history<br/>silently, no error raised"]
    A --> E["Same trap, second form:<br/>live history handed to a worker<br/>that appends or trims in place"]
    E --> D
    D --> F["Fix: history=None<br/>copy inside the function"]
    F --> G["h1 and h2 each have length 1<br/>no shared state"]
```
</details>

*图 2：可变默认值陷阱：一个共享列表让第 2 轮继承第 1 轮的历史；修复是 history=None 加函数内拷贝。*

## 函数、契约与异常

函数接受参数、返回结果。类型注解提高可读性并支持静态分析，但 Python 运行时一般不强制执行。在边界处校验不受信任的输入。函数尽量小、数据依赖显式，这样测试才能注入假服务。

```python
def price(quantity: int, unit_price: int) -> int:
    if type(quantity) is not int or quantity < 0:
        raise ValueError("quantity must be a nonnegative integer")
    return quantity * unit_price
```

`bool` 是 `int` 的子类，所以严格的 JSON 整数检查有时用 `type(value) is int`。这不是吹毛求疵：模型输出 `{"quantity": true}` 时给出的是 JSON 布尔值，而 Python 里 `True * 100` 会悄悄算出 `100`，因为 `True == 1`。用 `isinstance(value, int)` 的校验器会放行它；用 `type(value) is int` 的会拒绝。在信任边界要拒绝——模型本意是布尔值，或者 schema 错了，无论哪种，用 `True` 算出的价格都是一个能通过所有 happy-path 测试的 bug。
![True 不是整数：isinstance(True, int) 为 True，所以边界处要用严格的 type(value) is int 检查。](../diagrams/mermaid/foundations-01-python-part-2-3.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["Model emits quantity: true<br/>a JSON boolean, not a number"] --> B["isinstance(True, int) is True<br/>bool subclasses int"]
    B --> C["True * 100 = 100<br/>a price computed from True"]
    C --> D["Bug passes every<br/>happy-path test"]
    A --> E["Strict check at the boundary:<br/>type(value) is int"]
    E --> F["True is rejected<br/>ValueError raised"]
    F --> G["price(True, 100) must fail<br/>price(3, 100) = 300"]
```
</details>

*图 3：True 不是整数：isinstance(True, int) 为 True，所以边界处要用严格的 type(value) is int 检查。*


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

![JSON 消息只有依次经过解析、形状校验和授权之后，才能变成一次函数调用。](../diagrams/mermaid/foundations-01-python-part-2.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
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
</details>

*图 1：JSON 消息只有依次经过解析、形状校验和授权之后，才能变成一次函数调用。*

---

← [上一部分：第 1 部分](01-python.zh-CN.md) · [基础导航](README.zh-CN.md) · [下一部分：第 3 部分](01-python-part-3.zh-CN.md) →
