# 生产系统、评估与可靠性

[English](05-production.md) · [基础导航](README.zh-CN.md)

## 本讲义分篇

- [第 1 部分：这是什么，为什么重要; 先讲概念：时延、吞吐量、百分位、SLO; SLI、SLO 与容量; 持久化与副作用; 时延与吞吐量](05-production.zh-CN.md)
- [第 2 部分：SLO 与事故响应; 评估与实验; 可观测性与运维; 威胁模型; 常见故障模式; 练习](05-production-part-2.zh-CN.md)

> 对前置知识不熟悉？先读通俗版配套页：[生产基础](../basics/production-basics.zh-CN.md)。它用中文、无门槛地解释时延、吞吐量、百分位与 SLO，读完再回到本页。

## 这是什么，为什么重要

“生产”意味着系统为真实用户、无人值守、按真实流量运行——而且在模型变慢、工具失败、用户行为出乎意料、部署出问题时还要继续运行。前四章教你搭建一个能用的 agent；本章教你*知道*它是否能用、让它持续能用，并把出问题时的损害控制在边界内。

这对你为什么重要：MLE、Agent Engineer、FDE 面试考的正是这一层。谁都能演示一个 agent；面试问题永远是某种形式的“在你的笔记本上能跑——你怎么知道它对一千个用户也能跑？什么先坏？坏了会怎样？”本章给你词汇与算术：用百分位而不是平均值，用错误预算而不是感觉，用配对评估而不是“看起来更好”，用威胁模型而不是“模型不会这么做”。

## 先讲概念：时延、吞吐量、百分位、SLO

**时延和吞吐量是什么？** 时延是*一次*请求耗时多久，例如从提问到回答 2 秒。吞吐量是系统每秒完成多少请求，例如 50 请求/秒。两者不同：一个系统可以单次很快但并发很少（1 个 worker，时延 2 秒，吞吐 0.5 请求/秒），也可以单次很慢但吞吐很高（100 个 worker 并行，时延 2 秒，吞吐 50 请求/秒）。混淆两者是最常见的容量错误。

**百分位是什么？** 把所有观测到的时延从快到慢排序。p50（中位数）是中间值：一半请求比它快。p95 是 95% 的请求都比它快的值——只有 1/20 的请求更慢。p99 是只有 1/100 的请求超过的值。平均值会掩盖长尾：均值 200 ms 的服务，p99 仍可能达到 5 秒，而 p99 正是最倒霉的用户实际经历的。下面算例用真实的 20 个样本算 p50/p95/p99。

**SLO 是什么？** 服务等级指标（SLI）是一个测量值，例如“成功请求占比”。服务等级目标（SLO）是该测量值在一个窗口内的目标，例如“30 天内 99.9% 的请求成功”。100% 与 SLO 之间的差距就是*错误预算*：在必须停下新功能、修可靠性之前，你被允许失败多少。没有定义分母（“哪些请求算数？”）和后果的 SLO 是口号，不是目标。

**评估是什么？** 评估是一组固定任务加已知正确答案（或已知正确行为），在固定版本的系统上运行，产出数字。它是“我改了提示、感觉更好了”和“我改了提示、200 个保留任务上的任务成功率从 80% 升到 88%”之间唯一的分界线。下面的样本量算术会说明，小评估支撑不了大结论。

## SLI、SLO 与容量

SLI 是实测指标，SLO 是目标。请求成功率、端到端 p95、正确解决率与安全违规率应分别记录。Little 定律 L=λW 只在稳定系统下成立；10 QPS、平均 2 秒在途约 20 个。超负荷采用限流、背压、负载 shedding 与熔断。readiness 和 liveness 不同，依赖不可用时不一定重启整个进程。

![请求路径。模型提议；worker 校验、授权并执行。遥测由 worker 发出，不是模型。](../diagrams/mermaid/foundations-05-production.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart LR
    A["Client request"] --> B["API gateway: auth + rate limit"]
    B --> C["Worker: build context"]
    C --> D["Model: propose next step"]
    D --> E{"Tool call?"}
    E -->|Yes| F["Validate + authorize + execute"]
    E -->|No| G["Final answer"]
    F --> C
    C --> H["Telemetry + audit log"]
    D --> H
    F --> H
```
</details>

*图 1：请求路径。模型提议；worker 校验、授权并执行。遥测由 worker 发出，不是模型。*

从图中得出三条设计规则。第一，*状态在模型之外*：worker 拥有会话状态、checkpoint 与 outbox，worker 崩溃后能恢复而不是丢任务（第 [27-checkpoint](../../lessons/27-checkpoint/README.md)、[28-outbox](../../lessons/28-outbox/README.md) 课）。第二，*不可逆副作用只有一个 owner*：退款只有一条执行路径，带幂等键，重试不能重复执行。第三，*网关就是信任边界*：鉴权与限流发生在任何模型调用之前，因为模型调用是最贵的资源，未鉴权的调用方绝不能消耗它（第 [31-rate-limit](../../lessons/31-rate-limit/README.md) 课）。

## 持久化与副作用

检查点记录进度；单数据库事务保证本地原子性。Outbox 与下游去重解决部分双写问题，无法自动保证外部 exactly-once。对超时或未知结果引入 reconciliation 状态。所有写工具使用最小权限与绑定参数的真实审批；prompt injection 不得修改可信策略。

![生产架构](../diagrams/production-topology.svg)
*图：生产架构——每个不可逆副作用只有一个负责人；遥测和评估在模型之外。*

## 时延与吞吐量

时延是单次请求的耗时；吞吐量是单位时间完成的请求数。百分位描述分布而不只是均值。服务可能均值时延合格、p95/p99 却很差，原因是重试、队列积压或缓慢依赖。稳定系统中 Little 定律 `L = λ W` 关联平均在途任务数 L、到达率 λ 与平均耗时 W。10 请求/秒、每个在系统里待 2 秒，平均在途约 20 个请求（在定律的稳定性假设下）。

串行 span 的端到端时延近似相加；并行 span 重叠，直接求和会高估 wall-clock 时间。错误、耗时、工具次数、token 数与排队时间要分开记录。默认不要记录原始秘密或敏感对话。

### 算例：20 个时延样本的 p50/p95/p99

20 个观测到的端到端时延（毫秒），已排序：

`120, 135, 140, 150, 160, 175, 180, 190, 200, 210, 220, 235, 250, 270, 290, 310, 340, 380, 450, 1200`

用 nearest-rank 方法（第 p 百分位 = 第 ceil(p/100 × n) 个值）：

- **均值** = 5,605 / 20 = **280.25 ms**。单个 1,200 ms 的异常值把均值拉到远高于典型体验。
- **p50** = 第 ceil(0.50 × 20) = 第 10 个值 = **210 ms**。
- **p95** = 第 ceil(0.95 × 20) = 第 19 个值 = **450 ms**。
- **p99** = 第 ceil(0.99 × 20) = 第 20 个值 = **1,200 ms**。

均值掩盖的故事：一半用户等待约 210 ms，但 1/20 的用户等 450 ms，1/100 的用户等 1,200 ms——接近中位数的 6 倍。如果只报均值（280 ms），你会得出服务没问题的结论，而最慢的用户体验的是另一个产品。两个提醒：n = 20 时 p99 就是最大值——单个样本，所以绝不要用小样本报 p99；不同工具对百分位的定义不同（nearest-rank 与线性插值），报数字时要同时说明方法。

![20 个样本的百分位：均值 280.25 ms，p50 210 ms，p95 450 ms，p99 1,200 ms——均值掩盖了尾部。](../diagrams/mermaid/foundations-05-production-2.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["20 sorted latencies (ms)<br/>120 ... 450, 1200"] --> B["Mean = 5,605 / 20 = 280.25 ms<br/>one 1,200 ms outlier pulls it up"]
    A --> C["p50 = 10th value = 210 ms<br/>half of users wait about 210 ms"]
    A --> D["p95 = 19th value = 450 ms<br/>1 in 20 waits 450 ms"]
    A --> E["p99 = 20th value = 1,200 ms<br/>1 in 100 waits about 6x the median"]
    B --> F["Report only the mean and you<br/>conclude the service is fine<br/>while the slowest users get<br/>a different product"]
    E --> G["With n = 20, p99 is just the<br/>maximum: never quote p99<br/>from a small sample"]
    F --> G
```
</details>

*图 3：20 个样本的百分位：均值 280.25 ms，p50 210 ms，p95 450 ms，p99 1,200 ms——均值掩盖了尾部。*

```python
import math

def percentile_nearest_rank(samples, p):
    ordered = sorted(samples)
    rank = math.ceil(p / 100 * len(ordered))
    return ordered[max(rank, 1) - 1]

lat = [120, 135, 140, 150, 160, 175, 180, 190, 200, 210,
       220, 235, 250, 270, 290, 310, 340, 380, 450, 1200]
print(sum(lat) / len(lat))              # 280.25 mean
print(percentile_nearest_rank(lat, 50))  # 210
print(percentile_nearest_rank(lat, 95))  # 450
print(percentile_nearest_rank(lat, 99))  # 1200
```

### 算例：Little 定律与容量

Little 定律：L = λ × W。假设请求到达率 λ = 50 请求/秒，每个请求平均在系统里待 W = 0.8 秒，则 L = 50 × 0.8 = 平均 **40 个在途请求**。如果每个 worker 一次处理一个请求，至少需要 40 个 worker——而 100% 利用率意味着任何尖峰都会排队，所以目标利用率约 70%：40 / 0.7 ≈ **58 个 worker**。定律假设系统稳定（窗口内到达 ≈ 完成）；流量尖峰或下游故障时队列无界增长，“平均值”不再描述现实——这正是背压、负载 shedding 与熔断存在的意义（第 [38-backpressure](../../lessons/38-backpressure/README.md) 课）。

第二个用途：排队时间通常是隐藏项。如果模型时延 2 秒、用户端到端体验却是 8 秒，缺失的 6 秒是排队、重试或某个慢工具——先用 trace 里的分阶段 span 找到它（第 [15-observability](../../lessons/15-observability/README.md) 课），再考虑买更快的模型。

### 算例：读 trace 时间线

一次请求，各 span 时长（毫秒，串行，除非注明并行）：

| Span | 时长 | 备注 |
|---|---|---|
| 网关鉴权 + 限流 | 8 ms | |
| 检索（BM25 + dense + 重排） | 241 ms | 来自第 04 章的预算 |
| 模型首 token 时延 | 400 ms | |
| 模型生成，500 token、40 token/秒 | 12,500 ms | 占总时长大头 |
| 工具执行（无并行） | 320 ms | 第二次模型调用在等它 |
| **端到端** | **13,469 ms** | 串行所以相加 |

两个读法：第一，生成占总时长的 93%——检索省 50 ms 用户根本感知不到，而减少输出 token 或提高输出速度则不然。第二，如果工具调用与第二次检索并行而非串行，总时长应取两者*最大值*而非和——并行 span 直接求和会高估 wall-clock 时间，这就是 trace 记录父子关系而不是扁平时长的原因。

---

[基础导航](README.zh-CN.md) · [下一部分：第 2 部分](05-production-part-2.zh-CN.md) →
