# Multi-Agent 路由与交接

[English](README.md) · [课程主页](../../README.zh-CN.md)

## 1. 原理与基础知识

多 Agent 可以分离专业能力和上下文，但增加协调、延迟、权限边界与故障复杂度。交接需要明确状态契约、任务所有者和终止条件。

图：路由器把每个任务交给一位专家，交接携带明确状态，每个副作用只有一位负责人。

![Multi-Agent 路由与交接 — 图表](../../docs/diagrams/mermaid/12-multi-agent.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["User request"] --> B["Router"]
    B --> C["Billing agent"]
    B --> D["Shipping agent"]
    B --> E["Support agent"]
    C --> F["Handoff with state"]
    D --> F
    E --> F
    F --> G["Single owner acts"]
```
</details>

## 2. 工程案例与运行机制

入口 Agent 交给 shipping 专家，专家返回答案；未知目标、重复交接与超限应失败。

图：路由器把账单意图交给账单专家，后者带状态交接给物流专家；visited 集合检测环路，max_hops=4 限定工作量。

![交接时序：路由器到专家 — 图表](../../docs/diagrams/mermaid/12-multi-agent-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
sequenceDiagram
    participant R as Router
    participant B as Billing agent
    participant S as Shipping agent
    R->>B: route billing intent
    B-->>R: next shipping
    R->>S: handoff with state
    S-->>R: answer
    Note over R,S: visited set detects cycles, max_hops 4 bounds work
```
</details>

## 3. 动手实验

实现 handoff(start,handlers,max_hops=4)，handler 返回 {answer:string} 或 {next:name}，非法状态或循环抛 RuntimeError。

先阅读 [exercise.py](exercise.py) 与 [test_lab.py](test_lab.py)，写下输入、输出、不变量和错误路径，再实现练习。不要先复制答案。

```bash
python scripts/check.py 12-multi-agent --exercise
```

完成后对照 [solution.py](solution.py)，解释每个分支存在的原因。

## 4. 进阶作业

允许带进度的重复访问；加入 typed handoff、共享状态权限、并行分支与冲突合并。

## 5. 验收与面试

- 给出正常、边界、失败各一个例子并新增测试。
- 解释这个实现的时间与空间复杂度、适用范围与生产缺口。
- 写一份简短设计决策记录：方案、替代方案、代价、监控指标。

图：名字未知、名字重复或跳数耗尽都会抛 RuntimeError；单智能体与路由方案要按成功率、模型调用数和延迟对比。

![交接的失败模式 — 图表](../../docs/diagrams/mermaid/12-multi-agent-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["handoff start, handlers, max_hops 4"] --> B["Handler returns answer or next"]
    B -->|"next unknown"| C["RuntimeError"]
    B -->|"next visited before"| D["Cycle: RuntimeError"]
    B -->|"hops exhausted"| E["Budget spent: RuntimeError"]
    B -->|"answer"| F["Return answer"]
    G["Single agent vs routed"] --> H["Compare success, model calls, latency"]
```
</details>

## 6. 延伸学习


- [OpenAI agent orchestration](https://openai.com/business/guides-and-resources/a-practical-guide-to-building-ai-agents/)
- [Agents SDK](https://openai.github.io/openai-agents-python/agents/)

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

多 Agent 为独立决策组件及显式通信权限边界，不天然优于单 Agent。交接传类型任务及相关状态，不传无限权限。协作增加消息成本、分歧及环。确定控制器执行停止和聚合。

### 先预测，再看答案

**问题：** A 把只读任务交 B，B 因 C 消息提写。交接授予权限吗？

<details><summary>完整参考解析</summary>

否。有效权限为用户授权与委派范围交集；B 输出提议，运行时另查写权限。有界交接次数，拒未知角色及无进展环路。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def handoff(start, handlers, max_hops=4):
    seen, name = set(), start
    for _ in range(max_hops):
        if not isinstance(name,str) or name in seen or name not in handlers: raise RuntimeError("invalid handoff")
        seen.add(name)
        action = handlers[name]()
        if isinstance(action,dict) and set(action)=={"answer"} and isinstance(action["answer"],str): return action["answer"]
        if not isinstance(action,dict) or set(action)!={"next"}: raise RuntimeError("invalid response")
        name = action["next"]
    raise RuntimeError("hop budget")
```

</details>

```bash
python scripts/check.py 12-multi-agent
python scripts/check.py 12-multi-agent --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

同任务及总 token/工具预算比较单策略、固定流、多 Agent。验证终态、交接权限、消息成本。注入分歧与专家不可用，确定平局升级规则非多数自信。多 Agent 收益须证据。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
