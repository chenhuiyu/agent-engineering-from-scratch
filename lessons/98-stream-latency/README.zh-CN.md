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
