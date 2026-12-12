# Workflow、规划与 DAG

[English](README.md) · [课程主页](../../README.zh-CN.md)

## 1. 原理与基础知识

常见模式包括顺序链、路由、并行 fan-out、评估-修订和 orchestrator-worker。DAG 的有向边表示依赖；拓扑排序只能保证依赖顺序，不能保证计划在权限、资源上可执行。

图：计划是一个 DAG——任务只有在依赖完成后才能运行，有环的计划在执行前被拒绝。

![Workflow、规划与 DAG — 图表](../../docs/diagrams/localized/07-workflows-planning.zh-CN.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Validate plan"] --> B["Cycle?"]
    B -->|"yes"| C["Reject plan"]
    B -->|"no"| D["Fetch order"]
    D --> F["Check policy"]
    E["Fetch profile"] --> F
    F --> G["Decide refund"]
    G --> H["Notify customer"]
```
</details>

## 2. 工程案例与运行机制

先查订单，才能检查政策；独立任务可并行。未知依赖和环必须在执行前拒绝。

图：反复取字典序最小的就绪节点、输出它并去掉它的边；缺失依赖或仍有任务但就绪集为空，都是 ValueError。

![Kahn 式拓扑排序 — 图表](../../docs/diagrams/localized/07-workflows-planning-2.zh-CN.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Plan graph: task to dependencies"] --> B["Validate: all deps exist?"]
    B -->|"missing"| C["ValueError"]
    B -->|"ok"| D["Ready set: deps complete"]
    D --> E["Pick alphabetically first"]
    E --> F["Emit task, remove its edges"]
    F --> G["Any tasks left?"]
    G -->|"yes"| D
    G -->|"no"| H["Deterministic order done"]
    D -->|"ready set empty, tasks remain"| I["Cycle: ValueError"]
```
</details>

## 3. 动手实验

实现 order_tasks(graph)，graph 将任务映射到依赖列表；每次选字典序最小的就绪任务，未知依赖或循环抛 ValueError。

先阅读 [exercise.py](exercise.py) 与 [test_lab.py](test_lab.py)，写下输入、输出、不变量和错误路径，再实现练习。不要先复制答案。

```bash
python scripts/check.py 07-workflows-planning --exercise
```

完成后对照 [solution.py](solution.py)，解释每个分支存在的原因。

## 4. 进阶作业

使用入度表和优先队列优化复杂度；模拟单个节点失败、重规划及取消下游任务。

## 5. 验收与面试

- 给出正常、边界、失败各一个例子并新增测试。
- 解释这个实现的时间与空间复杂度、适用范围与生产缺口。
- 写一份简短设计决策记录：方案、替代方案、代价、监控指标。

图：链式、路由、并行扇出、评估-修订、编排-工作者；任务结构可预测时优先用简单工作流。

![五种工作流模式 — 图表](../../docs/diagrams/localized/07-workflows-planning-3.zh-CN.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Chaining"] --> B["A then B then C"]
    C["Routing"] --> D["One branch by condition"]
    E["Parallel fan-out"] --> F["Independent tasks together"]
    G["Evaluator-reviser"] --> H["Draft, critique, revise"]
    I["Orchestrator-worker"] --> J["Planner splits, workers run"]
    K["Rule"] --> L["Prefer simple workflows when structure is predictable"]
```
</details>

## 6. 延伸学习


- [Agent workflow patterns](https://www.anthropic.com/research/building-effective-agents)
- [Python graphlib](https://docs.python.org/3/library/graphlib.html)

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

Workflow 在代码定义控制流；Planner 提议任务拆解，依赖需校验。DAG 表前置，独立节点可并行，环不能拓扑排序。计划非权限或完成证明，前置失败可阻塞后代。

### 先预测，再看答案

**问题：** A/B 独立耗时2/3秒，C 耗4秒依两者。无限 Worker 关键路径？

<details><summary>完整参考解析</summary>

max(2,3)+4=7秒，串行9秒。A 失败时即使 B 成功 C 仍阻塞。缺依赖或环是计划错误，不应盲执行余节点。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def order_tasks(graph):
    pending = {name: set(deps) for name, deps in graph.items()}
    if any(not deps <= pending.keys() for deps in pending.values()):
        raise ValueError("unknown dependency")
    done, order = set(), []
    while pending:
        ready = sorted(name for name,deps in pending.items() if deps <= done)
        if not ready: raise ValueError("cycle")
        name = ready[0]
        del pending[name]; done.add(name); order.append(name)
    return order
```

</details>

```bash
python scripts/check.py 07-workflows-planning
python scripts/check.py 07-workflows-planning --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

启动前校验节点 ID、依赖、环及工具权限。Kahn 拓扑调度加有界 Worker，失败传播阻塞后代，政策允许时独立支完成。同 DAG 比串并时长和依赖违规。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
