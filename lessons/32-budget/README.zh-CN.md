# 成本预算与预留

[English](README.md) · [课程主页](../../README.zh-CN.md)

**L4 · 60–120 min**

## 1. 原理、数学与取舍

Agent 成本跨模型调用、重试和工具累积。执行前预留最坏成本，结束按真实用量结算。金额采用整数最小单位或 Decimal。预算不等于供应商账单保证，未知费用需对账。

图：任务执行中持续跟踪花费对照上限——接近上限降级，到达上限停止。

![成本预算与预留 — 图表](../../docs/diagrams/mermaid/32-budget.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Start task"] --> B["Track spend"]
    B --> C["Near cap?"]
    C -->|"yes"| D["Degrade quality"]
    C -->|"no"| E["Continue"]
    B --> F["Cap reached?"]
    F -->|"yes"| G["Stop task"]
    F -->|"no"| E
    E --> B
```
</details>

## 2. 工程案例

预算 100：预留 60，拒绝另一笔 60，第一笔实际 30，释放 30。

图：第一笔预留按 30 结算后释放 30 个单位，第二笔预留随之成功。

![工程案例：预留 60、被拒、结算、重试](../../docs/diagrams/mermaid/32-budget-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
sequenceDiagram
    participant B as Budget limit 100
    participant A as Agent
    A->>B: reserve(key1, max 60)
    B-->>A: true, reserved 60
    A->>B: reserve(key2, max 60)
    B-->>A: false, only 40 left
    A->>B: settle(key1, actual 30)
    B-->>A: freed 30, spent 30
    A->>B: reserve(key2, max 60)
    B-->>A: true, 70 available
```
</details>

## 3. 动手实验与契约

实现 Budget(limit)、reserve(key,max_cost)、settle(key,actual)；拒绝重复 key、非法费用、超预留结算；保留完成 key。

先写正常、边界、失败测试，再实现练习；通过后比较参考答案。 [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 32-budget --exercise
```

## 4. 进阶研究作业

加入原子分布式预留与超时计费不确定状态，比较任务与用户预算。

图：重复键、超出预留的实际金额与非法金额都会被拒绝；金额用整数最小单位或 Decimal。

![预算拒绝规则与浮点金额陷阱](../../docs/diagrams/mermaid/32-budget-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Budget rules"] --> B["Duplicate reserve key"]
    A --> C["Actual above reservation"]
    A --> D["Nonpositive or invalid cost"]
    A --> E["Float money rounding"]
    B --> F["Reject"]
    C --> F
    D --> F
    E --> G["Use integer minor units or Decimal"]
    F --> H["Completed keys preserved"]
```
</details>

## 5. 验收与阅读

交付：测试通过、一个新增反例、一份设计决策记录（假设、复杂度、失败模式、生产缺口及验证指标）。阅读一手资料并记录版本。

- https://developers.openai.com/cookbook/topic/agents

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

预算 Ledger 工作前预留、后结算。独立限制 token、模型/工具调用、墙时和钱。预留防并发各看够合计超。实耗可超估需显式策略。

### 先预测，再看答案

**问题：** 剩预算10，两 Worker 同时各预留6。应怎样？

<details><summary>完整参考解析</summary>

原子预留最多一成功，剩4不足。后结实耗、释放未用、记失败超支不隐瞒；拒绝工作不启动。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
class Budget:
    def __init__(self,limit):
        if type(limit) is not int or limit<0: raise ValueError('limit')
        self.limit=limit; self.spent=0; self.pending={}; self.done=set()
    def reserve(self,key,max_cost):
        if key in self.pending or key in self.done or type(max_cost) is not int or max_cost<0: raise ValueError('reservation')
        if self.spent+sum(self.pending.values())+max_cost>self.limit: return False
        self.pending[key]=max_cost; return True
    def settle(self,key,actual):
        if key not in self.pending or type(actual) is not int or not 0<=actual<=self.pending[key]: raise ValueError('settlement')
        del self.pending[key]; self.done.add(key); self.spent+=actual
```

</details>

```bash
python scripts/check.py 32-budget
python scripts/check.py 32-budget --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

假 Ledger 交错 Worker 比先查再跑与事务预留结算。无超时验 spent+reserved+available=cap、余非负、幂等结算；含取消崩溃估差，尽量外部硬限。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
