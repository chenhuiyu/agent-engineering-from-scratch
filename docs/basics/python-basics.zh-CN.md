# Python 基础

[English](python-basics.md) · [回到 Python 工程基础](../foundations/01-python.zh-CN.md)

本页是 [Python 工程基础](../foundations/01-python.zh-CN.md) 的入门台阶，用大白话逐个讲清那篇讲义默认的前置知识。每个概念配一个能直接运行的小例子。如果某个概念你已经觉得显然，跳过它——课程真正开始的地方是基础讲义。

## 程序是什么

程序是计算机自上而下执行的一列指令。你把指令写进文件，比如 `hello.py`，再运行它：

```bash
python3 hello.py
```

如果计算机打印出你预期的内容，指令就是对的。如果打印错误，先读错误的最后一行——那通常是真正的抱怨。
![程序的积木：变量、函数、列表与字典、JSON、错误与测试](../diagrams/mermaid/basics-python-basics-1.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart LR
    A["Program<br/>hello.py"] --> B["Variables<br/>name, count"]
    B --> C["Functions<br/>double(n)"]
    C --> D["Lists and dicts<br/>messages, order"]
    D --> E["JSON<br/>text in, dict out"]
    E --> F["Errors and tests<br/>catch, assert"]
```
</details>


## 变量是什么

变量是贴在值上的名字。想象标签贴在盒子上：标签是名字，盒子里装着值，之后你可以把标签撕下来贴到另一个盒子上。

```python
name = "Yvette"   # 名字 `name` 现在指代文本 "Yvette"
count = 3         # 名字 `count` 现在指代数字 3
count = count + 1 # 现在 `count` 指代 4；旧的 3 被遗忘了
print(name, count)  # 打印：Yvette 4
```

新手常栽在两点上。第一，`=` 的意思是“把这个名字绑定到那个值”，不是“这两样东西相等”——相等是 `==`。第二，一个名字同一时间只能指代一个值；重新赋值会替换旧的绑定。
![`=` 把名字绑定到值；`==` 问两样东西是否相等](../diagrams/mermaid/basics-python-basics-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TB
    subgraph Wrong["Wrong reading"]
        W["count = count + 1<br/>means 3 equals 4?"]
    end
    subgraph Right["Right reading"]
        R["count = count + 1<br/>rebind count to 4"]
    end
    Wrong -.-> Right
```
</details>


## 函数调用是什么

函数是一段命名的、可复用的指令块。调用它就是：递给它一些输入（参数），让它运行，再拿回它的输出（返回值）。你已经用过一个：`print("hi")` 就是调用名为 `print` 的函数，参数是 `"hi"`。

```python
def double(n):
    return n * 2

result = double(21)  # 用 21 调用 double，拿回 42
print(result)        # 打印：42
```

`def` 定义函数；括号里的名字（`n`）是到达的参数的占位符；`return` 把值交还给调用方。没有返回值的函数返回特殊值 `None`。本课程里 agent 调用的“工具”就是这样的函数，只不过是通过 HTTP 而不是直接调用。
![一次函数调用：调用方递入 21，double 返回 42](../diagrams/mermaid/basics-python-basics-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
sequenceDiagram
    participant Caller
    participant F as double(n)
    Caller->>F: call with 21
    F->>F: compute n * 2
    F->>Caller: return 42
    Caller->>Caller: result = 42
```
</details>


## 列表与字典是什么

列表是一排有序的值，从 0 开始编号。字典是一组带标签的抽屉：按标签（键）而不是按位置取值。

```python
messages = ["hello", "where is my order?"]  # 列表；messages[0] 是 "hello"
order = {"id": "A100", "status": "shipped"}  # 字典；order["id"] 是 "A100"
order["status"] = "delivered"  # 改写 "status" 抽屉里的值
print(len(messages), order["id"])  # 打印：2 A100
```

列表保留顺序——所以 agent 的对话历史是列表。字典按名字即时查找——所以工具的参数以字典形式传递。

## JSON 对象是什么

JSON 是一种把数据写成文本、供不同程序交换的格式。JSON 对象就是写成文本形式的字典，键与字符串用双引号包起来：

```json
{"order_id": "A100", "quantity": 3}
```

这段文本还不是 Python 字典——它只是一串字符。`json.loads` 把文本变成真正能用的字典；`json.dumps` 把字典变回文本。JSON 只有六种值：对象、数组、字符串、数字、`true`/`false` 和 `null`。Python 的 `True`、`False`、`None` 转换后变成 `true`、`false`、`null`。基础讲义会解释为什么解析 JSON 只是第一步，以及为什么一个格式良好的 JSON 对象仍可能请求被禁止的事。

```python
import json
text = '{"order_id": "A100", "quantity": 3}'
data = json.loads(text)          # 文本 -> 字典
assert data["quantity"] == 3
print(json.dumps(data))          # 字典 -> 文本
```

## 错误是什么

Python 做不到你要求的事时，会抛出异常并停下来，打印一段 traceback。最后一行说清问题；上面的行指出问题发生的位置。

```text
>>> int("abc")
ValueError: invalid literal for int() with base 10: 'abc'
```

`ValueError` 是 Python 在说“我听懂了指令，但这个值对它没有意义”。其他常见的：`KeyError`（字典没有这个键）、`TypeError`（值的种类不对，比如字符串加数字）、`FileNotFoundError`（没有这个文件）。错误是信息，不是失败——本课程会教你捕获能处理的那部分，让其余的大声暴露出来，因为被悄悄吞掉的错误正是 agent 按编造的数据行动的途径。

## 测试是什么

测试是一段小程序，检查关于你代码的一个断言，断言为假时大声失败。最简单的测试是 `assert` 语句：`assert 2 + 2 == 4` 静默通过，`assert 2 + 2 == 5` 抛错。课程用 Python 内置的 `unittest` 模块，让许多小检查用一条命令一起跑：

```bash
python3 -m unittest discover -s lessons/01-python-data -p 'test_lab.py' -v
```

在信任任何 agent 代码之前你都要先写测试，因为 agent 是无人值守运行的，测试是你代码按你意思行事的唯一见证。

## 下一步去哪

- [Python 工程基础](../foundations/01-python.zh-CN.md)——完整讲义；从第一节起默认你掌握本页内容。
- [Python 教程](https://docs.python.org/zh-cn/3/tutorial/)——官方教程，约两小时；如果本页感觉太快，这是最好的下一步。
