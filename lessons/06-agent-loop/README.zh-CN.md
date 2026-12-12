# Agent Loop 与终止条件

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/06-agent-loop/notebook.ipynb)

[English](README.md) · [课程主页](../../README.zh-CN.md)

![Agent 循环](../../docs/diagrams/agent-loop.svg)
*图：Agent 循环——每次迭代消耗预算，以明确的停止条件结束。*


## 从普通程序到 Agent：为什么需要一个循环？

你可能已经写过一个函数：输入订单号，查询数据库，再返回订单状态。这是普通程序，路径由程序员提前写好。如果用户的问题变成“我的订单有没有发货？如果没有，告诉我还能不能取消”，程序需要根据查询结果选择不同的下一步。可以写更多 if，但当任务种类、工具和上下文变多，固定流程越来越难覆盖全部路径。Agent 的一个基本思路是让模型参与下一步决策，让程序负责状态、权限和终止。

**循环（Loop）** 是重复运行同一段逻辑。**状态（State）** 是此时已知的任务、观察和剩余预算。**策略（Policy）** 根据状态提出动作。**环境（Environment）** 是动作作用的地方，比如数据库的假副本。**观察（Observation）** 是执行后拿到的结果，可能成功、失败或未知。先理解这五个词，再去学习 ReAct、Planner、Harness，否则框架的抽象会掩盖底层程序。

### 1. 一次订单查询的完整轨迹

![彩色执行轨迹：两次决策、一次工具调用](../../docs/diagrams/textbook/06-loop-trace.zh-CN.svg)

**图 6.1.** 统一语义配色的机制示意；详见相应教材中的完整图注。

在这个例子里设置最多 3 次模型决策。第一次模型看到空历史并选择 lookup(A100)。运行时校验后调用工具，得到 shipped，并将这条观察加入历史。第二次模型看到 shipped，选择 final，返回订单已发货。剩余一次预算没有使用。注意：步数不是工具调用数，本例是 2 次模型决策和 1 次工具调用。预算耗尽前如果模型还没有给出合法 final，就不能假装成功。

| 步骤 | 调用前历史 | 模型提议 | 环境结果 | 剩余决策 |
|---|---|---|---|---:|
| 0 | [] | 无 | 无 | 3 |
| 1 | [] | lookup(A100) | shipped | 2 |
| 2 | [lookup, shipped] | final | 不再调用工具 | 1 |

这里的模型可以暂时用一个 Python 函数代替。这样任何读者无需账号、GPU 或 API Key 就能看到 Agent Loop 的全部控制逻辑。真正的 LLM 只是在之后替换决策函数；工具调用、状态管理和权限检查不应随模型替换而消失。

### 2. 从零实现并逐行理解

下面忠实保留基础实验的接口：run(model, tool, max_steps) 返回答案及轨迹。工具本身假设由可信网关保护；这个小循环没有独立授权或重试实现。

```python
import copy

def run(model, tool, max_steps=5):
    events = []
    for _ in range(max_steps):
        action = model(copy.deepcopy(events))
        if not isinstance(action, dict):
            raise RuntimeError("invalid action")
        if set(action) == {"final"} and isinstance(action["final"], str):
            return action["final"], events
        if (set(action) != {"tool", "args"}
            or not isinstance(action["tool"], str)
            or not isinstance(action["args"], dict)):
            raise RuntimeError("invalid action")
        result = tool(action["tool"], action["args"])
        events.append({"action": action, "result": result})
    raise RuntimeError("step budget exhausted")
```

events 是一个列表，用来保存动作和结果。range(max_steps) 在循环入口给出严格上界，即便策略永远不停止，循环也不会无限调用模型。copy.deepcopy 复制嵌套历史，避免模型适配器通过修改输入引用破坏已有轨迹；但这不构成安全沙箱，仍应限制观察尺寸和对返回对象的后续修改。检查 action 是字典后，先处理 final。return 会立刻退出函数，所以终态不再产生工具调用。其他提议必须恰好有 tool 和 args 两个键，缺失、多余或类型错误均失败。tool 接收名字与参数，结果追加到 events，下一次模型才能看到它。

你可以用下面这个极小的模型与工具运行它：

```python
def model(history):
    if not history:
        return {"tool": "lookup", "args": {"order": "A100"}}
    return {"final": "Order " + history[-1]["result"]}

def tool(name, args):
    if name != "lookup" or args != {"order": "A100"}:
        raise ValueError("invalid request")
    return "shipped"

answer, events = run(model, tool, 3)
assert answer == "Order shipped"
assert len(events) == 1
```

这段代码不是训练神经网络，也不是用 LLM 做推理。它专门让我们验证运行时的行为。实际模型可能返回非法结构、重复查询或提前声称成功，所以测试不能只跑理想路径。

### 3. 从程序到状态机

将状态写成 s=(goal, history, remaining_budget, status)。状态机是用有限的状态类别和明确的转移规则描述系统行为的方式。RUNNING 状态可以接收一个工具提议，然后进入执行并返回 RUNNING；合法 final 则进入 SUCCESS；预算耗尽进入 BUDGET_EXHAUSTED；非法动作进入 INVALID_ACTION。生产里还需要 CANCELED、WAITING_APPROVAL 和 UNKNOWN_EFFECT 等状态。

| 事件 | 允许的转移 | 不变量 |
|---|---|---|
| 模型提议工具 | RUNNING → RUNNING | 预算减少；权限通过后才执行 |
| 合法 final | RUNNING → SUCCESS | 不再执行工具 |
| 非法结构 | RUNNING → INVALID_ACTION | 不执行该提议 |
| 预算耗尽 | RUNNING → BUDGET_EXHAUSTED | 不把未完成状态当成功 |
| 写后超时 | RUNNING → UNKNOWN_EFFECT | 先对账，不能盲目重试 |

形式化地，策略 π(a|s) 给出动作的条件分布，运行时根据动作和环境观察 o 执行转移 s'=T(s,a,o)。策略可以是随机的，但不变量应由可测试的程序维护。这个区分特别重要：生成 final 不代表真实任务完成。假设用户要求修改一个测试数据库，仅返回“已修改”不能当作成功，必须独立检查数据库终态和授权轨迹。

### 4. 预算、复杂度与错误累积

假设最多 H 次模型决策，每次工具调用最多一个，最多 H 次工具调用；如果最后一轮是 final，则实际工具调用最多 H−1。原 lab 每轮深拷贝增长的历史。如果每个事件平均大小为 b，则累计复制量大约为 b×(0+1+...+H−1)=O(bH²)，最终保留历史约 O(bH)。如果模型每轮还重新读取完整历史，输入 Token 也可能随步数呈二次增长，实际成本还包含模型、工具、输出与缓存策略。后面 Context Engineering 会解释如何选择证据，Harness 会解释如何持久化状态。

若把每一步正确率简化为独立的 p，H 步都正确的概率是 p^H。p=.95，H=20 时约 .358。这个数值不是对任何真实 Agent 的预测，因为现实错误往往相关，且有些错误可恢复，有些步骤不关键。它说明长任务需要反馈、验证、重规划和预算，而不是无限增加调用。

### 5. 什么是死循环？为什么重复不一定是错？

![对照合法轮询和停滞观察](../../docs/diagrams/textbook/06-failure.zh-CN.svg)

**图 6.2.** 统一语义配色的机制示意；详见相应教材中的完整图注。

假设工具 poll 每次查一个后台任务。第一次返回 pending，第二次 pending，第三次 ready。仅检查动作名称重复，会在第二次就失败；检查动作与观察同时重复，并设阈值 3，可以容许前两次 pending，在第三次观察仍不变时停止卡住的任务。但慢任务也可能连续三次 pending 然后成功，因此这种进展检测是启发式方法，不是数学上的死循环证明。

[research.py](research.py) 比较三种策略：仅步数预算、重复动作检测、动作加观察检测。它使用确定性假服务，输出成功、卡住或预算耗尽和调用次数。工程上要进一步考虑合理轮询间隔、服务提供的 Retry-After、总 deadline、观察归一化以及取消。工具抛异常时，基础 lab 让异常传播；生产应将失败分类为可重试、不可重试和副作用未知，不能不加区分地继续执行。

### 6. Workflow、Agent 与 Harness 的边界

Workflow 由代码定义主要路径，适合结构明确的任务；Agent 由策略动态选择下一步，适合需要观察后改变计划的任务；Harness 是运行它们的外围设施，负责状态、恢复、环境、预算与评估。这三者可以组合，并非三选一。先做可验证的最简单工作流，只有在真实需求需要灵活决策时才加入 Agent 循环。给简单订单查询加入多个 Agent 可能只增加成本和故障点。

## 习题与完整解析

### Q1 · 基础：计数

最多 5 次模型决策，前 3 次都调用工具，第 4 次 final。模型调用数、工具调用数、剩余决策分别是多少？

<details><summary>答案</summary>

模型调用 4 次，工具调用 3 次，剩余决策 1 次。final 本身也是一次模型决策，但 return 不调用工具。如果预算只有 3，则原实现前三步都执行工具后直接抛 step budget exhausted，没有第四次机会。

</details>

### Q2 · 手算：多步可靠性

独立假设下每步正确概率 .9，4 步全部正确概率多少？为什么不能直接用它估真实 Agent？

<details><summary>答案</summary>

.9×.9×.9×.9=.6561，即 65.61%。真实步骤共享模型和上下文，错误可能相关，某些步骤可恢复或不是必要条件。独立连乘仅是教学模型，不是实测可靠性。

</details>

### Q3 · 编程：实现原始循环并覆盖失败

加入非法动作、预算耗尽、final 后不执行工具的测试。

<details><summary>完整答案</summary>

第 2 节实现与 [solution.py](solution.py) 等价。下面是直接可运行的测试，假设 run 已定义：

```python
def never_call(*args):
    raise AssertionError("tool must not run")

assert run(lambda h: {"final": "done"}, never_call, 1) == ("done", [])
for policy in (lambda h: None, lambda h: {"tool": "lookup"}):
    try:
        run(policy, never_call, 2)
    except RuntimeError as exc:
        assert "invalid action" in str(exc)
    else:
        raise AssertionError("expected invalid action")
try:
    run(lambda h: {"tool": "poll", "args": {}}, lambda n,a: "pending", 2)
except RuntimeError as exc:
    assert "step budget exhausted" in str(exc)
else:
    raise AssertionError("expected budget error")
```

never_call 是一个测试替身，一旦调用就证明控制流违反了契约。最后一条测试即使工具正常返回，也必须有界终止。

</details>

### Q4 · 进阶：轮询与预算

怎样避免合法轮询被误判死循环？同时限制时间、Token、费用及工具调用次数。

<details><summary>参考答案</summary>

[research.py](research.py) 中 run 使用动作与观察对检测停滞，合法 pending,pending,ready 不应在第二次停止；无限 pending 则第三次停止。这是最小可运行答案。生产可以在统一 ledger 中保存 remaining_steps、remaining_tool_calls、token 上限、费用预留和 monotonic deadline；每次模型/工具调用前检查并原子预留，返回后结算。等待时间也消耗 deadline。写后超时进入 unknown-effect，由稳定 ID 查询回执；取消需要传播给未完成任务。阈值可在含慢成功、永久 pending、失败恢复的固定样例上调参，报告误停率和调用数，不能只最小化调用。

</details>

### Q5 · 专家：设计评估与生产决策

如何证明新版循环比旧版更好？

<details><summary>参考方案与局限</summary>

冻结任务集，覆盖一次成功、多步任务、非法提议、慢轮询、永不完成和工具异常。为每题记录预期环境终态、允许工具和步数上限。用相同模型、工具和预算比较只限步数与进展检测方案，记录终态成功率、误停率、平均工具调用、超期和越权副作用。对随机模型按相同任务配对比较，记录种子和版本。设计选择：简单工作流优先；对需要动态反馈的任务启用有界循环；出现未知效果暂停对账。这个假实验只能验证控制机制，不代表真实模型质量，生产还要做并发、恢复及线上 SLO 检验。

</details>

## 原始实验与原图（补充参考）

### 1. 原理与基础知识

Workflow 的路径主要由代码指定；Agent 根据观察动态选择动作。Agent Loop 是一个状态机：模型提出动作、runtime 校验、工具执行、观察加入历史、再次决策。每一步消耗预算，终止条件必须明确。

图：Agent 循环——每次迭代消耗预算，以明确的停止条件结束。

![Agent Loop 与终止条件 — 图表](../../docs/diagrams/localized/06-agent-loop.zh-CN.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Observe"] --> B["Decide"]
    B --> C["Final answer?"]
    C -->|"yes"| D["Stop"]
    C -->|"no"| E["Budget left?"]
    E -->|"no"| F["Stop, budget spent"]
    E -->|"yes"| G["Act"]
    G --> H["New observation"]
    H --> B
```
</details>

### 2. 工程案例与运行机制

订单查询 Agent 第一步提出 lookup，工具返回状态，第二步输出答案。异常动作、循环、预算耗尽都必须有可观测的失败结果。

图：每个出口都是显式的：最终答案返回，动作畸形或预算耗尽抛 RuntimeError，重复动作触发卡死检测。

![Agent Loop 的失败出口 — 图表](../../docs/diagrams/localized/06-agent-loop-2.zh-CN.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["run model, tool, max_steps 5"] --> B["Model returns final?"]
    B -->|"yes"| C["Return answer, events"]
    B -->|"no"| D["Malformed action?"]
    D -->|"yes"| E["RuntimeError"]
    D -->|"no"| F["Steps left?"]
    F -->|"no"| E
    F -->|"yes"| G["Call tool, record event"]
    G --> H["Same action repeated?"]
    H -->|"yes"| I["Stuck loop: repeated-action detector"]
    H -->|"no"| B
    J["Tool exception"] --> K["Propagates to caller"]
```
</details>

### 3. 动手实验

实现 run(model,tool,max_steps=5)。model 接收历史，返回 {final: string} 或 {tool: name,args: dict}。返回 (answer,events)，非法动作或超步数抛 RuntimeError。

先阅读 [exercise.py](exercise.py) 与 [test_lab.py](test_lab.py)，写下输入、输出、不变量和错误路径，再实现练习。不要先复制答案。

```bash
python scripts/check.py 06-agent-loop --exercise
```

完成后对照 [solution.py](solution.py)，解释每个分支存在的原因。

### 4. 进阶作业

区分合法轮询与死循环；加入总时间、token、费用和最大工具调用预算；对工具失败设计恢复策略。

### 5. 验收与面试

- 给出正常、边界、失败各一个例子并新增测试。
- 解释这个实现的时间与空间复杂度、适用范围与生产缺口。
- 写一份简短设计决策记录：方案、替代方案、代价、监控指标。

### 6. 延伸学习


- [Building effective agents](https://www.anthropic.com/research/building-effective-agents)
- [ReAct paper](https://arxiv.org/abs/2210.03629)
- [A practical guide](https://openai.com/business/guides-and-resources/a-practical-guide-to-building-ai-agents/)

## 运行

两种运行方式：在仓库根目录用 `python scripts/check.py 06-agent-loop` 本地运行，或点击顶部的 **Open in Colab** 徽章直接在浏览器里运行交互式笔记本，无需配置。笔记本画出智能体循环的步骤时间线，以及每步的 token 预算消耗。

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

模型提议动作、运行时校验、工具产观察、有界循环选下一步。状态是任务/历史/预算/终态；Final 停工具却不证明环境成功。真实状态授权置于生成推理之外。

### 先预测，再看答案

**问题：** 三次轮询 pending,pending,ready。只检测动作重复为何错？检测动作观察对仍有何限制？

<details><summary>完整参考解析</summary>

仅动作在未来观察变化前误停。动作观察对阈值3容许两次 pending，却误停三次 pending 后 ready。是进展启发式非证明，仍需硬步数/deadline。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
import copy

def run(model, tool, max_steps=5):
    events = []
    for _ in range(max_steps):
        action = model(copy.deepcopy(events))
        if not isinstance(action, dict): raise RuntimeError("invalid action")
        if set(action) == {"final"} and isinstance(action["final"], str):
            return action["final"], events
        if set(action) != {"tool", "args"} or not isinstance(action["tool"], str) or not isinstance(action["args"], dict):
            raise RuntimeError("invalid action")
        result = tool(action["tool"], action["args"])
        events.append({"action": action, "result": result})
    raise RuntimeError("step budget exhausted")
```

</details>

```bash
python scripts/check.py 06-agent-loop
python scripts/check.py 06-agent-loop --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

冻结快成功、慢成功、永不就绪及工具失败样例。同预算比仅预算、仅动作、进展检测。报真终态成功、误停、调用；未知副作用对账不盲重试。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
