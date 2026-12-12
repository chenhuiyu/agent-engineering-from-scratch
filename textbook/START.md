# Start with no programming experience

[中文](START.zh-CN.md) · [Course home](../README.md)

You do not need to know Transformers, vector databases or agent frameworks. First make a computer reliably do one small thing; then learn how a model proposes that action. Advanced sections are optional on the first pass.

## Step 0: Install and open a terminal

Install Python 3.11+ from [python.org](https://www.python.org/downloads/). Open PowerShell on Windows or Terminal on macOS/Linux. A terminal accepts commands; it is not a Python editor.

```bash
python --version
```

If missing, try python3 on macOS/Linux or py -3 on Windows. Use whichever interpreter works in later commands. Download the repository using GitHub Code → Download ZIP and extract it, or install Git and run:

```bash
git clone https://github.com/chenhuiyu/agent-engineering-from-scratch.git
cd agent-engineering-from-scratch
python -m textbook.zero
```

Expect Hello, Ada and {'user': 2}. If Python cannot find textbook, check that your current folder contains the textbook directory. No API key, paid model or GPU is required.

## Step 1: Values, variables and functions

```python
name = "Ada"
print(name)
count = 2
print(count + 3)

def add(a, b):
    return a + b

print(add(2, 3))
```

Quotes mark strings; integers need no quotes. Assignment binds a name to a value. print displays the result. def defines a function with inputs a and b, and return gives its output. Indentation is syntax. Change count to 10 and predict the output. Try two strings instead of numbers and explain how + behaves.

## Step 2: Conditions, lists, dictionaries and loops

```python
messages = [
    {"role": "user", "content": "hi"},
    {"role": "tool", "content": "result"},
]
for message in messages:
    if message["role"] == "user":
        print(message["content"])
```

Lists preserve order; dictionaries find values by key; for iterates; if decides whether to execute. Expect only hi. Add a third user message. Open count_roles in [zero.py](zero.py) and trace counts from {} to {"user":1} to {"user":1,"tool":1}. get(role,0) returns zero when the key is absent.

## Step 3: Errors and tests

```python
def divide(a, b):
    if b == 0:
        raise ValueError("zero denominator")
    return a / b

assert divide(6, 2) == 3
```

raise rejects invalid input explicitly; assert is useful in learning/testing, not production authorization. Run python -m unittest textbook.test_zero -v. Read each test input and expectation, then follow JSON parsing and validation in safe_message. Deliberately change +1 in count_roles to +2, watch the test fail, then restore it. This is the smallest debugging loop.

## Step 4: Build your first agent intuition

A traditional program has code-defined steps. An agent lets a model propose a next step; software checks and executes it, observes results and repeats. The model is a proposal component, not an authorization system or a guarantee of truth. An agent does not require multiple agents, RAG or persistent memory.

Start with [01 Python](../lessons/01-python-data/README.md), [02 HTTP](../lessons/02-http-pagination/README.md), [04 LLM basics](../lessons/04-llm-foundations/README.md), [05 tools](../lessons/05-tool-calling/README.md), [06 loop](../lessons/06-agent-loop/README.md). On your first pass read the core lesson and textbook intuition/code sections. When you can write a bounded loop and explain inputs/outputs, proceed to probability and derivations.

## Learn math when it becomes necessary

- Probability is a number from 0 to 1; independent event probabilities multiply. Start with [sampling](../lessons/18-sampling/README.md) then [entropy/KL](../lessons/67-information-theory/README.md).
- A vector is a list of numbers; dot product sums elementwise products. Read [cosine](../lessons/68-cosine-geometry/README.md) before RAG.
- exp and log are inverses; logs turn products into sums. Read [NLL](../lessons/66-masked-nll/README.md) before PPO/DPO.
- A gradient describes local change in output as input changes. Begin with [REINFORCE](../lessons/52-reinforce-bandit/README.md) before policy gradients.

When a symbol is unfamiliar, find the worked numerical example first. Learn just the needed math, then return to the engineering problem. The [official Python tutorial](https://docs.python.org/3/tutorial/) provides further beginner exercises.

## Readiness check

Run Python independently, explain a function, count message roles with a loop, interpret a failing test and explain the difference between a model proposal and actual tool authority. You do not need to know RL or distributed systems yet.
