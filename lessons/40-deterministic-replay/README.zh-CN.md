# 确定性重放与事件溯源执行

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../27-checkpoint/README.zh-CN.md)

**L4 · 90–150 分钟 · Python 标准库**

## 1. 原理与工程价值

可重放工作流通过按顺序折叠事件历史重建状态：s(t+1)=reduce(s(t),e(t))。模型调用、当前时间、随机选择、外部 API 返回都是非确定性输入，应记录结果而不是在重放时重新执行。严格序号与状态转换契约可以发现遗漏、重复事件和非法转换。本实验仅实现 Reducer，并不提供持久化事件库。记录意图不代表外部副作用已完成；不确定的执行状态需要稳定幂等键及对账机制。

图：s(t+1) = reduce(s(t), e(t))；非确定性调用只记录、不重放。

![重放把有序事件历史折叠成状态](../../docs/diagrams/mermaid/40-deterministic-replay-1.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Event history, ordered"] --> B["replay(events)"]
    B --> C["s(t+1) = reduce(s(t), e(t))"]
    C --> D["Deterministic state"]
    E["Model call, time, random, API"] --> F["Recorded, not re-executed"]
    F --> B
    D --> G["Same events, same state, zero new tool calls"]
```
</details>

## 2. 具体案例

事件 started、tool_result('order found')、finished 重建已完成状态和历史结果，不产生任何新工具调用。未开始就完成是非法状态转换。

图：started、tool_result 与 finished 仅凭记录的结果重建出完成状态。

![工程案例：三个事件，零次新工具调用](../../docs/diagrams/mermaid/40-deterministic-replay-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["started, seq 1"] --> B["tool_result order found, seq 2"]
    B --> C["finished, seq 3"]
    C --> D["State: completed, recorded result"]
    D --> E["Zero new tool calls"]
    F["finished before started"] --> G["Invalid transition, reject"]
```
</details>

## 3. 动手实验

实现 replay(events)。事件字典包含从 1 开始的连续 seq、kind 和可选 value。只能启动一次；只在 running 状态接受工具结果；只能结束一次。拒绝非法转换及序号缺口；空历史返回 new 状态。

先阅读[测试](test_lab.py)，独立完成[练习代码](exercise.py)，再查看[参考实现](solution.py)。

```bash
python scripts/check.py 40-deterministic-replay --exercise
python scripts/check.py 40-deterministic-replay
```

## 4. 故障驱动进阶作业

为事件 Schema 增加版本，在工作流升级后重放旧测试数据。设计支持原子序号、快照、压缩及恢复的追加式存储，解释为何 LLM 调用不能进入确定性 Reducer。

图：序号缺口、重复开始、运行外收到 tool_result 或第二次完成都会被拒绝。

![重放校验：缺口、重复与非法转移](../../docs/diagrams/mermaid/40-deterministic-replay-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["replay(events)"] --> B["seq 1-based and contiguous?"]
    B -->|no| C["Reject: sequence gap"]
    B -->|yes| D["Start once?"]
    D -->|no| E["Reject: duplicate start"]
    D -->|yes| F["tool_result only while running?"]
    F -->|no| G["Reject"]
    F -->|yes| H["Finish once?"]
    H -->|no| I["Reject"]
    H -->|yes| J["Empty history: new state"]
```
</details>

## 5. 验收标准

提交通过的测试、至少一个原创反例、实验或故障轨迹，以及一份简短设计评审，说明假设、取舍和局限。区分代码已验证的性质与尚未具备的生产保证。

## 6. 一手参考资料

- https://docs.temporal.io/encyclopedia/retry-policies

阅读官方资料并对比生产契约与教学实现，记录版本或访问日期。

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

Replay 从已记录事件重构态而非重跑非确定操作。纯 Reducer 旧态+事件→新态。需确定重构的模型输出、时间、随机、回执需记录。重放不再次执行副作用。

### 先预测，再看答案

**问题：** 记录 add3、add5、subtract2，从0终态？重放再调随机模型呢？

<details><summary>完整参考解析</summary>

6。新模型可选不同动作破确定重放；用记录观察/结果，验序号版本。新执行不同于重放。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def replay(events):
    status, results = "new", []
    for seq, e in enumerate(events, 1):
        if e["seq"] != seq:
            raise ValueError("invalid sequence")
        kind = e["kind"]
        if kind == "started" and status == "new":
            status = "running"
        elif kind == "tool_result" and status == "running":
            results.append(e["value"])
        elif kind == "finished" and status == "running":
            status = "finished"
        else:
            raise ValueError("invalid transition")
    return {"status": status, "results": results}
```

</details>

```bash
python scripts/check.py 40-deterministic-replay
python scripts/check.py 40-deterministic-replay --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

合成日志含序号/Schema 版本/效果。比 fresh Replay 哈希与 Live，测重复、缺、乱序未知版本。显式迁移事件；外部结果记录一次，Reducer 不执行效果。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
