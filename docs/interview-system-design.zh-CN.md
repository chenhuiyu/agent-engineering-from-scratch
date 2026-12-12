# 面试题库：B. System design

[English](interview-system-design.md)

20 道题，附答题要点。[← 返回题库主页](INTERVIEW.zh-CN.md)

## B. 系统设计

![系统设计题型地图：20 道题按主题分组](diagrams/mermaid/interview-system-design-1.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["System design drills: 20 questions"] --> F["Q21 when to avoid agents"]
    A --> B["Agent products"]
    A --> C["Platform"]
    A --> D["Data and memory"]
    A --> E["Quality, cost and safety"]
    B --> B1["Q22 customer-service agent"]
    B --> B2["Q23 deep-research agent"]
    B --> B3["Q30 voice agent"]
    B --> B4["Q31 coding agent"]
    B --> B5["Q40 personal knowledge agent"]
    C --> C1["Q24 production agent platform"]
    C --> C2["Q25 MCP server"]
    C --> C3["Q29 durable workflow engine"]
    C --> C4["Q39 long-running agent jobs"]
    C --> C5["Q36 release gates"]
    D --> D1["Q26 memory system"]
    D --> D2["Q27 multi-agent research team"]
    D --> D3["Q32 retrieval at scale"]
    D --> D4["Q35 multi-tenant support agent"]
    E --> E1["Q28 eval harness"]
    E --> E2["Q33 guardrails and red-team"]
    E --> E3["Q34 cost without quality loss"]
    E --> E4["Q37 observability pipeline"]
    E --> E5["Q38 human-in-the-loop approval"]
```
</details>

### 21. 什么时候不该用 Agent？

- 固定可预测路径属于确定性工作流：更便宜、更快、可测试、可审计。
- 用同一套评估集在准确率、成本、时延上比较 agent 和工作流，再做选择。
- 只有输入空间开放、计划无法事先枚举时才用 agent。
- 常见形态是混合：工作流骨架加一个真正可变的 agent 步骤。
- Lab：Lesson 07 `workflows-planning`。

![Agent 还是确定性工作流：如何判断](diagrams/mermaid/interview-system-design-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    Q["Is the input space open-ended?"] -->|No: fixed path| W["Deterministic workflow"]
    Q -->|Yes| A["Can the plan be enumerated in advance?"]
    A -->|Yes| W
    A -->|No| G["Agent"]
    W --> W1["Cheaper, faster, testable, auditable"]
    G --> G1["Hybrid: workflow skeleton plus one agent step"]
    G --> G2["Compare on the same eval set: accuracy, cost, latency"]
```
</details>

### 22. 设计一个客服 Agent。

- 先从支持分类出发：哪些意图可自动化，哪些需要人工，每类的策略是什么。
- 读工具用已认证的客户身份访问订单/CRM 系统；写工具（退款、取消）需要审批和审计日志。
- 每个答案都要以检索到的政策和账户数据为依据；拒绝必须引用所依据的政策条款。
- 升级是头等路径：带完整上下文的 warm handoff，不是死胡同。
- 按意图切片评估解决率、升级质量和政策违规数。
- Lab：Lesson 06 `agent-loop`、Lesson 29 `approval`。

### 23. 设计一个深度研究 Agent。

- 把问题拆成子问题，规划搜索顺序，跟踪哪些子问题已回答。
- 检索是多轮的：搜索、阅读、发现缺口、再搜索；每轮都有时间和工具调用预算。
- 综合答案时引用实际读过的来源，单薄来源支撑的主张要标出来。
- 防漂移：证据与初始框架矛盾时要重新审视计划。
- 对照 gold set 评估答案完整性、引用 precision 和幻觉率。
- Lab：Lesson 07 `workflows-planning`、Lesson 09 `rag-retrieval`、Lesson 37 `grounding`。

### 24. 设计一个生产级 Agent 平台。

- 控制面（部署、配置、路由、配额）与数据面（agent 运行、工具调用、trace）分离。
- 一切都要版本化：prompt、工具、模型、策略，任何一次运行都能从配置复现。
- 多租户从一开始就做：身份、配额、数据隔离是平台问题，不是每个 agent 各自 hack。
- 共享服务只做一次：评估框架、tracing、secret、限流、成本核算。
- 用金丝雀发布和每个 agent 的 kill switch 上线；一个坏 prompt 就是一次生产事故。
- Lab：Lesson 17 `production`、Lesson 30 `tenant-isolation`、Lesson 35 `release-gates`。

![系统设计全流程](diagrams/mermaid/interview-system-design-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    S["Requirements and support taxonomy"] --> T["Tools: reads vs writes, approval, audit log"]
    T --> D["Data: grounding, memory, tenancy"]
    D --> G["Guardrails: input, tool calls, output"]
    G --> E["Evals: fixed tasks, trace scoring, slices"]
    E --> R["Rollout: canary, kill switch, rollback"]
    R --> O["Observability: success rate, p95, cost per task"]
```
</details>

### 25. 设计一个 MCP 服务器。

- 工具暴露严格 schema：名称、描述、输入 schema、声明的副作用。
- 每个调用者都要认证，每个工具、每个资源都要授权；服务端绝不信任客户端自称的身份。
- 服务端校验参数，返回带类型的错误，读工具要能反复安全调用。
- 尽可能无状态；会话状态放在调用者的 checkpoint 里，不放在服务端内存。
- 每次调用记日志：调用者身份和参数 hash，供审计和调试。
- Lab：Lesson 11 `mcp`。

### 26. 为长期运行的 Agent 设计记忆系统。

- 按生命周期分记忆：工作上下文（本次会话）、情景记忆（过往会话）、语义记忆（稳定事实）。
- 写入经过提取和验证：事实连同来源、置信度、时间戳存储，不是存原始文本。
- 读取即检索：按新近程度、相关性、重要性查询再重排，让 agent 只看到少数关键记忆。
- 过期或被反驳的记忆被 supersede，而不是悄悄覆盖；历史保持可查询。
- 隐私内置：按用户隔离、按请求删除，不通过共享索引跨用户泄漏。
- Lab：Lesson 10 `memory`、Lesson 25 `memory-versioning`、Lesson 26 `compaction`。

### 27. 设计一个多 Agent 研究团队。

- 角色分工加明确契约：planner、研究员、critic、synthesizer，各自有自己的工具和上下文。
- 沟通用结构化消息加显式交接，而不是会漂移的共享自由文本频道。
- critic 的职责是挑战主张、核查引用；没有它，团队会在自信的错误上收敛。
- 限制交互：最大轮数、收敛标准，团队卡住时回退到单 agent 答案。
- 同任务上把团队与单 agent 对比评估；协调成本必须由更好的答案来偿还。
- Lab：Lesson 12 `multi-agent`。

### 28. 设计一个 Agent 评估框架。

- 任务固定、版本化、无需人工可运行；每个任务有确定性检查器或 rubric。
- 端到端运行 agent 并对 trace 打分，不只看最终答案：工具用得对不对、顺序对不对、参数对不对？
- 评估集与开发集分离；在评估集上调参就是自欺欺人。
- 每次运行都存下来：配置、trace、分数、成本，回归才能归因到某次改动。
- 报告带置信区间和按任务切片；聚合通过率会掩盖出问题的类别。
- Lab：Lesson 13 `harness`、Lesson 14 `evaluation`、Lesson 33 `paired-evals`、Lesson 34 `trace-evals`。

### 29. 设计一个 durable 工作流引擎。

- 步骤运行前先持久化；crash 后引擎从最近已提交步骤恢复，而不是从头开始。
- 外部副作用走 outbox：先记录意图，再投递，再标记完成，不丢失也不双发。
- 人工审批是带超时和升级的一等步骤，不是临时暂停。
- 长工作流需要心跳、进度上报，以及取消或单步重跑的能力。
- 工作流要版本化：进行中的运行保留旧定义，新运行用新定义。
- Lab：Lesson 07 `workflows-planning`、Lesson 27 `checkpoint`、Lesson 28 `outbox`、Lesson 29 `approval`。

### 30. 设计一个语音 Agent。

- 链路：语音转文本、agent 回合、文本转语音，每段都流式，把时延控制在几秒内。
- 打断是常态：barge-in 检测要停止生成，并从被打断的轮次重新规划。
- agent 必须处理口吃、半句话和纠正，不用让用户把话全部重说一遍。
- 通话掉线后状态 durable：重连恢复对话，而不是重新开始。
- 按任务完成率和时延评估，不只看 transcript 质量；要在真实通话里测，不要只做文本模拟。
- Lab：Lesson 19 `streaming`。

### 31. 设计一个编程 Agent。

- 给它沙箱：真实仓库、测试运行器、文件编辑工具，任何写入落地前先过 diff 审查。
- 循环是 edit → 跑测试 → 读失败 → 再 edit，迭代次数有上限，停止条件明确。
- 上下文是瓶颈：检索相关文件和符号，而不是把整个仓库倒进 prompt。
- 每个改动都可验证：agent 说“修好了”要靠跑测试验证，不是靠读它的总结。
- 安全：默认无网络访问、沙箱里无凭证，合并前人工审查 diff。
- Lab：Lesson 06 `agent-loop`。

### 32. 设计一个大规模检索系统。

- 两级索引：全量语料用快速近似索引，top 候选再用精确重排。
- 按租户或领域分片，一个租户增长不拖慢另一个的时延，删除也变成按分片的操作。
- 增量更新保持索引新鲜；过期索引是无声的召回回归。
- 缓存热点 query，稳定文档预计算 embedding，但文档变化时要失效。
- 按分片、按 query 类型度量 recall@k 和 p99 时延；规模是按切片解决的问题。
- Lab：Lesson 09 `rag-retrieval`、Lesson 22 `bm25`、Lesson 23 `hybrid`、Lesson 24 `retrieval-metrics`。

### 33. 设计一套 guardrail 和红队方案。

- guardrail 设在三处：输入（prompt injection、PII）、工具调用（授权、参数校验）、输出（政策、幻觉检查）。
- 红队是持续工作，不是上线关卡：固定对抗集加从生产流量里发现的新攻击。
- 每次 guardrail 决策都记日志，带规则和输入，误报才能度量和修复。
- 不可逆操作 fail closed，只读操作可 fail open 并告警；失败模式本身就是设计决策。
- 同时度量攻击成功率和误报率；拦住正常用户的 guardrail 就是 bug。
- Lab：Lesson 16 `security`。

### 34. 怎样降成本而不损害质量？

- 先测基线：每任务成本、token 构成、哪几步占大头。
- 按难度路由：简单任务用便宜模型，困难任务用强模型，难度分类器要校准。
- 积极缓存：稳定前缀用 prompt caching、重复问题用语义缓存、确定性工具用结果缓存。
- 缩小上下文：检索更少但更好的 chunk、压缩历史，因为上下文 token 是持续成本。
- 找 Pareto 前沿：画质量对每任务成本，选满足质量底线的最低成本点。
- 绝不为省钱砍掉安全检查；一次政策违规的代价远大于省下的 token 钱。
- Lab：Lesson 32 `budget`、Lesson 36 `model-routing`。

### 35. 设计多租户客服 Agent。

- 发现：租户身份来自已认证会话，绝不来自模型生成的值或用户提供的字符串。
- 隔离：每次读写都在数据层按租户 ID 划定范围，并用测试证明跨租户读取会失败。
- 工具执行 ACL：agent 只能操作该租户拥有的资源，审批按租户划分。
- 状态、trace、评估按租户分区，一个租户的数据绝不泄漏进另一个租户的评估或日志。
- 按租户定 SLO、按租户做回滚；一个租户的坏发布不是全局故障。
- Lab：Lesson 30 `tenant-isolation`。

### 36. 设计 Agent 的发布关卡。

- 评估关卡：新版本在独立集上必须不差于旧版本，要做显著性检验，不是原始数值比较。
- 安全关卡：红队集必须通过，任何新增失败都阻断发布，无论质量提升多少。
- 成本与时延关卡：p95 或每任务成本翻倍的版本需要显式审批。
- 分阶段发布：内部用户、小租户 cohort、再全量，SLO 跌破自动回滚。
- 每次发布记录配置 hash，回归才能归因和回退。
- Lab：Lesson 35 `release-gates`。

### 37. 设计 Agent 的可观测性 pipeline。

- 三种信号、一个 trace ID：日志（发生了什么）、指标（多频繁、多慢）、trace（哪一跳导致）。
- 关键指标：任务成功率、工具错误率、每任务 token 与成本、时延分位数、guardrail 触发率。
- trace 积极采样，但错误 trace 全保留；成功采样 1% 够用，缺一条错误 trace 不行。
- 按用户可见症状告警（成功率、p95），而不是按原始模型错误，告警要附上失败的 trace。
- 仪表盘按 agent、按租户分；全局平均会掩盖出问题的那个租户。
- Lab：Lesson 15 `observability`、Lesson 34 `trace-evals`。

### 38. 设计 human-in-the-loop 审批。

- 审批请求带完整上下文：拟执行的操作、参数、证据、风险。
- 审批人看到的是 diff，不是摘要：哪个系统、为谁、到底改什么。
- 超时要显式：无人审批时运行暂停或升级，既不悄悄继续也不悄悄死掉。
- 每次决策都记录：谁批的、何时批的、看到了什么，可审计。
- 保持审批队列小：按风险等级审批，评估记录干净的低风险操作自动通过。
- Lab：Lesson 29 `approval`。

### 39. 设计长期运行的 Agent 任务系统。

- 任务是一条 durable 记录：状态、进度、部分结果、恢复点，用户随时可见。
- 工作异步跑；完成时通知用户，而不是让连接一直挂着。
- 进度按有意义的单位报告（已完成子任务、已读文档），不是原始步数。
- 取消和超时是头等功能：取消的任务停止工具调用并释放资源。
- 失败后可从最近检查点重试，失败原因连同 trace 一并呈现。
- Lab：Lesson 27 `checkpoint`、Lesson 29 `approval`。

### 40. 设计一个针对单个用户的知识 Agent（个性化）。

- 个性化来自用户自己的文档和历史，在查询时检索，而不是在用户数据上微调。
- agent 必须知道自己不知道什么，该问就问，而不是编造偏好。
- 偏好会变：版本化存储加时间戳，用户可查看和删除。
- 用户私有上下文与共享知识分离；私有事实绝不进入共享索引或训练集。
- 用用户自己的问题评估，由用户评判，不用通用基准。
- Lab：Lesson 10 `memory`、Lesson 25 `memory-versioning`。

---

← [A. Coding](interview-coding.zh-CN.md) · [题库主页](INTERVIEW.zh-CN.md) · [C. Troubleshooting](interview-troubleshooting.zh-CN.md) →
