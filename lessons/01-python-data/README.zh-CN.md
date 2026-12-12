# Python 数据与消息协议

[English](README.md) · [课程主页](../../README.zh-CN.md)

## 1. 原理与基础知识

JSON 只有对象、数组、数字、字符串、布尔值和 null。Python 类型注解不会在运行时阻挡非法输入。用户输入不能选择 system 等特权角色。解析与校验应分离，返回新对象，避免修改调用者的状态。

图：JSON 消息经解析与校验后成为可信字典——不可信输入永远不能设置特权角色。

![Python 数据与消息协议 — 图表](../../docs/diagrams/localized/01-python-data.zh-CN.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["JSON text"] --> B["Parse JSON"]
    B --> C["Validate schema"]
    C --> D["Check role"]
    D -->|"role valid"| E["Clean dict"]
    D -->|"privileged role"| F["Reject"]
    C -->|"invalid"| F
```
</details>

## 2. 工程案例与运行机制

接收 {"role":"user","content":"  hello  "}，输出清理后的消息。空字符串、数组、额外字段、非法角色均拒绝。

图：parse_message 按顺序校验：JSON 损坏、角色未知、多余字段或内容为空都会抛 ValueError，且输入从不被修改。

![parse_message：解析、校验、返回新字典 — 图表](../../docs/diagrams/localized/01-python-data-2.zh-CN.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["raw: JSON string"] --> B["json.loads"]
    B -->|"malformed"| C["ValueError"]
    B -->|"parsed"| D["Validate shape"]
    D -->|"extra field"| C
    D -->|"unknown role"| C
    D -->|"empty content"| C
    D -->|"role user, content nonempty"| E["Normalize whitespace"]
    E --> F["Return a NEW dict"]
    F --> G["Input never mutated"]
```
</details>

## 3. 动手实验

实现 parse_message(raw)，仅允许 role 和 content 两个字段，role 必须是 user，content 为非空字符串。非法 JSON 或字段抛出 ValueError。

先阅读 [exercise.py](exercise.py) 与 [test_lab.py](test_lab.py)，写下输入、输出、不变量和错误路径，再实现练习。不要先复制答案。

```bash
python scripts/check.py 01-python-data --exercise
```

完成后对照 [solution.py](solution.py)，解释每个分支存在的原因。

## 4. 进阶作业

加 UTF-8 字节长度上限；测试重复 JSON 键、Unicode 和超大请求。

## 5. 验收与面试

- 给出正常、边界、失败各一个例子并新增测试。
- 解释这个实现的时间与空间复杂度、适用范围与生产缺口。
- 写一份简短设计决策记录：方案、替代方案、代价、监控指标。

图：不可信输入只有经过校验才能越过信任边界；类型提示只是文档，运行时不做检查。

![信任边界：先校验，类型提示不是校验 — 图表](../../docs/diagrams/localized/01-python-data-3.zh-CN.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Untrusted caller JSON"] --> B["Trust boundary"]
    B --> C["Validate first"]
    C --> D["role must be user"]
    C --> E["content nonempty string"]
    D --> F["Trusted dict"]
    E --> F
    G["Type hints"] --> H["Documentation only"]
    H --> I["No runtime check"]
    I --> J["Never rely on hints to validate"]
```
</details>

## 6. 延伸学习


- [Python tutorial](https://docs.python.org/3/tutorial/)
- [JSON module](https://docs.python.org/3/library/json.html)
- [Type hints](https://docs.python.org/3/library/typing.html)

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

消息首先是数据契约。Message 是带角色与内容的字典，History 是有顺序的列表；浅复制列表不会复制内部字典。可信角色和身份不能由用户文本自行指定。输入前检查类型、必选键及长度。用字典一次扫描统计角色，n 条消息 O(n)，额外空间取决于角色种类。

### 先预测，再看答案

**问题：** 为什么改动复制后的消息会影响原历史？h=[{"role":"user","content":"a"}]，h2=h[:]，修改 h2[0]["content"]="b"，预测结果。

<details><summary>完整参考解析</summary>

两者内容均为 b，内部字典共享引用。重新构造校验后的记录或 deepcopy 可消除别名，但复制不是信任边界。分别测试缺失角色、多余键、错误类型和伪造 system 角色。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
import json

def parse_message(raw: str) -> dict:
    try:
        obj = json.loads(raw)
    except (TypeError, json.JSONDecodeError) as exc:
        raise ValueError("invalid JSON") from exc
    if not isinstance(obj, dict) or set(obj) != {"role", "content"}:
        raise ValueError("invalid fields")
    if obj["role"] != "user" or not isinstance(obj["content"], str) or not obj["content"].strip():
        raise ValueError("invalid message")
    return {"role": "user", "content": obj["content"].strip()}
```

</details>

```bash
python scripts/check.py 01-python-data
python scripts/check.py 01-python-data --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

入口构造不可变规范消息：先校验允许角色和内容再构造新记录，JSON 解码前限制字节数，外部身份不从模型记录取得。比较畸形输入拒绝和合法往返；整条拒绝，不能把畸形内容默认为策略。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
