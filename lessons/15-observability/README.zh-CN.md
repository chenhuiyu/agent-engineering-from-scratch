# Tracing、Metrics 与 Debugging

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/15-observability/notebook.ipynb)

[English](README.md) · [课程主页](../../README.zh-CN.md)

## 1. 原理与基础知识

Trace 表示一次请求的因果执行链，span 表示模型或工具调用。p95 是尾部延迟指标；nearest-rank 定义为排序后第 ceil(0.95n) 个值。错误率、Token、成本和延迟应按阶段归因。

图：Span 组成 Trace，延迟从分布中读取——p50 看典型情况，p95 看尾部。

![Tracing、Metrics 与 Debugging — 图表](../../docs/diagrams/mermaid/15-observability.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Request"] --> B["Span model call"]
    A --> C["Span tool call"]
    B --> D["Trace"]
    C --> D
    D --> E["Collect durations"]
    E --> F["p50 typical"]
    E --> G["p95 tail"]
```
</details>

## 2. 工程案例与运行机制

将 20 个时延排序，p95 取第 19 个。空集返回 None；负值、NaN 或无穷时延无效。

图：一个 trace id 把多个 span 连起来，每个 span 带父 span id、工具名、时长、状态和 token 用量；挂钟报时间，单调钟量耗时，敏感参数默认不记日志。

![Trace 结构：span、ID 与时钟 — 图表](../../docs/diagrams/mermaid/15-observability-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["One request"] --> B["Trace id"]
    B --> C["Span: tool name"]
    C --> D["Span: parent span id"]
    C --> E["Span: duration"]
    C --> F["Span: status"]
    C --> G["Span: token usage"]
    D --> H["Spans join into a trace"]
    I["Clocks"] --> J["Wall clock: when"]
    I --> K["Monotonic clock: elapsed time"]
    L["Never log by default"] --> M["Sensitive prompts and tool args"]
```
</details>

## 3. 动手实验

实现 summarize(spans)，每个 span 有 duration_ms 与 ok，返回 count、errors、p95_ms；拒绝非法时延。

先阅读 [exercise.py](exercise.py) 与 [test_lab.py](test_lab.py)，写下输入、输出、不变量和错误路径，再实现练习。不要先复制答案。

```bash
python scripts/check.py 15-observability --exercise
```

完成后对照 [solution.py](solution.py)，解释每个分支存在的原因。

## 4. 进阶作业

构建 parent-child trace，计算关键路径而不是把并行 span 延迟相加；设计脱敏和采样策略。

## 5. 验收与面试

- 给出正常、边界、失败各一个例子并新增测试。
- 解释这个实现的时间与空间复杂度、适用范围与生产缺口。
- 写一份简短设计决策记录：方案、替代方案、代价、监控指标。

图：p95 用最近秩 ceil(0.95*n)；p50 是典型值，p95 是尾部；智能体变慢可能是串行工具调用、供应商慢、重试或上下文过大。

![读延迟：p50、p95 与变慢的原因 — 图表](../../docs/diagrams/mermaid/15-observability-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["summarize spans"] --> B["count, errors"]
    B --> C["p95 nearest rank: ceil 0.95 n"]
    C --> D["p50 typical, p95 tail"]
    D --> E["Slow agent? Check:"]
    E --> F["Many sequential tool calls"]
    E --> G["Slow provider"]
    E --> H["Retries"]
    E --> I["Oversized context"]
    J["Small samples"] --> K["Percentile estimates unstable"]
```
</details>

## 6. 延伸学习


- [OpenTelemetry GenAI semantic conventions](https://github.com/open-telemetry/semantic-conventions-genai)
- [OpenTelemetry Python](https://opentelemetry.io/docs/languages/python/)

## 运行

两种运行方式：在仓库根目录用 `python scripts/check.py 15-observability` 本地运行，或点击顶部的 **Open in Colab** 徽章直接在浏览器里运行交互式笔记本，无需配置。笔记本展示标注了 p50/p95 的延迟分布直方图，以及一次请求的追踪 span 瀑布图。

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

Log 是事件，Metric 聚合测量，Trace 连接有因果关系 Span。模型工具调用带 trace/父 span/时长/终态。默认不记录敏感原 Prompt 或密钥。Trace 采样可偏错误率除非知道纳入概率。

### 先预测，再看答案

**问题：** 端到端1秒，两并行 Span 各.8秒。为何和1.6秒？

<details><summary>完整参考解析</summary>

墙钟重叠；和是工作量非关键路径延迟。同域单调时钟量始终，跨进程需同步或因果解释。分排队与执行。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
import math

def summarize(spans):
    spans = list(spans)
    durations = sorted(s["duration_ms"] for s in spans)
    if any(not math.isfinite(d) or d < 0 for d in durations): raise ValueError("invalid duration")
    n = len(durations)
    return {"count":n,"errors":sum(not s["ok"] for s in spans),"p95_ms":durations[math.ceil(.95*n)-1] if n else None}
```

</details>

```bash
python scripts/check.py 15-observability
python scripts/check.py 15-observability --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

模型检索工具发嵌套 Span、稳定 ID/错误类。测父关联、异常终态、隐私脱敏和取消。分任务工具尾延迟；按已知概率采失败，不直接比采样比例。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
