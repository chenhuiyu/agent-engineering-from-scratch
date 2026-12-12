# 连续批处理调度

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../55-kv-memory/README.zh-CN.md)

**L5 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学

静态批次等待最长请求完成才准入下一批；迭代调度每有空槽即准入。在简化 Decoder 中每个活跃请求每 tick 生成一 token，所有请求 t=0 到达且 prefill 免费。完成时间均值为平均延迟；总 tick 不是实测硬件加速。

![Continuous batching scheduling](../../docs/diagrams/mermaid/58-continuous-batching-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Waiting requests"] -->
    B["Admit to active slots"] -->
    C["Decode one tick"] -->
    D["Release finished slots"]
```
</details>

## 2. 手算案例

长度 [1,5,1,1]、容量 2 时静态完成 [1,5,6,6]，连续完成 [1,5,2,3]。

## 3. 动手实验

实现返回每请求完成 tick 的调度。

先阅读[测试](test_lab.py)，独立完成[练习代码](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 58-continuous-batching --exercise
python scripts/check.py 58-continuous-batching
```

## 4. 消融与进阶研究

加入错峰到达、prefill 成本与 token 预算，在相同轨迹比较首 token 延迟及 token 间延迟。

固定种子、输入及预算，先定义基线和成功指标；记录失败样本与所有版本。明确教学组件与真实生产系统或完整论文复现的差别。

## 5. 验收

通过测试、补充一个边界反例、提交手算推导及可复现实验报告。解释时间/空间复杂度、假设与生产缺口。

## 6. 一手阅读

- https://www.usenix.org/conference/osdi22/presentation/yu

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

静态批等最长生成；Continuous Batching 在迭代边界进退请求，部分负载提利用率却影响首/间 token 延迟。KV 容量、prefill、decode 调度、公平约束准入。

### 先预测，再看答案

**问题：** 槽2，A需1 decode、B需4，C首步后到需1。忽略 prefill，静态与连续何时可跑 C？

<details><summary>完整参考解析</summary>

静态等 B 第4步完成，C第5起；连续第1步退 A 容量够第2跑 C。Tick 为模拟非毫秒/GPU 吞吐。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def schedule(lengths,capacity,continuous):
    if type(capacity) is not int or capacity<1 or any(type(n) is not int or n<1 for n in lengths):
        raise ValueError("invalid workload")
    if not continuous:
        out=[];t=0
        for i in range(0,len(lengths),capacity):
            group=lengths[i:i+capacity]
            out.extend(t+n for n in group)
            t+=max(group)
        return out
    import heapq
    slots=[0]*capacity
    heapq.heapify(slots);out=[]
    for n in lengths:
        end=heapq.heappop(slots)+n
        out.append(end);heapq.heappush(slots,end)
    return out
```

</details>

```bash
python scripts/check.py 58-continuous-batching
python scripts/check.py 58-continuous-batching --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

同到达长度轨迹/槽 KV 比静态、连续、prefill-aware。报 TTFT/ITL tick、吞吐、占用、饥饿及丢弃。真实服务固定引擎模型硬件同步墙时。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
