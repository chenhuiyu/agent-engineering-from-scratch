# 面试题库：A. Coding

[English](interview-coding.md)

20 道题，附答题要点。[← 返回题库主页](INTERVIEW.zh-CN.md)

## A. Coding

![Coding 题型地图：正确性与失败（6 道）](diagrams/mermaid/interview-coding-map-correctness.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    B["Correctness under failure"] --> B1["Q1 cursor pagination"]
    B --> B2["Q2 HTTP timeout on a write"]
    B --> B3["Q9 exactly-once"]
    B --> B4["Q15 retry policy"]
    B --> B5["Q16 idempotent tools"]
    B --> B6["Q8 checkpoints"]
```
</details>

![Coding 题型地图：检索与排序（3 道）](diagrams/mermaid/interview-coding-map-retrieval.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    C["Retrieval and ranking"] --> C1["Q5 RRF rank fusion"]
    C --> C2["Q6 retrieval evaluation"]
    C --> C3["Q18 chunk size and BM25"]
```
</details>

![Coding 题型地图：Agent 运行时——循环与上下文（4 道）](diagrams/mermaid/interview-coding-map-runtime-loop.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    D["Agent runtime: loop and context"] --> D1["Q4 stop the agent loop"]
    D --> D2["Q12 minimal agent loop"]
    D --> D3["Q19 compaction"]
    D --> D4["Q7 stale memory"]
```
</details>

![Coding 题型地图：Agent 运行时——工具与流式（3 道）](diagrams/mermaid/interview-coding-map-runtime-tools.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    D["Agent runtime: tools and streaming"] --> D1["Q13 MCP client over JSON-RPC"]
    D --> D2["Q14 timeouts and concurrency"]
    D --> D3["Q20 streaming with tool calls"]
```
</details>

![Coding 题型地图：评测与可观测性（4 道）](diagrams/mermaid/interview-coding-map-eval.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    E["Evaluation and observability"] --> E1["Q11 stochastic agent evaluation"]
    E --> E2["Q17 tracing and context"]
    E --> E3["Q3 structured output vs authorization"]
    E --> E4["Q10 prompt injection"]
```
</details>

### 1. 为什么 cursor 而不是 offset？

- 并发写入时 offset 不稳定：行会移动，分页会跳过或重复。
- cursor 把位置钉在服务端定义的顺序上，通常是不透明 token，覆盖 `(sort_key, id)`。
- 服务端可以对结果集做快照或版本化，使遍历可重复。
- 检测环路（同一 cursor 出现两次）并强制分页上限；写操作绝不信任客户端传来的 offset。
- Lab：Lesson 02 `http-pagination`。

### 2. 写操作 HTTP 超时意味着什么？

- 结果未知：请求可能已执行、已失败，也可能还在运行。
- 非幂等写操作绝不能盲目重试；先通过读取资源或状态接口对账。
- 只用稳定的 idempotency key 重试，服务端对重复提交做 no-op 处理。
- 用总 deadline 而非单次超时来限时，并把这种不确定性记入日志供运维查看。
- Lab：Lesson 03 `async-resilience`、Lesson 20 `retry`、Lesson 28 `outbox`。

### 3. 结构化输出与授权有什么区别？

- 结构化输出只约束响应的形状（JSON schema），不说明该操作是否被允许。
- 授权是业务决策，由可信组件基于已验证身份和策略做出。
- 绝不能让模型自我授权：工具层按调用者、资源和动作对照外部策略检查。
- schema 校验只能发现格式错误；策略检查才能发现形状合法但被禁止的操作。
- Lab：Lesson 05 `tool-calling`、Lesson 16 `security`。

### 4. 如何终止 Agent Loop？

- 硬上限：每轮迭代前检查最大步数、wall-clock deadline 和 token/费用预算。
- 显式终态：`done` 工具结果、无待处理工具调用的最终答案，或声明失败。
- 检测停滞：同一工具调用、同一参数重复 N 次且状态无变化，就是循环，不是进展。
- 终止时返回部分结果加上已尝试步骤的 trace，而不是一个光秃秃的错误。
- Lab：Lesson 06 `agent-loop`。

### 5. 为何 RRF 而不是原分数相加？

- BM25 分数和 embedding 余弦分数量纲不同，直接相加会让某一路检索器任意主导结果。
- RRF 只用排名：`sum(1 / (k + rank))`，各路检索器在同一尺度上贡献。
- 常数 `k`（常用 60）会削弱第 1 名相对第 2 名的优势。
- 代价：按排名融合丢掉了分数差距，同一检索器内部的相关性大差距变得不可见。
- Lab：Lesson 23 `hybrid`。

### 6. 如何评估检索？

- 建标注集：带已知相关文档 ID 的 query，覆盖实际服务的 query 类型。
- 报告 recall@k 和 nDCG@k，不只看 precision；检索失败通常是召回失败。
- 按 query 类型、文档新旧、语言切片，聚合指标会掩盖出问题的切片。
- 单独检查最终答案：检索集好也可能答案差，反之亦然。
- Lab：Lesson 09 `rag-retrieval`、Lesson 24 `retrieval-metrics`。

### 7. 如何处理过期记忆？

- 每条记忆都带 provenance（来源、作者）、版本和时间戳；没有这些就不予信任。
- 过期要显式：按记忆类型设 TTL，高风险事实读取时对照 source of truth 重新验证。
- 冲突按新近程度加权威性解决，落败版本保留而非删除，使合并可审计。
- 删除必须扩散：从存储、索引和缓存上下文中一并清除。
- Lab：Lesson 10 `memory`、Lesson 25 `memory-versioning`。

### 8. 检查点应该包含什么？

- 任务 ID、运行版本、已完成步骤及其输入输出，以及产出的 artifact。
- 重试状态：尝试次数、最近一次错误、哪些外部副作用已经发生。
- 足够恢复而不重跑已完成工作的上下文，但不含 secret 和无界历史。
- 恢复时先对账外部副作用：标记为已完成的步骤必须验证，不能假定。
- Lab：Lesson 27 `checkpoint`。

### 9. 能保证 exactly-once 吗？

- 不能跨网络边界保证：超时会让结果未知，实践中投递是 at-least-once。
- 诚实的契约是 at-least-once 投递加幂等消费者，以稳定 request ID 为键。
- 显式定义事务边界：什么是原子的，什么事后对账。
- 外部供应商可能根本不提供幂等性；那就在自己一侧去重，并接受一个对账窗口。
- Lab：Lesson 28 `outbox`。

### 10. 如何防 prompt injection？

- 把模型输出和检索到的数据都当作不可信输入，绝不当作指令。
- 强制信任边界：工具独立于 prompt 的说法做授权检查。
- 收紧工具面：最小权限凭证、allow-list 动作、不可逆操作设审批关卡。
- 追踪数据 provenance，网页里的一句话不能变成外泄或付款的命令。
- 仅靠 prompt 的防御都不充分；防御要分层，且保证是有界的。
- Lab：Lesson 16 `security`。

### 11. 随机 Agent 如何评估？

- 固定任务集、模型、temperature，条件允许时固定 seed，然后每个任务跑 N 次。
- 报告带置信区间的通过率；随机系统跑一次是轶事，不是证据。
- 检查中间状态和 trace，不只看最终答案，才能区分蒙对和规划正确。
- 用配对比较（同一任务、两个版本）和独立任务集，避免在基准上过拟合。
- Lab：Lesson 14 `evaluation`、Lesson 33 `paired-evals`。

![如何着手一道 Coding 题](diagrams/mermaid/interview-coding-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    S["Read the question: which invariant is tested?"] --> I["Name the concept and the lab"]
    I --> M["State the mechanism in one sentence"]
    M --> E["Edge cases: timeout, crash, stale data, adversarial input"]
    E --> T["How to test it: fake model, labeled set, replay"]
    T --> A["Answer: invariant, mechanism, trade-off, lab"]
    E -->|stuck| R["Re-read the answer outline"]
    R --> M
```
</details>

### 12. 从零写一个最小 Agent Loop。

- 循环：prompt 模型、解析响应、执行工具调用、追加结果，重复直到完成或触及上限。
- 工具结果必须以 tool message 追加，不能并进 user message，否则模型会丢失调用与响应的配对。
- 执行前按 schema 校验工具调用；格式错误的调用是模型可以纠正的错误，不是 crash。
- 控制 transcript 预算：每轮统计 token，上下文满之前先压缩或截断。
- 用返回固定工具调用的假模型测试 loop，这样 loop 逻辑不用调 API 也能测。
- Lab：Lesson 06 `agent-loop`。

### 13. 实现一个最小 MCP 客户端调用（JSON-RPC）。

- 发送 request 对象：`jsonrpc: "2.0"`、唯一 `id`、`method`、`params`；服务端响应必须回显同一 `id`。
- 区分 result 和 error：error 响应带 `code` 和 `message`，绝不能当作工具结果解析。
- notification 没有 `id`，不期待响应；request 按 `id` 而非到达顺序匹配响应。
- 处理生命周期：`initialize` 握手、能力协商，然后 `tools/list` 和 `tools/call`。
- 待处理请求要设超时并显式失败，不能让它一直悬着。
- Lab：Lesson 11 `mcp`。

### 14. 异步工具调用如何设超时和并发？

- 单次调用设 per-call timeout，整轮 agent turn 设总 deadline；deadline 优先。
- 超时时取消底层任务并释放资源；超时后还继续跑的调用就是泄漏。
- 用 semaphore 限制并发，而不是无界任务列表，避免一个慢工具一下 spawn 上千个请求。
- 施加 backpressure：队列满时降载或返回部分结果，而不是无界接受工作。
- Lab：Lesson 03 `async-resilience`、Lesson 38 `backpressure`。

### 15. 为不稳定的模型 API 设计重试策略。

- 只重试瞬时失败：429、5xx、网络错误。绝不重试 400 或确定性内容错误。
- 指数退避加 jitter，避免一群重试客户端同步成 thundering herd。
- 限制总尝试次数和总耗时；每次请求的重试预算防止一次调用耗尽整个 deadline。
- 遵守 `Retry-After` 响应头，429 是全局减速的信号，不只针对这次请求。
- 每次尝试按错误类别记日志，让重试风暴在指标里可见。
- Lab：Lesson 20 `retry`。

### 16. 让工具调用在重试和 crash 后幂等。

- idempotency key 从请求本身派生（任务 ID + 步骤 + 参数 hash），而不是每次尝试随机生成 UUID。
- 服务端存 key 和结果；重放返回已存结果，不重新执行。
- 把执行建模为状态机（`pending` → `running` → `done`/`failed`），副作用发生前先持久化状态。
- crash 恢复时，`running` 步骤先查询外部系统对账，再决定是否重跑。
- key 有过期窗口；写明窗口，因为过期后重放就是一次新的执行。
- Lab：Lesson 28 `outbox`。

### 17. trace 里记什么，如何传播上下文？

- 每个模型调用、工具调用、检索步骤各一个 span，属性包括：模型、token 数、时延、工具名、参数 hash。
- trace ID 和 span ID 要贯穿每一跳，包括异步任务和工具服务端，让一次请求对应一条 trace。
- 输入输出有选择地记录：完整 prompt 有用但可能含 PII，采样或脱敏处理。
- 错误挂在失败的那个 span 上，带错误类别和重试次数，才能定位出问题的那一跳。
- trace 用于诊断；指标和评估用于评判质量。两者不要混淆。
- Lab：Lesson 15 `observability`。

### 18. chunk 大小和 overlap 如何影响 BM25 检索？

- BM25 按词频和长度归一化给 chunk 打分，chunk 太长会稀释单个匹配词。
- 小 chunk 命中精准但丢掉答案需要的周围上下文；大 chunk 保留上下文但引入噪声。
- overlap 保留被切在边界上的句子；overlap 太多会膨胀索引并返回近重复 chunk。
- 按标注 query 的 recall@k 调 chunk 大小，凭直觉不行；语料变化后要重调。
- Lab：Lesson 21 `chunking`、Lesson 22 `bm25`。

### 19. 如何压缩长对话而不丢失关键信息？

- 分阶段摘要：把最旧的轮次压成结构化摘要（决策、事实、待办项），最近轮次保留原文。
- 把 agent 后续会据以行动的事实——用户约束、已确认的值、待处理的工具副作用——作为显式字段保存，而不是写成散文。
- 摘要要版本化，原始 transcript 保持可检索，压缩坏了才能诊断。
- 度量压缩质量：同一批下游任务在压缩前后各跑一次，比较通过率。
- Lab：Lesson 26 `compaction`。

![好的 vs 弱的 Coding 回答](diagrams/mermaid/interview-coding-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart LR
    subgraph Good["Strong answer"]
        G1["Invariant first"]
        G2["Mechanism and why it works"]
        G3["Trade-off named"]
        G4["Edge case and a test"]
    end
    subgraph Weak["Weak answer"]
        W1["Restates the question"]
        W2["Vague: handle it carefully"]
        W3["No trade-off"]
        W4["No test or lab"]
    end
    G1 --> G2 --> G3 --> G4
    W1 --> W2 --> W3 --> W4
```
</details>

### 20. 如何流式返回含工具调用的模型响应？

- 增量解析 SSE 流：累积文本增量，累积不完整的工具调用参数，直到调用完整。
- 绝不用不完整的参数 JSON 执行工具调用；等到标志调用完成的 finish reason 再执行。
- 文本边到边向用户流式输出，但工具执行要等完整调用组装好并通过 schema 校验。
- time-to-first-token 和总时延分开报告；首 token 快可能掩盖工具往返慢。
- 流中断时丢弃未完成的那一轮，从最近已提交状态重试，而不是从半解析的调用继续。
- Lab：Lesson 19 `streaming`。

---

[题库主页](INTERVIEW.zh-CN.md) · [B. System design](interview-system-design.zh-CN.md) →
