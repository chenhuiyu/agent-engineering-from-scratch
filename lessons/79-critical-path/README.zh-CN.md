# 依赖任务的关键路径规划

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../07-workflows-planning/README.zh-CN.md)

**L4 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学或工程契约

DAG 节点 v 最早完成时刻为 duration(v)+前驱最早完成最大值。所有节点最大值是无限 Worker 的 makespan 下界；有限资源争用增加延迟。拓扑处理检测环，避免递归永久等待。

![Critical-path planning under dependencies](../../docs/diagrams/mermaid/79-critical-path-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Dependency DAG"] -->
    B["Topological order"] -->
    C["Earliest finish"] -->
    D["Makespan bound"]
```
</details>

## 2. 手算或故障案例

A=2、B=4 无依赖，C=3 依赖 A、B，最早完成为 7。

## 3. 动手实验

critical_path 返回最早完成映射；校验缺失节点、负时长及环。

阅读[测试](test_lab.py)，独立实现[练习](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 79-critical-path --exercise
python scripts/check.py 79-critical-path
```

## 4. 消融与研究作业

加入 Worker 上限，比较列表调度与关键路径下界，解释排队开销。

比较前固定数据/负载、种子、版本、评价协议与预算。记录全部失败与不确定性，不将离线模拟器冒充生产或真实模型结果。

## 5. 验收

通过测试，推导核心公式或不变量，补一个原创边界反例，说明时间/空间复杂度及生产局限。

## 6. 延伸阅读

- https://docs.python.org/3/library/graphlib.html

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

DAG 任务最早完=时长+最大父完，最长依赖路径为无限资源 Makespan 下界；有限 Worker 加 work/W 下界。排序亲和可不可达；Slack 相对假定终点。

### 先预测，再看答案

**问题：** A4/B3/C2独立，D5依 A/B。CP、总工作、两 Worker 下界？

<details><summary>完整参考解析</summary>

CP9、work14，两 Worker 界9。此图先 A/B、后 C 与 D 并可达9；差顺序延 D。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def critical_path(durations,deps):
    from graphlib import TopologicalSorter,CycleError
    import math
    if set(deps)-set(durations) or any(p not in durations for ps in deps.values() for p in ps) or any(not math.isfinite(d) or d<0 for d in durations.values()):
        raise ValueError("invalid DAG")
    try:order=list(TopologicalSorter({v:deps.get(v,()) for v in durations}).static_order())
    except CycleError as e:raise ValueError("cycle") from e
    done={}
    for v in order:done[v]=durations[v]+max((done[p] for p in deps.get(v,())),default=0)
    return done
```

</details>

```bash
python scripts/check.py 79-critical-path
python scripts/check.py 79-critical-path --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

拓扑最早完、逆最晚起/Slack；比 FIFO/最长/CP 优先有限调度。报实际/下界、空闲、依赖违规；注入失败后代阻塞，测环和0时长。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
