# 生产基础：时延、百分位、SLO 与评估

[English](production-basics.md) · [回到完整章节](../foundations/05-production.zh-CN.md)

本页是 [生产基础章节](../foundations/05-production.zh-CN.md) 的入门页。不假设任何背景。每个概念给一段通俗解释加一个小例子。

## “生产”是什么意思？

系统为真实用户运行，没人盯着，按真实流量跑。演示是一次、一个人、你在场。生产是一天一千次、面对陌生人，同时模型变慢、工具失败、有人周五下午 5 点部署了一个 bug。本章讲的是如何知道它是否能用，以及出问题时如何把损害控制在边界内。
![生产一张图讲清：trace、度量、定 SLO、做评估](../diagrams/mermaid/basics-production-basics-1.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart LR
    A["Real users<br/>1000 requests a day"] --> B["Trace each request<br/>retrieval, model, tools"]
    B --> C["Measure latency<br/>percentiles, not mean"]
    C --> D["SLO and error budget<br/>99.9 percent over 30 days"]
    D --> E["Eval fixed tasks<br/>score the system"]
```
</details>


## 什么是时延？

一次请求耗时多久，从提问到拿到答案。用户 10:00:00 提问、10:00:02 拿到答案，时延就是 2 秒。时延是单次请求的属性；系统有多少请求，就有多少个时延，这就是我们用百分位而不是一个数字来概括它的原因。

## 什么是吞吐量？

系统每秒完成多少请求。每秒完成 50 个请求，吞吐量就是 50 请求/秒。时延与吞吐量不同：一个 worker 每次 2 秒，吞吐是 0.5 请求/秒；100 个这样的 worker 并行，单次仍是 2 秒，但每秒完成 50 个请求。买更快的模型改善时延；加 worker 改善吞吐量。

## 什么是百分位？

把所有观测到的时延从快到慢排序，再读某个位置。

- p50（中位数）：一半请求比它快，一半比它慢。
- p95：95% 的请求比它快；只有 1/20 更慢。
- p99：99% 的请求比它快；只有 1/100 更慢。

小例子，20 个时延（毫秒）：`120, 135, 140, 150, 160, 175, 180, 190, 200, 210, 220, 235, 250, 270, 290, 310, 340, 380, 450, 1200`——均值 280 ms，但 p50 是 210 ms，p95 是 450 ms，p99 是 1,200 ms。均值说“大约 280 ms”；百分位说“一半用户等 210 ms，每 100 个用户里有 1 个等 1.2 秒”。要报百分位，不只报均值。
![均值藏起了慢请求；百分位把它们露出来](../diagrams/mermaid/basics-production-basics-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TB
    subgraph Wrong["Wrong: report the mean"]
        W["Mean 280 ms<br/>hides the slow 1 in 100"]
    end
    subgraph Right["Right: report percentiles"]
        R["p50 210 ms, p95 450 ms<br/>p99 1200 ms"]
    end
```
</details>


## 什么是 Little 定律？

稳定系统中三个数字的关系：L = λ × W，其中 L 是系统内平均请求数，λ 是到达率，W 是每个请求平均在系统内的时间。例子：每秒到达 10 个请求，每个在系统里待 2 秒，平均在途 20 个请求。这就是确定 worker 数量的方法：50 请求/秒 × 0.8 秒 = 在途 40 个，至少需要 40 个 worker——留出尖峰余量后还要更多。
![Little 定律：到达率乘以在系统内的时间，告诉你需要多少 worker](../diagrams/mermaid/basics-production-basics-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart LR
    A["Arrival rate<br/>50 requests per second"] --> B["Time in system<br/>0.8 seconds"]
    B --> C["In flight<br/>50 x 0.8 = 40"]
    C --> D["Need at least<br/>40 workers"]
    D --> E["Add headroom<br/>for spikes"]
```
</details>


## SLI、SLO、错误预算是什么？

- **SLI**（服务等级指标）是一个测量值：“成功请求占比”。
- **SLO**（服务等级目标）是该测量值在一个窗口内的目标：“30 天内 99.9% 的请求成功”。
- **错误预算**是差距：100% − 99.9% = 0.1% 的请求可以失败。30 天（43,200 分钟）里就是 43.2 分钟停机。预算花完就停止发新功能，直到可靠性恢复。

## 什么是评估（eval）？

一组固定任务加已知正确答案，在固定版本的系统上运行，产出数字。“任务成功率从 80% 升到 88%”是评估结果；“感觉更好了”不是。两条规则：报告分母（88% 是*多少*个任务里的 88%？）；绝不轻信小评估——区分 80% 与 90% 的成功率每组大约需要 200 个任务，不是 20 个。

## 什么是 judge 模型？

第二个模型给第一个模型的答案打分——对开放式任务有用，因为正确答案不是唯一的字符串。它是测量仪器，不是 ground truth：它可能偏爱长答案、偏爱先展示的答案，或与第一个模型共享盲点。信任它的分数之前，先拿人工标注校准它。

## 什么是 trace？

一次请求的旅程记录：检索、每次模型调用、每次工具调用、每次审批的 span，附带耗时。出问题时，trace 告诉你*哪一步*失败了，而不是让你猜。Trace 也是 trace 级评估打分的对象——靠未授权工具调用得到的正确答案仍然是失败。

## 什么是幂等性？

一个操作做两次与做一次效果相同的性质。带幂等键的退款可以安全重试：第二次尝试看到该键，返回原始结果而不是再退一次款。没有它，每次超时都可能变成重复扣款。没有幂等性的重试是 bug，不是韧性。

## 什么是威胁模型？

一份简短明确的清单：资产是什么（客户数据、退款能力、API 密钥）？参与者是谁（用户、模型、能在文档里植入文本的攻击者）？信任边界在哪里？Agent 威胁模型里最重要的一行：模型只提议动作，不授权任何事——授权在你的代码里，附带调用者的身份。

## 下一步

读 [生产基础章节](../foundations/05-production.zh-CN.md)，看百分位、错误预算、样本量、每任务成本的算例与故障模式清单。再练第 [13-harness](../../lessons/13-harness/README.md)、[14-evaluation](../../lessons/14-evaluation/README.md)、[17-production](../../lessons/17-production/README.md) 课。
