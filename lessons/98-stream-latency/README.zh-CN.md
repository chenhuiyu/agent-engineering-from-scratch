# TTFT、Token 间延迟与吞吐

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../58-continuous-batching/README.zh-CN.md)

**L5 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学或工程契约

TTFT 为首 token 时间戳减请求起点；token 间延迟为相邻间隔，不是总响应时间除 token 数。端到端生成吞吐可定义为 token 数/末 token 已用时间，须写明分母。单 token 时平均间隔未定义；墙钟测量应使用单调时钟。

![TTFT, inter-token latency and throughput](../../docs/diagrams/mermaid/98-stream-latency-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Request start"] -->
    B["Token timestamps"] -->
    C["First and gap delays"] -->
    D["Throughput metrics"]
```
</details>

## 2. 手算或故障案例

start=0，token 时刻 [.5,.7,1.]，TTFT .5，间隔 [.2,.3]，均值 .25，吞吐 3/s。

## 3. 动手实验

latency 返回 TTFT、平均间隔、端到端 token/s；空或零耗时返回相应 None。

阅读[测试](test_lab.py)，独立实现[练习](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 98-stream-latency --exercise
python scripts/check.py 98-stream-latency
```

## 4. 消融与研究作业

在可选真实引擎分别埋点 prefill/decode，按输入长度报告 p50/p95 TTFT、token 间隔及 SLO Goodput。

比较前固定数据/负载、种子、版本、评价协议与预算。记录全部失败与不确定性，不将离线模拟器冒充生产或真实模型结果。

## 5. 验收

通过测试，推导核心公式或不变量，补一个原创边界反例，说明时间/空间复杂度及生产局限。

## 6. 延伸阅读

- https://docs.vllm.ai/en/latest/

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

TTFT 请求起至首发 token；ITL 相邻 token 间隔，按 token/请求均值权不同。吞吐 token/时间，Goodput 满 SLO 成功请求/时间。排队/prefill/decode/传输各贡献。

### 先预测，再看答案

**问题：** 起0，token 时刻[.5,.7,1.0]秒，TTFT/平均 ITL？

<details><summary>完整参考解析</summary>

TTFT .5s，间隔.2/.3均.25s；端到端3/s非 ITL 倒数因含 TTFT。单 token 无 ITL 观测。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def latency(start,times):
    import math
    times=list(times)
    if not all(math.isfinite(x) for x in [start,*times]) or times and (times[0]<start or any(b<a for a,b in zip(times,times[1:]))):raise ValueError("invalid timestamps")
    if not times:return None,None,None
    elapsed=times[-1]-start
    return times[0]-start,(times[-1]-times[0])/(len(times)-1) if len(times)>1 else None,len(times)/elapsed if elapsed>0 else None
```

</details>

```bash
python scripts/check.py 98-stream-latency
python scripts/check.py 98-stream-latency --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

造混长度尖峰超时轨迹，报 TTFT p50/p95、token/请求 ITL、吞吐 Goodput 及排除空响应。同轨迹比调度；真引擎固定版本硬件并发同步测。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
