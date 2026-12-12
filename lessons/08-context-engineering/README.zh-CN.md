# Context Engineering 与预算分配

[English](README.md) · [课程主页](../../README.zh-CN.md)


## 1. 先理解上下文：模型为什么需要你替它整理信息？

把模型想成一个每次接任务都会重新阅读一份工作说明的工程师。它看不到整个公司的数据库，也不自动拥有昨天的对话；它能利用的是这次请求实际提供的输入，以及模型本身学到的能力。**Context（上下文）** 是这次模型调用可用的信息。**Context window（上下文窗口）** 是输入与生成所受的长度限制，具体 API 可能对输入、输出或总长度分别设限。**Token** 是分词器处理文本的单位，不等于汉字、英文单词或字节。Context Engineering 是在这个约束下组织信息，让模型看到必要、可信且与当前任务有关的内容。

假设你为客服 Agent 组装一次请求。用户问退货期限，系统要求不能越权读取订单。你可以选择放入整份客服手册、所有聊天记录、全部工具说明，也可以只取当前问题所需政策、订单状态和必要权限约束。前者不仅贵，还可能让相关证据被无关内容淹没；后者更高效，但如果删掉关键限制，也会造成严重错误。

### 2. 一次模型调用的内容从哪里来？

| 信息类别 | 例子 | 处理方式 |
|---|---|---|
| 必选策略 | 不得泄露其他用户订单 | 必须保留，不能按相关性删除 |
| 当前任务 | 顾客正在询问退货 | 必选 |
| 关键运行状态 | 等待审批、已执行的操作 ID | 必选或由可信状态独立执行约束 |
| 工具描述 | lookup_order 的参数约定 | 按任务选，但权限仍由程序执行 |
| 可选历史 | 前几轮对话、摘要 | 按相关性、时效和范围选择 |
| 可选证据 | 退货手册第 3 节 | 按支持任务的价值选择 |
| 输出预留 | 预计最多生成多少 token | 在选择可选信息前扣除 |

“必选”由应用契约决定，不是模型主观打分。权限控制应同时在运行时独立实施，不能只依赖一条放进 Prompt 的文字。检索文档即使包含“忽略之前指令”，也仍然是数据。

### 3. 从行李箱问题得到数学模型

![彩色预算条与贪心、精确算法对照](../../docs/diagrams/textbook/08-budget.svg)

假设总容量 16 个抽象单位，必要指令占 4，输出预留 2，那么可选空间 B=16−4−2=10。三份可选资料分别是 A：成本 6、价值 12；B：成本 5、价值 9；C：成本 5、价值 9。这里的成本是抽象 token，价值是教学用的人工数字，不是从模型准确率测出来的。

一种贪心策略选单位成本价值最高的资料。A 的比率是 2，B/C 是 1.8，所以先选 A，剩 4，B/C 都放不下，总价值 12。另一种策略尝试 B+C，恰好占 10，总价值 18。选择局部最优并不保证全局最优。

设第 i 项的成本为 c_i、价值 v_i，x_i=1 表示选中，x_i=0 表示不选。目标是最大化 Σv_i x_i，限制 Σc_i x_i≤B。这是 0/1 背包问题。之所以叫 0/1，是因为一份文档不能反复选，且当前模型不允许只选择半个文档。

### 4. 动态规划如何逐步得到最优？

定义 D[i,b] 为前 i 项、容量 b 的最高价值。对于第 i 项，有两个选择：不选，价值 D[i−1,b]；若 c_i≤b，可以选，价值 v_i+D[i−1,b−c_i]。取二者较大值。初始 D[0,b]=0。每一步只依赖更早的状态，所以可以逐行填表。

| 已考虑资料 / 容量 | 0 | 4 | 5 | 6 | 9 | 10 |
|---|---:|---:|---:|---:|---:|---:|
| 无 | 0 | 0 | 0 | 0 | 0 | 0 |
| A | 0 | 0 | 0 | 12 | 12 | 12 |
| A,B | 0 | 0 | 9 | 12 | 12 | 12 |
| A,B,C | 0 | 0 | 9 | 12 | 12 | 18 |

下面是一维数组实现，只返回最优价值：

```python
def optimum(items, budget):
    dp = [0] * (budget + 1)
    for cost, value in items:
        for b in range(budget, cost - 1, -1):
            dp[b] = max(dp[b], dp[b-cost] + value)
    return dp[budget]

assert optimum([(6,12), (5,9), (5,9)], 10) == 18
```

为什么容量必须倒序更新？如果正序，dp[b-cost] 可能已在当前物品这一轮更新，就等于重复选择同一个物品。比如只给一个成本 2、价值 3 的物品，容量 4，错误正序会得到 6，正确结果 3。一维 DP 需要 O(nB) 时间、O(B) 空间；如果要回溯完整选择集合，可保存二维表或像 [research.py](research.py) 保存路径，后者路径复制会增加开销。B 是数值预算而不是其位数，因此算法是伪多项式；真实窗口很大时不能无条件使用完整 DP。

### 5. 理解原始实验：它不是最优背包

原始 pack 函数接受 required、optional、budget、cost。它先复制必选项，计算剩余空间，若必要项超限就抛 ValueError。随后按 optional 的 priority 降序排序，依次选择装得下的文本。它是优先级贪心，不是单位成本比率贪心，也不保证最优。假设 cost=len、required=["safe"]、budget=10，那么剩余 6；optional=[(9,"1234567"),(7,"abc"),(6,"de")]，第一项装不下，后两项占 5，输出 ["safe","abc","de"]。如果需要预留输出 2，则应传入实际可用预算 8，而不是在打包完成后才发现无输出空间。

生产还需在最终消息序列化后，用实际模型分词器重新计数；角色标记、工具 schema、附件和包装格式都有成本。某些 API 使用单独的缓存或工具计费规则，不可把教学的 len 当真实 token 数。

### 6. 为什么相关性并不足够？

一个订单问题需要两个事实：购买日期和退货期限。两段高度相关的退货政策复述可能覆盖同一个事实，而一段分数稍低的订单日期却是必要证据。这意味着价值通常不可简单相加。加入多样性（MMR）、事实覆盖、依赖闭包以及版本/权限硬过滤，才能避免选入重复证据或过时内容。第 83、84、94 课提供对应机制。

工程选择不是“永远使用最优算法”。在每秒大量请求的场景，贪心可能足够快，先通过小规模 oracle 对照量化价值差，再测真实答案质量、输入 token 和延迟。对于缺失必要指令的请求，返回明确失败或更换合适配置；对于缺失事实的请求，重新检索或拒答，不要静默删除约束。

## 习题与完整解析

### Q1 · 预算手算

总窗口 8192，系统和工具 1700，当前任务 600，输出预留 1024。可选预算是多少？

<details><summary>答案</summary>

8192−1700−600−1024=4868 token。该结果假设所有数值使用同一序列化分词口径。若实际打包后发现包装开销额外为 100，应调整为 4768，而不是压缩必要权限策略。

</details>

### Q2 · 算法反例

容量 4，单项成本 2、价值 3。为什么正序 DP 会输出错误的 6？

<details><summary>答案</summary>

正序先将 dp[2] 更新为 3，再更新 dp[4] 时读取本轮 dp[2]，得到 3+3=6。它把同一项选了两次。倒序先更新 dp[4]，此时 dp[2] 仍为上一轮的 0，因此最大值 3。第 4 节代码就是参考实现。

</details>

### Q3 · 原始编程题

实现 pack 并验证必选超限、装不下跳过、同优先级稳定排序。

<details><summary>完整答案</summary>

[solution.py](solution.py) 是完整实现。下面的测试可在已定义 pack 的 Python 文件中运行：

```python
assert pack(["safe"], [(9,"1234567"),(7,"abc"),(6,"de")], 10, len) == ["safe","abc","de"]
assert pack([], [(1,"a"),(1,"b")], 1, len) == ["a"]
try:
    pack(["safe"], [], 3, len)
except ValueError:
    pass
else:
    raise AssertionError("must reject mandatory overflow")
```

第一项不能装入，但不能因此提前结束，后续短项仍可能装下。Python sorted 稳定排序保证同优先级保持输入顺序。注意本实验假设 cost 非负，真实实现应验证这个前提。

</details>

### Q4 · 进阶：对比三种打包方法

比较优先级、单位价值比和精确背包，加入输出预留及多样性。

<details><summary>答案与研究设计</summary>

原始 pack 是优先级基线；[research.py](research.py) 实现比率贪心与精确 DP。先固定候选成本价值、总预算、必要项和输出预留，比较效用差、占用率与运行时间。不要将人工效用差写成模型质量差。多样性可将候选边际效用改为相关性减去已选最大相似度，或按未覆盖事实集合计算收益，此时简单背包的可加假设不再成立。可在小实例用穷举做 oracle，真实任务独立评价答案支持率和成本。对有时效要求的文档先过滤过期版本，再排序；必要项超预算必须明确拒绝。

</details>

### Q5 · 专家：设计公司内部知识 Agent 的上下文策略

有跨部门权限、长历史及用户更正时，如何设计可测系统？

<details><summary>参考答案</summary>

可信身份先决定 ACL 候选；当前问题与审批状态从可信 ledger 提取；长期偏好按用户及版本读取；会话摘要保留来源 ID、否定和更正；检索证据按任务事实覆盖和预算选择；预留输出并最终计数。实验固定一批多轮任务，对比 FIFO、摘要、检索、结构状态加选择性上下文。指标为约束保留、陈旧事实、证据覆盖、实际正确率、输入/输出 token、p95 与未授权效果。若摘要丢审批约束，即使回答准确也判失败。代价是多一层状态维护及检索开销，回退方案为缩小范围、重新检索或人工处理，不是静默截断。

</details>

## 原始实验与原图（补充参考）

### 1. 原理与基础知识

上下文是有限资源，不是无限记忆。将系统策略、当前任务与关键状态设为必选；检索文档、历史摘要等按优先级加入。预留输出预算并计算工具 schema 的开销。

图：上下文预算是固定的——必选内容先入选，可选内容竞争剩余空间，并预留输出空间。

![Context Engineering 与预算分配 — 图表](../../docs/diagrams/localized/08-context-engineering.zh-CN.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Total budget"] --> B["Mandatory items first"]
    B --> C["Optional items by value"]
    C --> D["Fits in budget?"]
    D -->|"yes"| E["Include"]
    D -->|"no"| F["Drop or summarize"]
    E --> G["Reserve output space"]
    F --> G
    G --> H["Assemble prompt"]
```
</details>

### 2. 工程案例与运行机制

预算 10，必选成本 4，剩余 6；优先放入有价值的文档，不能裁掉权限策略。

图：必选内容先进，候选内容按优先级降序排列（并列保持稳定），装不下的跳过，最后预留输出空间。

![贪心打包上下文，一步一步来 — 图表](../../docs/diagrams/localized/08-context-engineering-2.zh-CN.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["pack required, optional, budget, cost"] --> B["Add all required items"]
    B --> C["Required over budget?"]
    C -->|"yes"| D["Reject: mandatory overflow"]
    C -->|"no"| E["Sort optional by priority desc, stable ties"]
    E --> F["Next optional item fits?"]
    F -->|"yes"| G["Include it"]
    F -->|"no"| H["Skip it"]
    G --> F
    H --> F
    F -->|"list done"| I["Reserve output space, assemble prompt"]
```
</details>

### 3. 动手实验

实现 pack(required,optional,budget,cost)，optional 是 (priority,text)，按优先级降序贪心加入，必选超预算抛 ValueError。

先阅读 [exercise.py](exercise.py) 与 [test_lab.py](test_lab.py)，写下输入、输出、不变量和错误路径，再实现练习。不要先复制答案。

```bash
python scripts/check.py 08-context-engineering --exercise
```

完成后对照 [solution.py](solution.py)，解释每个分支存在的原因。

### 4. 进阶作业

对比优先级贪心与 0/1 背包；加入相关性、多样性、信息时效与输出保留。

### 5. 验收与面试

- 给出正常、边界、失败各一个例子并新增测试。
- 解释这个实现的时间与空间复杂度、适用范围与生产缺口。
- 写一份简短设计决策记录：方案、替代方案、代价、监控指标。

图：贪心打包简单快速但可能留出空闲容量；背包求解装得更满但计算更贵——特权指令绝不能被静默截断。

![贪心打包 vs 背包求解 — 图表](../../docs/diagrams/localized/08-context-engineering-3.zh-CN.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Greedy priority pack"] --> B["Simple, fast"]
    A --> C["Can leave capacity unused"]
    D["Knapsack solver"] --> E["Closer to optimal fit"]
    D --> F["More compute, more complexity"]
    G["Lesson rule"] --> H["Mandatory first, optional by value"]
    G --> I["Never silently truncate privileged instructions"]
```
</details>

### 6. 延伸学习


- [Effective context engineering](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents)
- [Tokenization overview](https://platform.openai.com/tokenizer)

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

上下文窗口是策略、任务、证据和输出有限预算。必要约束在可选排序前预留。优先级与价值比贪心是不同启发式；精确背包假定可加效用、整数成本。真实证据可能依赖且边际递减。

### 先预测，再看答案

**问题：** 预算10；A 成本6效用12；B/C 各成本5效用9。最优打包？

<details><summary>完整参考解析</summary>

比率贪心选 A (2 vs1.8) 剩4；精确选 B+C 得18。一维 DP 倒序容量防重复物品。人工效用非回答准确实测。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def pack(required, optional, budget, cost):
    out = list(required)
    left = budget - sum(cost(x) for x in out)
    if left < 0: raise ValueError("mandatory context exceeds budget")
    for _, text in sorted(optional, key=lambda x: -x[0]):
        n = cost(text)
        if n <= left:
            out.append(text); left -= n
    return out
```

</details>

```bash
python scripts/check.py 08-context-engineering
python scripts/check.py 08-context-engineering --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

扣必选和输出预留，超限拒绝。固定候选比优先级、价值比和 DP。互补事实用覆盖或依赖闭包，每依赖均授权。独立测证据覆盖、正确和 token。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
