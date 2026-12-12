# 从没有写过代码开始

[English](START.md) · [课程首页](../README.zh-CN.md)

你不需要先知道 Transformer、向量数据库或 Agent 框架。先学会让电脑可靠地执行一件小事，再理解模型如何选择这件事。本书的高级内容不是必修的第一遍阅读。

## 第 0 步：安装和打开终端

在 [Python 官网](https://www.python.org/downloads/) 安装 Python 3.11 或更高版本。Windows 打开 PowerShell，macOS/Linux 打开 Terminal。终端是输入文字命令的地方，不是 Python 代码编辑器。输入：

```bash
python --version
```

如果命令不存在，macOS/Linux 试 `python3 --version`，Windows 试 `py -3 --version`；后续命令使用能工作的解释器。通过 GitHub Code → Download ZIP 下载仓库并解压，或安装 Git 后运行：

```bash
git clone https://github.com/chenhuiyu/agent-engineering-from-scratch.git
cd agent-engineering-from-scratch
python -m textbook.zero
```

应看到 `Hello, Ada` 和 `{'user': 2}`。如果提示 No module named textbook，检查当前目录是否包含 textbook 文件夹。不需要 API Key、GPU 或付费模型。

## 第 1 步：值、变量和函数

```python
name = "Ada"
print(name)
count = 2
print(count + 3)
```

字符串用引号，整数不需要引号。变量名引用一个值，等号表示赋值。print 把结果输出到屏幕。尝试把 count 改为 10，预测结果再运行。

```python
def add(a, b):
    return a + b

print(add(2, 3))
```

def 定义函数，a/b 是输入，return 是输出。缩进属于 Python 语法。函数被调用才运行。将两数改为字符串，观察 + 的含义变化。

## 第 2 步：条件、列表、字典、循环

```python
messages = [
    {"role": "user", "content": "hi"},
    {"role": "tool", "content": "result"},
]
for message in messages:
    if message["role"] == "user":
        print(message["content"])
```

列表保存顺序，字典用键找值，for 逐项执行，if 决定是否执行。这里应只输出 hi。加入第三条 user 消息，预测输出。打开 [zero.py](zero.py) 中的 count_roles，逐行追踪 counts 从 {} 变成 {"user":1} 再到 {"user":1,"tool":1}。get(role,0) 表示键缺失时用 0。

## 第 3 步：错误和测试

```python
def divide(a, b):
    if b == 0:
        raise ValueError("zero denominator")
    return a / b

assert divide(6, 2) == 3
```

raise 明确拒绝非法输入；assert 用于教学和测试，不是生产授权。运行 `python -m unittest textbook.test_zero -v`。读测试的输入、预期输出与错误情况，再理解 safe_message 中 JSON 的解析与校验。故意把 count_roles 的 +1 改成 +2，运行测试观察失败，之后恢复。这就是最小的调试循环。

## 第 4 步：先建立 Agent 直觉

传统程序：你写好每一步。Agent：模型提议下一步，程序决定是否允许并执行，观察结果再提议。模型像一个能建议行动的组件，不是权限系统，也不保证建议真实。一个 Agent 不必是多 Agent，也不一定需要 RAG 或长期记忆。

先学习 [第 01 课](../lessons/01-python-data/README.zh-CN.md)、[第 02 课](../lessons/02-http-pagination/README.zh-CN.md)、[第 04 课](../lessons/04-llm-foundations/README.zh-CN.md)、[第 05 课](../lessons/05-tool-calling/README.zh-CN.md)、[第 06 课](../lessons/06-agent-loop/README.zh-CN.md)。第一次只阅读主讲义及教材的直觉/代码部分。能写一个有界循环并解释输入输出后，再学习概率与数学推导。

## 数学不必一口气学完

- 概率：0 到 1 的事件可能性；独立事件概率相乘。先读 [采样](../lessons/18-sampling/README.zh-CN.md)，再读 [熵与 KL](../lessons/67-information-theory/README.zh-CN.md)。
- 向量：一串数，点积为对应项乘积之和；先读 [余弦](../lessons/68-cosine-geometry/README.zh-CN.md) 再读 RAG。
- 指数与对数：exp/log 互逆；概率相乘转为 log 相加；先读 [NLL](../lessons/66-masked-nll/README.zh-CN.md) 再读 PPO/DPO。
- 梯度：输入改变一点时输出变化率；先看 [REINFORCE](../lessons/52-reinforce-bandit/README.zh-CN.md) 再进入策略梯度。

不认识一个符号时，先找手算例子。每次只学需要的数学，再回到具体工程问题。完整的官方入门练习：[Python Tutorial](https://docs.python.org/3/tutorial/)；若英语有障碍可切换官方中文文档。

## 验收

能独立运行 Python、解释一个函数、用循环统计消息、读懂一个失败测试，并说明模型提议与实际工具权限的差别。满足这些即可开始，不要求提前学会 RL 或分布式系统。
