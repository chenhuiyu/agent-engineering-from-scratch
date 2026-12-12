# Python basics

[中文版](python-basics.zh-CN.md) · [Back to Python foundations](../foundations/01-python.md)

This page is the on-ramp to [Python foundations](../foundations/01-python.md). It explains the prerequisites that page assumes, in plain language, one idea at a time. Each idea gets a tiny example you can run. If a concept here already feels obvious, skip it — the foundations page is where the course really starts.

## What a program is

A program is a list of instructions the computer follows top to bottom. You write the instructions in a file, say `hello.py`, and run them:

```bash
python3 hello.py
```

If the computer prints what you expected, the instructions were right. If it prints an error, read the last line of the error first — that is usually the actual complaint.
![The building blocks of a program: variables, functions, lists and dicts, JSON, errors and tests](../diagrams/mermaid/basics-python-basics-1.svg)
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


## What a variable is

A variable is a name stuck to a value. Think of a label on a box: the label is the name, the box holds the value, and you can peel the label off and stick it on a different box later.

```python
name = "Yvette"   # the name `name` now refers to the text "Yvette"
count = 3         # the name `count` now refers to the number 3
count = count + 1 # now `count` refers to 4; the old 3 is forgotten
print(name, count)  # prints: Yvette 4
```

Two things beginners trip on. First, `=` means "bind this name to that value", not "these two things are equal" — equality is `==`. Second, a name can only refer to one value at a time; assigning again replaces the old binding.
![`=` binds a name to a value; `==` asks whether two things are equal](../diagrams/mermaid/basics-python-basics-3.svg)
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


## What a function call is

A function is a named, reusable chunk of instructions. Calling it means: hand it some inputs (arguments), let it run, and take back its output (return value). You have already used one: `print("hi")` calls the function named `print` with the argument `"hi"`.

```python
def double(n):
    return n * 2

result = double(21)  # call double with 21, get 42 back
print(result)        # prints: 42
```

`def` defines the function; the name in parentheses (`n`) is a placeholder for whatever argument arrives; `return` hands a value back to the caller. A function that returns nothing returns the special value `None`. In this course, a "tool" an agent calls is just a function like this one, reached over HTTP instead of directly.
![A function call: the caller hands over 21, double returns 42](../diagrams/mermaid/basics-python-basics-2.svg)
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


## What a list and a dict are

A list is an ordered row of values, indexed from 0. A dict is a set of labelled drawers: you ask for a value by its label (key), not by position.

```python
messages = ["hello", "where is my order?"]  # a list; messages[0] is "hello"
order = {"id": "A100", "status": "shipped"}  # a dict; order["id"] is "A100"
order["status"] = "delivered"  # change the value in the "status" drawer
print(len(messages), order["id"])  # prints: 2 A100
```

A list keeps order — that is why an agent's conversation history is a list. A dict gives instant lookup by name — that is why a tool's arguments travel as a dict.

## What a JSON object is

JSON is a way to write data as text so that different programs can exchange it. A JSON object is a dict written in text form, with double quotes around keys and strings:

```json
{"order_id": "A100", "quantity": 3}
```

That text is not yet a Python dict — it is a string of characters. `json.loads` turns the text into a real dict you can use; `json.dumps` turns a dict back into text. JSON has only six kinds of values: objects, arrays, strings, numbers, `true`/`false`, and `null`. Python's `True`, `False` and `None` become `true`, `false` and `null` when converted. The foundations page explains why parsing JSON is only the first step, and why a well-formed JSON object can still ask for something forbidden.

```python
import json
text = '{"order_id": "A100", "quantity": 3}'
data = json.loads(text)          # text -> dict
assert data["quantity"] == 3
print(json.dumps(data))          # dict -> text again
```

## What an error is

When Python cannot do what you asked, it raises an exception and stops, printing a traceback. The last line names the problem; the lines above it show where it happened.

```text
>>> int("abc")
ValueError: invalid literal for int() with base 10: 'abc'
```

`ValueError` is Python saying "I understood the instruction, but this value makes no sense for it." Other common ones: `KeyError` (a dict has no such key), `TypeError` (the wrong kind of value, like adding a string to a number), `FileNotFoundError` (no such file). Errors are information, not failure — in this course you will learn to catch the ones you can handle and let the rest surface loudly, because a silently swallowed error is how an agent ends up acting on invented data.

## What a test is

A test is a small program that checks a claim about your code, and fails loudly if the claim is false. The simplest test is an `assert` statement: `assert 2 + 2 == 4` passes silently and `assert 2 + 2 == 5` raises an error. The course uses Python's built-in `unittest` module so that many small checks can run together with one command:

```bash
python3 -m unittest discover -s lessons/01-python-data -p 'test_lab.py' -v
```

You will write tests before you trust any agent code, because the agent runs unattended and a test is the only witness that the code did what you meant.

## Where to go next

- [Python foundations](../foundations/01-python.md) — the full reading; everything here is assumed from the first section on.
- [Python tutorial](https://docs.python.org/3/tutorial/) — the official tutorial, about two hours, and the best next step if this page felt too fast.
