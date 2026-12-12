# Agent Engineering from Scratch · 从零到 Agent 架构师

[English](README.md) · [简体中文](README.zh-CN.md)

**从第一性原理实现 Agent，而不只是导入框架。**

v0.8 · 100 个双语动手实验 · Python 3.11+ · 核心实验离线可运行

面向零编程、零 Agent 经验读者，也为有经验的工程师提供深入数学与生产系统路线。专家阶段是能力训练，不保证职业级别。高级实验是教学组件而非生产系统。

![课程地图：从系统基础到架构的六个阶段，通向四个毕业项目](docs/diagrams/mermaid/readme-overview.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A[L0 Systems] --> B[L1 LLM apps] --> C[L2 Runtime] --> D[L3 Context and memory] --> E[L4 Production] --> F[L5 Architecture]
    C --> G[Support capstone]
    D --> H[Knowledge capstone]
    E --> I[Durable workflow capstone]
    F --> J[Research and release capstone]
```

</details>

## 第一次学 Agent？从这里开始

**[零基础入门：Python、终端、第一段代码](textbook/START.zh-CN.md)** · [深入浅出教材版（首批 12 章）](textbook/README.zh-CN.md)

第一遍只读直觉、手算、逐段代码；第二遍进入数学推导、反例与研究实验。无需 API Key 或 GPU。原 100 门课程全部有进阶研读；长篇教材与额外研究 Notebook 分批完成，目前覆盖 12 章。

## 100 门课程进阶研读

[完整双语进阶研读目录](docs/DEEP_DIVES.zh-CN.md) · 每课新增第一性原理、手算反例、扩展实验与设计评审。原有图示、基础实验及 Notebook 保留。

## 快速开始

下载或克隆后在项目根目录执行。`--exercise` 模式在完成学生代码前会故意失败。

```bash
python scripts/check.py
python scripts/check.py 02-http-pagination --exercise
python capstone/demo.py
```

每课都有 `exercise.py`（待实现的学生代码）、`solution.py`（参考实现）和 `test_lab.py`（由 `scripts/check.py` 运行的检查）。其中 8 课有原版 Jupyter notebook，另有 12 个教材章节新增研究 Notebook；原版 Notebook，目录中以 📓 标记，每课页面均可一键打开 Colab。

## 论文阅读与复现

[50 篇双语论文阅读卡及复现方案](papers/README.zh-CN.md)（完整复现尚未运行）。

## 高级算法与系统专题（18 门）

[Agent RL、推理优化、Coding Agent、搜索和约束解码](docs/ADVANCED.zh-CN.md)。

## 12 个端到端项目

[离线可运行项目目录](projects/README.zh-CN.md)（教学基线，尚非真实模型或生产服务）。

## Benchmark 与消融实验

[公开数据集 SciFact 与组件消融](benchmarks/README.zh-CN.md)（结果由可复现工作流产生）。

## 专家系统与机制课程（36 门）

[LLM 数学、RL、搜索、记忆、检索、评估、Coding Agent、多模态与生产可靠性](docs/MASTERY.zh-CN.md)。课程总计 100 门；按目录与各课前置链接学习。

[首批真实 Benchmark 实测结果](benchmarks/RESULTS.zh-CN.md) · [CI run](https://github.com/chenhuiyu/agent-engineering-from-scratch/actions/runs/48977741397)

## 课程目录

按以下顺序学习，编号为稳定 ID。[完整学习计划](docs/STUDY_GUIDE.zh-CN.md) · [参考资料](docs/RESOURCES.zh-CN.md) · [基础知识](docs/foundations/README.zh-CN.md) · [专家课题](docs/EXPERT.zh-CN.md) · [毕业项目](capstone/README.zh-CN.md)

### L0 · 编程与计算机系统基础

![Python 数据结构：Agent runtime 的构成单元](docs/diagrams/mermaid/01-python-data.svg)

| 课程 | 内容要点 |
|---|---|
| [01. Python 数据与消息协议](lessons/01-python-data/README.zh-CN.md) · [进阶](lessons/01-python-data/DEEP_DIVE.zh-CN.md) | 结构化消息、类型记录、JSON 与错误处理：Agent runtime 的 Python 基础。 |
| [02. HTTP、REST API 与游标分页](lessons/02-http-pagination/README.zh-CN.md) · [进阶](lessons/02-http-pagination/DEEP_DIVE.zh-CN.md) · [📓 Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/02-http-pagination/notebook.ipynb) | 方法、状态码与游标分页：可靠的 API 客户端。 |
| [03. 异步 I/O、超时与并发](lessons/03-async-resilience/README.zh-CN.md) · [进阶](lessons/03-async-resilience/DEEP_DIVE.zh-CN.md) · [📓 Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/03-async-resilience/notebook.ipynb) | asyncio、信号量与超时：不阻塞事件循环的并发。 |
| [39. SQL 事务与原子状态更新](lessons/39-sql-transactions/README.zh-CN.md) · [进阶](lessons/39-sql-transactions/DEEP_DIVE.zh-CN.md) | 决策记录与预算扣减一次提交或回滚：条件 UPDATE 与操作 ID。 |

### L1 · LLM 应用工程

![LLM 基础：token、概率与结构化输出](docs/diagrams/mermaid/04-llm-foundations.svg)

| 课程 | 内容要点 |
|---|---|
| [18. 数值稳定性与采样](lessons/18-sampling/README.zh-CN.md) · [进阶](lessons/18-sampling/DEEP_DIVE.zh-CN.md) | 数值稳定的 softmax、温度与 nucleus 采样。 |
| [04. LLM 基础与结构化输出](lessons/04-llm-foundations/README.zh-CN.md) · [进阶](lessons/04-llm-foundations/DEEP_DIVE.zh-CN.md) · [📓 Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/04-llm-foundations/notebook.ipynb) | 自回归预测、token 化与 schema 约束输出。 |
| [19. 流式响应与事件组装](lessons/19-streaming/README.zh-CN.md) · [进阶](lessons/19-streaming/DEEP_DIVE.zh-CN.md) | 把分块缓存成完整事件：以显式结束信号为准。 |
| [20. Deadline、重试与抖动](lessons/20-retry/README.zh-CN.md) · [进阶](lessons/20-retry/DEEP_DIVE.zh-CN.md) | 分类重试、带抖动的指数退避、单一单调 deadline。 |

### L2 · Agent 运行时与编排

![Agent 循环：观察、行动、停止](docs/diagrams/agent-loop.svg)

| 课程 | 内容要点 |
|---|---|
| [05. Tool Calling 与工具契约](lessons/05-tool-calling/README.zh-CN.md) · [进阶](lessons/05-tool-calling/DEEP_DIVE.zh-CN.md) | 命名、可校验的工具注册表：模型提议，代码决定。 |
| [06. Agent Loop 与终止条件](lessons/06-agent-loop/README.zh-CN.md) · [进阶](lessons/06-agent-loop/DEEP_DIVE.zh-CN.md) · [📓 Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/06-agent-loop/notebook.ipynb) | 观察—行动循环：显式终止条件与步数预算。 |
| [07. Workflow、规划与 DAG](lessons/07-workflows-planning/README.zh-CN.md) · [进阶](lessons/07-workflows-planning/DEEP_DIVE.zh-CN.md) | 顺序链、路由、fan-out 与 DAG 规划：依赖须校验。 |
| [11. MCP 与 JSON-RPC 基础](lessons/11-mcp/README.zh-CN.md) · [进阶](lessons/11-mcp/DEEP_DIVE.zh-CN.md) | MCP 背后的 JSON-RPC 信封、生命周期与能力协商。 |
| [12. Multi-Agent 路由与交接](lessons/12-multi-agent/README.zh-CN.md) · [进阶](lessons/12-multi-agent/DEEP_DIVE.zh-CN.md) | 专业角色、路由与交接：副作用须有唯一负责人。 |

### L3 · 上下文、检索与记忆

![RAG 流水线：一次摄取，每次查询都检索](docs/diagrams/rag-pipeline.svg)

| 课程 | 内容要点 |
|---|---|
| [08. Context Engineering 与预算分配](lessons/08-context-engineering/README.zh-CN.md) · [进阶](lessons/08-context-engineering/DEEP_DIVE.zh-CN.md) | 每次模型调用放什么内容，以及如何做预算。 |
| [09. Embedding、向量检索与 RAG](lessons/09-rag-retrieval/README.zh-CN.md) · [进阶](lessons/09-rag-retrieval/DEEP_DIVE.zh-CN.md) · [📓 Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/09-rag-retrieval/notebook.ipynb) | 稀疏、稠密与混合检索，支撑有证据的生成。 |
| [21. 文档切分、索引与溯源](lessons/21-chunking/README.zh-CN.md) · [进阶](lessons/21-chunking/DEEP_DIVE.zh-CN.md) | 带来源、偏移与版本的重叠切片。 |
| [22. BM25 关键词检索](lessons/22-bm25/README.zh-CN.md) · [进阶](lessons/22-bm25/DEEP_DIVE.zh-CN.md) | IDF、词频饱和与长度归一化：精确词项检索。 |
| [23. 混合检索与 RRF](lessons/23-hybrid/README.zh-CN.md) · [进阶](lessons/23-hybrid/DEEP_DIVE.zh-CN.md) | RRF 融合稀疏与稠密排序，无需比较原始分数。 |
| [24. 召回、MRR 与 nDCG](lessons/24-retrieval-metrics/README.zh-CN.md) · [进阶](lessons/24-retrieval-metrics/DEEP_DIVE.zh-CN.md) | 检索指标：空标注需有明确策略。 |
| [10. 短期、长期记忆与 SQLite](lessons/10-memory/README.zh-CN.md) · [进阶](lessons/10-memory/DEEP_DIVE.zh-CN.md) | 工作记忆、情景、语义与程序记忆：带来源与删除机制。 |
| [25. 版本化记忆与冲突处理](lessons/25-memory-versioning/README.zh-CN.md) · [进阶](lessons/25-memory-versioning/DEEP_DIVE.zh-CN.md) | 乐观并发：版本化写入、显式冲突、合并或拒绝。 |
| [26. 上下文压缩与证据保留](lessons/26-compaction/README.zh-CN.md) · [进阶](lessons/26-compaction/DEEP_DIVE.zh-CN.md) | 压缩保留目标、决策与原始证据引用。 |
| [37. 证据溯源与引用验证](lessons/37-grounding/README.zh-CN.md) · [进阶](lessons/37-grounding/DEEP_DIVE.zh-CN.md) | 引用须指向可访问来源并真正支持主张。 |
| [43. 记忆血缘、删除传播与派生产物](lessons/43-memory-lineage/README.zh-CN.md) · [进阶](lessons/43-memory-lineage/DEEP_DIVE.zh-CN.md) | 删除影响是派生图上的传递闭包。 |

### L4 · 可靠、安全的生产系统

![生产拓扑：每个不可逆副作用都有唯一负责人](docs/diagrams/production-topology.svg)

| 课程 | 内容要点 |
|---|---|
| [13. Harness、事务与幂等](lessons/13-harness/README.zh-CN.md) · [进阶](lessons/13-harness/DEEP_DIVE.zh-CN.md) · [📓 Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/13-harness/notebook.ipynb) | 模型之外的 runtime：持久状态、幂等键与恢复。 |
| [27. 持久化任务检查点](lessons/27-checkpoint/README.zh-CN.md) · [进阶](lessons/27-checkpoint/DEEP_DIVE.zh-CN.md) | 成功后持久化：崩溃后从检查点恢复，而非重跑。 |
| [28. 事务 Outbox 与去重](lessons/28-outbox/README.zh-CN.md) · [进阶](lessons/28-outbox/DEEP_DIVE.zh-CN.md) | 业务变更与 outbox 事件同一事务：至少一次投递。 |
| [16. 安全、权限与人工审批](lessons/16-security/README.zh-CN.md) · [进阶](lessons/16-security/DEEP_DIVE.zh-CN.md) | Prompt 注入防御：权限在模型之外执行。 |
| [29. 审批绑定与防重放](lessons/29-approval/README.zh-CN.md) · [进阶](lessons/29-approval/DEEP_DIVE.zh-CN.md) | 审批绑定 actor、action、规范化参数、有效期与 nonce。 |
| [30. 多租户隔离与检索 ACL](lessons/30-tenant-isolation/README.zh-CN.md) · [进阶](lessons/30-tenant-isolation/DEEP_DIVE.zh-CN.md) | 排序前执行授权，而非生成后过滤。 |
| [17. 生产可靠性与 Circuit Breaker](lessons/17-production/README.zh-CN.md) · [进阶](lessons/17-production/DEEP_DIVE.zh-CN.md) | Liveness 与 readiness、超时、熔断与限流。 |
| [31. Token Bucket 限流与准入](lessons/31-rate-limit/README.zh-CN.md) · [进阶](lessons/31-rate-limit/DEEP_DIVE.zh-CN.md) | 按补充速率准入：允许突发，其余拒绝。 |
| [32. 成本预算与预留](lessons/32-budget/README.zh-CN.md) · [进阶](lessons/32-budget/DEEP_DIVE.zh-CN.md) | 调用前预留最坏成本，结束后按真实用量结算。 |
| [15. Tracing、Metrics 与 Debugging](lessons/15-observability/README.zh-CN.md) · [进阶](lessons/15-observability/DEEP_DIVE.zh-CN.md) · [📓 Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/15-observability/notebook.ipynb) | 日志、指标与 trace：把一次请求内的 span 串起来。 |
| [38. 有界队列与背压](lessons/38-backpressure/README.zh-CN.md) · [进阶](lessons/38-backpressure/DEEP_DIVE.zh-CN.md) | Little 定律、有界准入与过载时显式拒绝。 |
| [40. 确定性重放与事件溯源执行](lessons/40-deterministic-replay/README.zh-CN.md) · [进阶](lessons/40-deterministic-replay/DEEP_DIVE.zh-CN.md) | 按顺序折叠事件历史重建状态：记录非确定性输入，永不重执行。 |
| [41. 分布式 Worker 租约与 Fencing Token](lessons/41-fencing-tokens/README.zh-CN.md) · [进阶](lessons/41-fencing-tokens/DEEP_DIVE.zh-CN.md) | 单调递增的 fencing token：拒绝过期 worker 的写入。 |
| [42. Prompt Injection 与权限信任边界](lessons/42-authority-boundaries/README.zh-CN.md) · [进阶](lessons/42-authority-boundaries/DEEP_DIVE.zh-CN.md) | 工具输出只是数据，不是授权：runtime 是引用监控器。 |
| [44. Trace 采样与无偏指标估计](lessons/44-trace-sampling/README.zh-CN.md) · [进阶](lessons/44-trace-sampling/DEEP_DIVE.zh-CN.md) | Head 与 tail 采样；Horvitz–Thompson 加权恢复无偏估计。 |

### L5 · 评估、优化与架构

![评估：度量任务本身，而非表达流畅度](docs/diagrams/mermaid/14-evaluation.svg)

| 课程 | 内容要点 |
|---|---|
| [14. Evaluation 与回归测试](lessons/14-evaluation/README.zh-CN.md) · [进阶](lessons/14-evaluation/DEEP_DIVE.zh-CN.md) · [📓 Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/14-evaluation/notebook.ipynb) | 黄金数据集与留出用例：任务成功与表达流畅分开度量。 |
| [33. 配对评估与 Bootstrap 置信区间](lessons/33-paired-evals/README.zh-CN.md) · [进阶](lessons/33-paired-evals/DEEP_DIVE.zh-CN.md) | 相同任务上的配对比较与 bootstrap 区间。 |
| [34. 轨迹评估与状态验证](lessons/34-trace-evals/README.zh-CN.md) · [进阶](lessons/34-trace-evals/DEEP_DIVE.zh-CN.md) | 评估 trace 与最终状态，而非流畅的最终答案。 |
| [35. 灰度发布与门槛](lessons/35-release-gates/README.zh-CN.md) · [进阶](lessons/35-release-gates/DEEP_DIVE.zh-CN.md) | 小流量 canary：监控、回滚与预定义门槛。 |
| [36. 模型级联与质量成本前沿](lessons/36-model-routing/README.zh-CN.md) · [进阶](lessons/36-model-routing/DEEP_DIVE.zh-CN.md) | 简单任务走低成本模型，不确定时升级；质量—时延—成本 Pareto 前沿。 |
| [45. 置信度校准与选择性预测](lessons/45-calibration-abstention/README.zh-CN.md) · [进阶](lessons/45-calibration-abstention/DEEP_DIVE.zh-CN.md) | Brier 分数、覆盖率与选择性风险；阈值只在验证集上拟合。 |
| [46. 评估数据泄漏与分组留出](lessons/46-grouped-eval-splits/README.zh-CN.md) · [进阶](lessons/46-grouped-eval-splits/DEEP_DIVE.zh-CN.md) | 按 group ID 划分，而非按行：近重复样本不跨越训练/测试边界。 |

## 基础知识长讲义

配合对应实验使用的长篇讲义：概念、实例、边界情况与附加练习，每篇按 150 行以内拆成多部分，从第 1 部分开始读，第 1 部分列出全部篇目。

![LLM 基础：预测就是全部诀窍，其余都是脚手架](docs/diagrams/mermaid/foundations-03-llm.svg)

| 讲义 | 内容要点 |
|---|---|
| [Python 工程基础，第 1 部分](docs/foundations/01-python.zh-CN.md) | 从一次请求到一个可靠函数：第 1–3 课的数据结构、类型、校验与授权。 |
| [Python 工程基础，第 2 部分](docs/foundations/01-python-part-2.zh-CN.md) | 别名陷阱：可变默认参数与被共享的历史列表。 |
| [Python 工程基础，第 3 部分](docs/foundations/01-python-part-3.zh-CN.md) | 确定性测试即契约：注入依赖，而非每次都调真实 API。 |
| [HTTP、API、数据库与异步基础，第 1 部分](docs/foundations/02-http.zh-CN.md) | 第 2–3 课的方法、状态码与分页；幂等与租户隔离在后续章节回归。 |
| [HTTP、API、数据库与异步基础，第 2 部分](docs/foundations/02-http-part-2.zh-CN.md) | 只重试瞬时故障；超时不证明写入失败；带抖动的退避。 |
| [HTTP、API、数据库与异步基础，第 3 部分](docs/foundations/02-http-part-3.zh-CN.md) | 行、主键、索引与事务；参数化查询，绝不拼接字符串。 |
| [LLM、概率与推理基础，第 1 部分](docs/foundations/03-llm.zh-CN.md) | LLM 预测下一段文本：其余一切都是围绕预测的脚手架。 |
| [LLM、概率与推理基础，第 2 部分](docs/foundations/03-llm-part-2.zh-CN.md) | 缩放点积注意力、KV cache 与上下文窗口——它不是数据库。 |
| [LLM、概率与推理基础，第 3 部分](docs/foundations/03-llm-part-3.zh-CN.md) | Prompting 加上下文工程：每次只改一个变量，对照固定评估用例。 |
| [Embedding、检索与记忆基础，第 1 部分](docs/foundations/04-retrieval.zh-CN.md) | 先检索、再根据证据生成：RAG，记忆是时间维度上的检索。 |
| [Embedding、检索与记忆基础，第 2 部分](docs/foundations/04-retrieval-part-2.zh-CN.md) | 从摄取到有据回答：BM25、稠密、混合、RRF、重排与 ANN 取舍。 |
| [Embedding、检索与记忆基础，第 3 部分](docs/foundations/04-retrieval-part-3.zh-CN.md) | Recall/MRR/nDCG、groundedness、无证据可拒答、排序前执行检索 ACL。 |
| [生产系统、评估与可靠性，第 1 部分](docs/foundations/05-production.zh-CN.md) | “生产”意味着出问题时仍为真实用户持续运行——且你能证明。 |
| [生产系统、评估与可靠性，第 2 部分](docs/foundations/05-production-part-2.zh-CN.md) | SLI、SLO 与时延百分位：先建基线，合成演示证明不了可用性。 |

## 基础速览

为每篇长讲义所假设的前置知识准备的 plain-language 入口：一次一个概念，配一个小例子。如果某个概念已经很熟悉，直接跳过——长讲义才是课程真正开始的地方。

![一个程序的构成单元：变量、函数、列表与字典、JSON、错误与测试](docs/diagrams/mermaid/basics-python-basics-1.svg)

| 页面 | 内容要点 |
|---|---|
| [Python 基础](docs/basics/python-basics.zh-CN.md) | 通往 Python 长讲义的入口：一次一个概念，配可运行小例子。 |
| [HTTP 基础](docs/basics/http-basics.zh-CN.md) | 通往 HTTP 长讲义的入口：请求、响应与状态码。 |
| [LLM 基础：token、概率与采样](docs/basics/llm-basics.zh-CN.md) | token、概率分布与采样，零背景假设。 |
| [检索基础：向量、embedding 与相似度](docs/basics/retrieval-basics.zh-CN.md) | 向量、embedding 与相似度，零背景假设。 |
| [生产基础：时延、百分位、SLO 与评估](docs/basics/production-basics.zh-CN.md) | 时延、吞吐、百分位与 SLO，plain-language 讲解。 |

## 面试题库

60 道题，附答案提纲，另有模拟面试方案。先看[总览页](docs/INTERVIEW.zh-CN.md)。

![Coding 题库地图：正确性与失败（6 道）](docs/diagrams/mermaid/interview-coding-map-correctness.svg)

![Coding 题库地图：检索与排序（3 道）](docs/diagrams/mermaid/interview-coding-map-retrieval.svg)

![Coding 题库地图：Agent 运行时——循环与上下文（4 道）](docs/diagrams/mermaid/interview-coding-map-runtime-loop.svg)

![Coding 题库地图：Agent 运行时——工具与流式（3 道）](docs/diagrams/mermaid/interview-coding-map-runtime-tools.svg)

![Coding 题库地图：评测与可观测性（4 道）](docs/diagrams/mermaid/interview-coding-map-eval.svg)

| 部分 | 内容要点 |
|---|---|
| [面试与架构答辩——用法说明](docs/INTERVIEW.zh-CN.md) | 训练格式与 90 分钟模拟方案：coding、设计、故障排查与 FDE 讨论。 |
| [A. Coding——20 道题](docs/interview-coding.zh-CN.md) | Python、HTTP、检索、循环与工具的短题，每题附答案提纲。 |
| [B. System design——20 道题](docs/interview-system-design.zh-CN.md) | 设计客服 agent、研究 agent、平台、记忆系统与评估等。 |
| [C. Troubleshooting——10 道题](docs/interview-troubleshooting.zh-CN.md) | 诊断 p95 翻倍、agent 死循环、租户泄露、成本激增等生产症状。 |
| [D. FDE-style scenarios——10 道题](docs/interview-fde.zh-CN.md) | 界定试点范围、拒绝不可能的需求、处理客户事故。 |

## 毕业项目与学习辅助

![毕业项目：客服 Agent](docs/diagrams/mermaid/capstone.svg)

| 项目 | 内容 |
|---|---|
| [毕业项目：从客服 Agent 到生产架构](capstone/README.zh-CN.md) | 不用框架、从组件搭建本地客服 agent：确定性模拟器、合成订单库、显式租户授权。 |
| [24 周学习与能力验收](docs/STUDY_GUIDE.zh-CN.md) | 学习计划：每周 8–12 小时，约 192–288 小时，按课程顺序而非编号学习。 |
| [专家专题研究与架构设计](docs/EXPERT.zh-CN.md) | 研究与设计作业：RFC、实验与架构研究，不是生产系统。 |
| [精选学习资源](docs/RESOURCES.zh-CN.md) | 官方教材、论文与工程博客精选；API 与协议以当前官方版本为准。 |

## 项目与贡献

[面试题库](docs/INTERVIEW.zh-CN.md) · [贡献指南](CONTRIBUTING.md) · [安全政策](SECURITY.md)

所有数据均为合成数据。核心实验不需要 API key。可选的在线模型示例需要网络与 key，且未经在线测试。采用 [MIT License](LICENSE) 授权。
