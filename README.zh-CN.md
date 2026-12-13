# Agent Engineering from Scratch · 从零到 Agent 架构师

[English](README.md) · [简体中文](README.zh-CN.md)

**从第一性原理实现 Agent，而不只是导入框架。**

v0.9 · 100 门双语课程 · 50 篇论文 · 12 个离线项目 · 20 个 Notebook · Python 3.11+

面向零编程、零 Agent 经验读者，也为有经验的工程师提供深入数学与生产系统路线。专家阶段是能力训练，不保证职业级别。高级实验是教学组件而非生产系统。

## 如何读这门课

- **讲义页**——点下面目录里的课程名。它是简短着陆页：这课学什么、怎么跑实验、链接。教学内容不在这里。
- **完整教材**——点同一行里的 **[教材]**。那是完整的书式章节：引入、概念一步步搭建、实例、数学（每个字母都解释）、带完整解答的习题。英文：`TEXTBOOK.md`，中文：`TEXTBOOK.zh-CN.md`。
- 100 门课程均已提供完整双语教材。下方为全部章节入口：

- [1. Python 数据与消息协议](lessons/01-python-data/TEXTBOOK.zh-CN.md) · [English](lessons/01-python-data/TEXTBOOK.md)
- [2. HTTP、REST API 与游标分页](lessons/02-http-pagination/TEXTBOOK.zh-CN.md) · [English](lessons/02-http-pagination/TEXTBOOK.md)
- [3. 异步 I/O、超时与并发](lessons/03-async-resilience/TEXTBOOK.zh-CN.md) · [English](lessons/03-async-resilience/TEXTBOOK.md)
- [4. LLM 基础与结构化输出](lessons/04-llm-foundations/TEXTBOOK.zh-CN.md) · [English](lessons/04-llm-foundations/TEXTBOOK.md)
- [5. Tool Calling 与工具契约](lessons/05-tool-calling/TEXTBOOK.zh-CN.md) · [English](lessons/05-tool-calling/TEXTBOOK.md)
- [6. Agent Loop 与终止条件](lessons/06-agent-loop/TEXTBOOK.zh-CN.md) · [English](lessons/06-agent-loop/TEXTBOOK.md)
- [7. Workflow、规划与 DAG](lessons/07-workflows-planning/TEXTBOOK.zh-CN.md) · [English](lessons/07-workflows-planning/TEXTBOOK.md)
- [8. Context Engineering 与预算分配](lessons/08-context-engineering/TEXTBOOK.zh-CN.md) · [English](lessons/08-context-engineering/TEXTBOOK.md)
- [9. Embedding、向量检索与 RAG](lessons/09-rag-retrieval/TEXTBOOK.zh-CN.md) · [English](lessons/09-rag-retrieval/TEXTBOOK.md)
- [10. 短期、长期记忆与 SQLite](lessons/10-memory/TEXTBOOK.zh-CN.md) · [English](lessons/10-memory/TEXTBOOK.md)
- [11. MCP 与 JSON-RPC 基础](lessons/11-mcp/TEXTBOOK.zh-CN.md) · [English](lessons/11-mcp/TEXTBOOK.md)
- [12. Multi-Agent 路由与交接](lessons/12-multi-agent/TEXTBOOK.zh-CN.md) · [English](lessons/12-multi-agent/TEXTBOOK.md)
- [13. Harness、事务与幂等](lessons/13-harness/TEXTBOOK.zh-CN.md) · [English](lessons/13-harness/TEXTBOOK.md)
- [14. Evaluation 与回归测试](lessons/14-evaluation/TEXTBOOK.zh-CN.md) · [English](lessons/14-evaluation/TEXTBOOK.md)
- [15. Tracing、Metrics 与 Debugging](lessons/15-observability/TEXTBOOK.zh-CN.md) · [English](lessons/15-observability/TEXTBOOK.md)
- [16. 安全、权限与人工审批](lessons/16-security/TEXTBOOK.zh-CN.md) · [English](lessons/16-security/TEXTBOOK.md)
- [17. 生产可靠性与 Circuit Breaker](lessons/17-production/TEXTBOOK.zh-CN.md) · [English](lessons/17-production/TEXTBOOK.md)
- [18. 数值稳定性与采样](lessons/18-sampling/TEXTBOOK.zh-CN.md) · [English](lessons/18-sampling/TEXTBOOK.md)
- [19. 流式响应与事件组装](lessons/19-streaming/TEXTBOOK.zh-CN.md) · [English](lessons/19-streaming/TEXTBOOK.md)
- [20. Deadline、重试与抖动](lessons/20-retry/TEXTBOOK.zh-CN.md) · [English](lessons/20-retry/TEXTBOOK.md)
- [21. 文档切分、索引与溯源](lessons/21-chunking/TEXTBOOK.zh-CN.md) · [English](lessons/21-chunking/TEXTBOOK.md)
- [22. BM25 关键词检索](lessons/22-bm25/TEXTBOOK.zh-CN.md) · [English](lessons/22-bm25/TEXTBOOK.md)
- [23. 混合检索与 RRF](lessons/23-hybrid/TEXTBOOK.zh-CN.md) · [English](lessons/23-hybrid/TEXTBOOK.md)
- [24. 召回、MRR 与 nDCG](lessons/24-retrieval-metrics/TEXTBOOK.zh-CN.md) · [English](lessons/24-retrieval-metrics/TEXTBOOK.md)
- [25. 版本化记忆与冲突处理](lessons/25-memory-versioning/TEXTBOOK.zh-CN.md) · [English](lessons/25-memory-versioning/TEXTBOOK.md)
- [26. 上下文压缩与证据保留](lessons/26-compaction/TEXTBOOK.zh-CN.md) · [English](lessons/26-compaction/TEXTBOOK.md)
- [27. 持久化任务检查点](lessons/27-checkpoint/TEXTBOOK.zh-CN.md) · [English](lessons/27-checkpoint/TEXTBOOK.md)
- [28. 事务 Outbox 与去重](lessons/28-outbox/TEXTBOOK.zh-CN.md) · [English](lessons/28-outbox/TEXTBOOK.md)
- [29. 审批绑定与防重放](lessons/29-approval/TEXTBOOK.zh-CN.md) · [English](lessons/29-approval/TEXTBOOK.md)
- [30. 多租户隔离与检索 ACL](lessons/30-tenant-isolation/TEXTBOOK.zh-CN.md) · [English](lessons/30-tenant-isolation/TEXTBOOK.md)
- [31. Token Bucket 限流与准入](lessons/31-rate-limit/TEXTBOOK.zh-CN.md) · [English](lessons/31-rate-limit/TEXTBOOK.md)
- [32. 成本预算与预留](lessons/32-budget/TEXTBOOK.zh-CN.md) · [English](lessons/32-budget/TEXTBOOK.md)
- [33. 配对评估与 Bootstrap 置信区间](lessons/33-paired-evals/TEXTBOOK.zh-CN.md) · [English](lessons/33-paired-evals/TEXTBOOK.md)
- [34. 轨迹评估与状态验证](lessons/34-trace-evals/TEXTBOOK.zh-CN.md) · [English](lessons/34-trace-evals/TEXTBOOK.md)
- [35. 灰度发布与门槛](lessons/35-release-gates/TEXTBOOK.zh-CN.md) · [English](lessons/35-release-gates/TEXTBOOK.md)
- [36. 模型级联与质量成本前沿](lessons/36-model-routing/TEXTBOOK.zh-CN.md) · [English](lessons/36-model-routing/TEXTBOOK.md)
- [37. 证据溯源与引用验证](lessons/37-grounding/TEXTBOOK.zh-CN.md) · [English](lessons/37-grounding/TEXTBOOK.md)
- [38. 有界队列与背压](lessons/38-backpressure/TEXTBOOK.zh-CN.md) · [English](lessons/38-backpressure/TEXTBOOK.md)
- [39. SQL 事务与原子状态更新](lessons/39-sql-transactions/TEXTBOOK.zh-CN.md) · [English](lessons/39-sql-transactions/TEXTBOOK.md)
- [40. 确定性重放与事件溯源执行](lessons/40-deterministic-replay/TEXTBOOK.zh-CN.md) · [English](lessons/40-deterministic-replay/TEXTBOOK.md)
- [41. 分布式 Worker 租约与 Fencing Token](lessons/41-fencing-tokens/TEXTBOOK.zh-CN.md) · [English](lessons/41-fencing-tokens/TEXTBOOK.md)
- [42. Prompt Injection 与权限信任边界](lessons/42-authority-boundaries/TEXTBOOK.zh-CN.md) · [English](lessons/42-authority-boundaries/TEXTBOOK.md)
- [43. 记忆血缘、删除传播与派生产物](lessons/43-memory-lineage/TEXTBOOK.zh-CN.md) · [English](lessons/43-memory-lineage/TEXTBOOK.md)
- [44. Trace 采样与无偏指标估计](lessons/44-trace-sampling/TEXTBOOK.zh-CN.md) · [English](lessons/44-trace-sampling/TEXTBOOK.md)
- [45. 置信度校准与选择性预测](lessons/45-calibration-abstention/TEXTBOOK.zh-CN.md) · [English](lessons/45-calibration-abstention/TEXTBOOK.md)
- [46. 评估数据泄漏与分组留出](lessons/46-grouped-eval-splits/TEXTBOOK.zh-CN.md) · [English](lessons/46-grouped-eval-splits/TEXTBOOK.md)
- [47. 折扣回报与终止掩码](lessons/47-discounted-returns/TEXTBOOK.zh-CN.md) · [English](lessons/47-discounted-returns/TEXTBOOK.md)
- [48. 广义优势估计 GAE](lessons/48-gae/TEXTBOOK.zh-CN.md) · [English](lessons/48-gae/TEXTBOOK.md)
- [49. PPO 裁剪代理目标](lessons/49-ppo-objective/TEXTBOOK.zh-CN.md) · [English](lessons/49-ppo-objective/TEXTBOOK.md)
- [50. DPO 成对偏好损失](lessons/50-dpo-loss/TEXTBOOK.zh-CN.md) · [English](lessons/50-dpo-loss/TEXTBOOK.md)
- [51. GRPO 组相对优势](lessons/51-grpo-advantages/TEXTBOOK.zh-CN.md) · [English](lessons/51-grpo-advantages/TEXTBOOK.md)
- [52. 可验证 Bandit 上的 REINFORCE](lessons/52-reinforce-bandit/TEXTBOOK.zh-CN.md) · [English](lessons/52-reinforce-bandit/TEXTBOOK.md)
- [53. 有界 Beam Search 与规划](lessons/53-beam-search/TEXTBOOK.zh-CN.md) · [English](lessons/53-beam-search/TEXTBOOK.md)
- [54. 在线 Softmax 与分块 Attention](lessons/54-online-attention/TEXTBOOK.zh-CN.md) · [English](lessons/54-online-attention/TEXTBOOK.md)
- [55. KV Cache 显存与分页碎片](lessons/55-kv-memory/TEXTBOOK.zh-CN.md) · [English](lessons/55-kv-memory/TEXTBOOK.md)
- [56. 前缀复用与缓存隔离](lessons/56-prefix-cache/TEXTBOOK.zh-CN.md) · [English](lessons/56-prefix-cache/TEXTBOOK.md)
- [57. 推测采样的分布修正](lessons/57-speculative-sampling/TEXTBOOK.zh-CN.md) · [English](lessons/57-speculative-sampling/TEXTBOOK.md)
- [58. 连续批处理调度](lessons/58-continuous-batching/TEXTBOOK.zh-CN.md) · [English](lessons/58-continuous-batching/TEXTBOOK.md)
- [59. Python AST 与代码符号索引](lessons/59-ast-index/TEXTBOOK.zh-CN.md) · [English](lessons/59-ast-index/TEXTBOOK.md)
- [60. 有界代码文件窗口](lessons/60-file-windows/TEXTBOOK.zh-CN.md) · [English](lessons/60-file-windows/TEXTBOOK.md)
- [61. 受保护代码编辑与乐观并发](lessons/61-guarded-edits/TEXTBOOK.zh-CN.md) · [English](lessons/61-guarded-edits/TEXTBOOK.md)
- [62. 有限样本无偏 pass@k](lessons/62-pass-at-k/TEXTBOOK.zh-CN.md) · [English](lessons/62-pass-at-k/TEXTBOOK.md)
- [63. 后交互 Token 检索 MaxSim](lessons/63-maxsim/TEXTBOOK.zh-CN.md) · [English](lessons/63-maxsim/TEXTBOOK.md)
- [64. 有限语言约束解码](lessons/64-constrained-decoding/TEXTBOOK.zh-CN.md) · [English](lessons/64-constrained-decoding/TEXTBOOK.md)
- [65. BPE 分词：单步合并](lessons/65-bpe/TEXTBOOK.zh-CN.md) · [English](lessons/65-bpe/TEXTBOOK.md)
- [66. 带 Mask 的序列负对数似然](lessons/66-masked-nll/TEXTBOOK.zh-CN.md) · [English](lessons/66-masked-nll/TEXTBOOK.md)
- [67. 熵、交叉熵与 KL 散度](lessons/67-information-theory/TEXTBOOK.zh-CN.md) · [English](lessons/67-information-theory/TEXTBOOK.md)
- [68. 余弦几何与向量归一化](lessons/68-cosine-geometry/TEXTBOOK.zh-CN.md) · [English](lessons/68-cosine-geometry/TEXTBOOK.md)
- [69. 流式停止序列检测](lessons/69-stop-sequences/TEXTBOOK.zh-CN.md) · [English](lessons/69-stop-sequences/TEXTBOOK.md)
- [70. MDP 价值迭代与 Bellman 最优性](lessons/70-value-iteration/TEXTBOOK.zh-CN.md) · [English](lessons/70-value-iteration/TEXTBOOK.md)
- [71. 表格 Q-learning 更新](lessons/71-q-learning/TEXTBOOK.zh-CN.md) · [English](lessons/71-q-learning/TEXTBOOK.md)
- [72. 留一奖励基线 RLOO](lessons/72-rloo/TEXTBOOK.zh-CN.md) · [English](lessons/72-rloo/TEXTBOOK.md)
- [73. 奖励投机与代理指标审计](lessons/73-reward-audit/TEXTBOOK.zh-CN.md) · [English](lessons/73-reward-audit/TEXTBOOK.md)
- [74. UCB 上置信界探索](lessons/74-ucb/TEXTBOOK.zh-CN.md) · [English](lessons/74-ucb/TEXTBOOK.md)
- [75. Self-Consistency 与答案聚合](lessons/75-self-consistency/TEXTBOOK.zh-CN.md) · [English](lessons/75-self-consistency/TEXTBOOK.md)
- [76. 独立验证器驱动 Best-of-N](lessons/76-best-of-n/TEXTBOOK.zh-CN.md) · [English](lessons/76-best-of-n/TEXTBOOK.md)
- [77. A* 图搜索与可采纳启发式](lessons/77-a-star/TEXTBOOK.zh-CN.md) · [English](lessons/77-a-star/TEXTBOOK.md)
- [78. 蒙特卡洛树搜索 UCT](lessons/78-mcts/TEXTBOOK.zh-CN.md) · [English](lessons/78-mcts/TEXTBOOK.md)
- [79. 依赖任务的关键路径规划](lessons/79-critical-path/TEXTBOOK.zh-CN.md) · [English](lessons/79-critical-path/TEXTBOOK.md)
- [80. 字节预算 LRU Cache](lessons/80-weighted-lru/TEXTBOOK.zh-CN.md) · [English](lessons/80-weighted-lru/TEXTBOOK.md)
- [81. TTL 与时间感知记忆检索](lessons/81-memory-ttl/TEXTBOOK.zh-CN.md) · [English](lessons/81-memory-ttl/TEXTBOOK.md)
- [82. 新鲜度、相关性与重要性记忆排序](lessons/82-memory-ranking/TEXTBOOK.zh-CN.md) · [English](lessons/82-memory-ranking/TEXTBOOK.md)
- [83. MMR 最大边际相关性与上下文多样性](lessons/83-mmr/TEXTBOOK.zh-CN.md) · [English](lessons/83-mmr/TEXTBOOK.md)
- [84. 预算约束证据覆盖](lessons/84-evidence-cover/TEXTBOOK.zh-CN.md) · [English](lessons/84-evidence-cover/TEXTBOOK.md)
- [85. ECE 与可靠性分箱](lessons/85-ece/TEXTBOOK.zh-CN.md) · [English](lessons/85-ece/TEXTBOOK.md)
- [86. 配对二元检验：精确 McNemar](lessons/86-mcnemar/TEXTBOOK.zh-CN.md) · [English](lessons/86-mcnemar/TEXTBOOK.md)
- [87. SLO 错误预算与燃烧率](lessons/87-error-budget/TEXTBOOK.zh-CN.md) · [English](lessons/87-error-budget/TEXTBOOK.md)
- [88. 变成本工具的亏损轮询调度](lessons/88-fair-queue/TEXTBOOK.zh-CN.md) · [English](lessons/88-fair-queue/TEXTBOOK.md)
- [89. 静态 Import 依赖抽取](lessons/89-import-graph/TEXTBOOK.zh-CN.md) · [English](lessons/89-import-graph/TEXTBOOK.md)
- [90. 反向依赖变更影响分析](lessons/90-change-impact/TEXTBOOK.zh-CN.md) · [English](lessons/90-change-impact/TEXTBOOK.md)
- [91. 精确行 Hunk 补丁应用](lessons/91-line-hunks/TEXTBOOK.zh-CN.md) · [English](lessons/91-line-hunks/TEXTBOOK.md)
- [92. 仓库路径边界与符号链接](lessons/92-path-boundary/TEXTBOOK.zh-CN.md) · [English](lessons/92-path-boundary/TEXTBOOK.md)
- [93. 基于覆盖率的回归测试选择](lessons/93-test-selection/TEXTBOOK.zh-CN.md) · [English](lessons/93-test-selection/TEXTBOOK.md)
- [94. 依赖感知的上下文打包](lessons/94-context-dependencies/TEXTBOOK.zh-CN.md) · [English](lessons/94-context-dependencies/TEXTBOOK.md)
- [95. 工具网络出口白名单策略](lessons/95-egress-policy/TEXTBOOK.zh-CN.md) · [English](lessons/95-egress-policy/TEXTBOOK.md)
- [96. 部分工作流的 Saga 补偿](lessons/96-saga/TEXTBOOK.zh-CN.md) · [English](lessons/96-saga/TEXTBOOK.md)
- [97. 端到端 Deadline 传播](lessons/97-deadline-propagation/TEXTBOOK.zh-CN.md) · [English](lessons/97-deadline-propagation/TEXTBOOK.md)
- [98. TTFT、Token 间延迟与吞吐](lessons/98-stream-latency/TEXTBOOK.zh-CN.md) · [English](lessons/98-stream-latency/TEXTBOOK.md)
- [99. 多模态时间戳对齐](lessons/99-temporal-alignment/TEXTBOOK.zh-CN.md) · [English](lessons/99-temporal-alignment/TEXTBOOK.md)
- [100. 语音 Agent 轮次切分与滞回](lessons/100-vad-turns/TEXTBOOK.zh-CN.md) · [English](lessons/100-vad-turns/TEXTBOOK.md)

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

<a name="contents"></a>

## 总目录与学习路线

[编辑与验收说明](docs/EDITORIAL_STATUS.md)：100 门主讲义、100 门进阶研读及 50 篇论文的双语第一轮编辑已发布。长篇扩写、完整研究复现及逐图人工验收分别追踪。

[50 篇双语论文精读](docs/PAPER_LONGFORM_STATUS.md) · 全部论文已发布扩展精读、习题解析及复现方案；原论文完整复现另行追踪。

[长篇教程与排版规范](docs/TUTORIAL_STYLE.md) · 100 章长篇教材已经发布，分层导航、术语小节及习题展示统一优化。

[图表视觉规范](docs/VISUAL_STYLE.md) · 现有 12 章教材均已配编号双语图表（38 幅教学图、76 个本地化 SVG）；另有 30 幅高频旧图已完成中英文重绘（60 个 SVG）；剩余 231 幅旧图与全量长文质量验收仍需完成。

所有资料入口均在本页。点击课程名阅读主讲义，也能直接打开练习、答案、测试、进阶研读、教材及 Notebook。正文仍保留独立页面，方便阅读与维护，不需要在多个目录里寻找课程。

| 部分 | 主题 | 课程数量 / 用途 |
|---|---|---|
| [0](#part-0) | 零基础与前置知识 | 零基础入口 + 5 篇速览 + 14 篇长讲义 |
| [1](#part-1) | 编程与计算机系统基础 | 4 门 |
| [2](#part-2) | 大模型原理与应用工程 | 9 门 |
| [3](#part-3) | Agent 核心机制、工具与推理规划 | 12 门 |
| [4](#part-4) | 上下文工程、RAG 与记忆系统 | 19 门 |
| [5](#part-5) | Harness、分布式系统与生产安全 | 20 门 |
| [6](#part-6) | 评估科学、模型选择与发布 | 10 门 |
| [7](#part-7) | Agent 强化学习与后训练 | 10 门 |
| [8](#part-8) | 大模型推理与性能优化 | 6 门 |
| [9](#part-9) | Coding Agent 与代码仓库工程 | 8 门 |
| [10](#part-10) | 多模态与语音 Agent | 2 门 |
| [11](#part-11) | 端到端项目与毕业设计 | 12 个离线项目 |
| [12](#part-12) | 经典论文阅读与复现 | 50 篇 |
| [13](#part-13) | Benchmark 与研究实验 | 实际结果与复现 |
| [14](#part-14) | 面试与进一步学习 | 60 道题 + 精选资源 |

### 根据已有基础选择起点

| 已有基础 / 目标 | 建议学习路线 |
|---|---|
| 完全零基础 | 0 → 1 → 2 → 3 → 4 → 5 → 6，再选项目与 7–10；不必急着读高级专题。 |
| Python / 后端 / SRE | 通过 0–1 自测，从 2–3 开始；学习 4–6，特别是 Agent 特有安全和恢复。 |
| MLE / NLP / 推荐系统 | 通过熟悉的 0–2 及检索课验收，从 3 开始；重点 4–6，再选 7–8 深化模型能力。 |
| Agent Engineer / FDE | 优先 1–6、项目 11、面试 14；7–10 按方向选学。 |
| RL / 推理研究者 | 复习 2–3、6，再学 7–8，结合 12 论文、13 实验。 |
| Coding Agent / 语音方向 | 按需补 1–6 公共知识，再学 9 或 10 与相应项目。 |

跳过以实际能力而非职称为准：独立实现练习、解释反例并完成对应出口自测。不通过就只补缺失内容。课号是稳定 ID，不是学习顺序。第一遍读直觉与代码，第二遍读推导和研究。

### 快速开始

```bash
git clone https://github.com/chenhuiyu/agent-engineering-from-scratch.git
cd agent-engineering-from-scratch
python -m textbook.zero
python scripts/check.py
python scripts/check.py 02-http-pagination --exercise
python -m textbook.run_research
```

学生练习未实现时 --exercise 会故意失败。不熟悉终端或 Python 先读第 0 部分；核心实验无需 API Key 或 GPU。

<a name="part-0"></a>

## Part 0 · 零基础与前置知识

**学什么：** 安装 Python、写第一段程序、读失败测试，再按需学习数学与系统知识。

**前置知识：** 无。无需编程、微积分、ML 或 Agent 经验。

**什么情况下可以跳过：** 能运行 Python，熟悉函数、列表、字典、循环、异常处理及 HTTP 请求/响应即可跳过相应基础；不熟的概念按需补。

**学完应能做到：** 写函数统计消息角色并读懂失败断言。

**从这里开始：** [零基础入门](textbook/START.zh-CN.md) · [第一段 Python 代码](textbook/zero.py) · [单元测试](textbook/test_zero.py)

### 14 篇基础知识长讲义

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

### 5 篇基础速览

为每篇长讲义所假设的前置知识准备的 plain-language 入口：一次一个概念，配一个小例子。如果某个概念已经很熟悉，直接跳过——长讲义才是课程真正开始的地方。

![一个程序的构成单元：变量、函数、列表与字典、JSON、错误与测试](docs/diagrams/mermaid/basics-python-basics-1.svg)

| 页面 | 内容要点 |
|---|---|
| [Python 基础](docs/basics/python-basics.zh-CN.md) | 通往 Python 长讲义的入口：一次一个概念，配可运行小例子。 |
| [HTTP 基础](docs/basics/http-basics.zh-CN.md) | 通往 HTTP 长讲义的入口：请求、响应与状态码。 |
| [LLM 基础：token、概率与采样](docs/basics/llm-basics.zh-CN.md) | token、概率分布与采样，零背景假设。 |
| [检索基础：向量、embedding 与相似度](docs/basics/retrieval-basics.zh-CN.md) | 向量、embedding 与相似度，零背景假设。 |
| [生产基础：时延、百分位、SLO 与评估](docs/basics/production-basics.zh-CN.md) | 时延、吞吐、百分位与 SLO，plain-language 讲解。 |

[↑ 返回总目录](#contents)

<a name="part-1"></a>

## Part 1 · 编程与计算机系统基础

**学什么：** 写可靠的 Python API 客户端，理解 HTTP、异步并发与原子状态更新。

**前置知识：** 第 0 部分或等效基础。

**什么情况下可以跳过：** 能独立实现游标分页、有界异步 Worker、SQL 条件更新及失败测试即可跳过熟悉章节。

**学完应能做到：** 实现识别游标环、处理瞬态故障并有界终止的客户端。

![编程与计算机系统基础](docs/diagrams/localized/01-python-data.zh-CN.svg)

| 课程 | 内容要点 | 实践与进阶资料 |
|---|---|---|
| [01. Python 数据与消息协议](lessons/01-python-data/README.zh-CN.md) | 结构化消息、类型记录、JSON 与错误处理：Agent runtime 的 Python 基础。 | [练习](lessons/01-python-data/exercise.py) · [答案](lessons/01-python-data/solution.py) · [测试](lessons/01-python-data/test_lab.py) · [进阶](lessons/01-python-data/DEEP_DIVE.zh-CN.md) · [教材](lessons/01-python-data/TEXTBOOK.zh-CN.md) |
| [02. HTTP、REST API 与游标分页](lessons/02-http-pagination/README.zh-CN.md) | 方法、状态码与游标分页：可靠的 API 客户端。 | [练习](lessons/02-http-pagination/exercise.py) · [答案](lessons/02-http-pagination/solution.py) · [测试](lessons/02-http-pagination/test_lab.py) · [进阶](lessons/02-http-pagination/DEEP_DIVE.zh-CN.md) · [教材](lessons/02-http-pagination/TEXTBOOK.zh-CN.md) · [📓 基础 Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/02-http-pagination/notebook.ipynb) · [📓 研究 Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/02-http-pagination/research.ipynb) · [实验代码](lessons/02-http-pagination/research.py) |
| [03. 异步 I/O、超时与并发](lessons/03-async-resilience/README.zh-CN.md) | asyncio、信号量与超时：不阻塞事件循环的并发。 | [练习](lessons/03-async-resilience/exercise.py) · [答案](lessons/03-async-resilience/solution.py) · [测试](lessons/03-async-resilience/test_lab.py) · [进阶](lessons/03-async-resilience/DEEP_DIVE.zh-CN.md) · [教材](lessons/03-async-resilience/TEXTBOOK.zh-CN.md) · [📓 基础 Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/03-async-resilience/notebook.ipynb) |
| [39. SQL 事务与原子状态更新](lessons/39-sql-transactions/README.zh-CN.md) | 决策记录与预算扣减一次提交或回滚：条件 UPDATE 与操作 ID。 | [练习](lessons/39-sql-transactions/exercise.py) · [答案](lessons/39-sql-transactions/solution.py) · [测试](lessons/39-sql-transactions/test_lab.py) · [进阶](lessons/39-sql-transactions/DEEP_DIVE.zh-CN.md) · [教材](lessons/39-sql-transactions/TEXTBOOK.zh-CN.md) |

[↑ 返回总目录](#contents)

<a name="part-2"></a>

## Part 2 · 大模型原理与应用工程

**学什么：** 理解 Token、概率、自回归生成，实现稳定采样、结构化输出与流式处理。

**前置知识：** 第 1 部分；概率与对数按需引入。

**什么情况下可以跳过：** MLE/NLP 工程师通过 Tokenization、NLL、采样实验后可跳过熟悉课；流式、重试和校验不熟仍需补。

**学完应能做到：** 解释合法 JSON 不保证正确；安全组装分裂事件，不执行半截参数。

![大模型原理与应用工程](docs/diagrams/localized/04-llm-foundations.zh-CN.svg)

| 课程 | 内容要点 | 实践与进阶资料 |
|---|---|---|
| [04. LLM 基础与结构化输出](lessons/04-llm-foundations/README.zh-CN.md) | 自回归预测、token 化与 schema 约束输出。 | [练习](lessons/04-llm-foundations/exercise.py) · [答案](lessons/04-llm-foundations/solution.py) · [测试](lessons/04-llm-foundations/test_lab.py) · [进阶](lessons/04-llm-foundations/DEEP_DIVE.zh-CN.md) · [教材](lessons/04-llm-foundations/TEXTBOOK.zh-CN.md) · [📓 基础 Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/04-llm-foundations/notebook.ipynb) |
| [65. BPE 分词：单步合并](lessons/65-bpe/README.zh-CN.md) | L1  \|  ('a','b') 词频 3 与 ('a','c') 词频 1 时选 ('a','b')；从左到右非重叠合并。 | [练习](lessons/65-bpe/exercise.py) · [答案](lessons/65-bpe/solution.py) · [测试](lessons/65-bpe/test_lab.py) · [进阶](lessons/65-bpe/DEEP_DIVE.zh-CN.md) · [教材](lessons/65-bpe/TEXTBOOK.zh-CN.md) |
| [66. 带 Mask 的序列负对数似然](lessons/66-masked-nll/README.zh-CN.md) | L1  \|  [1000,1000] 对任一目标损失 log(2)，被 mask 位置不贡献损失。 | [练习](lessons/66-masked-nll/exercise.py) · [答案](lessons/66-masked-nll/solution.py) · [测试](lessons/66-masked-nll/test_lab.py) · [进阶](lessons/66-masked-nll/DEEP_DIVE.zh-CN.md) · [教材](lessons/66-masked-nll/TEXTBOOK.zh-CN.md) |
| [67. 熵、交叉熵与 KL 散度](lessons/67-information-theory/README.zh-CN.md) | L1  \|  p=[.5,.5] 时熵 log2；KL(p \|  \| p)=0；KL([1,0] \|  \| [0,1])=∞。 | [练习](lessons/67-information-theory/exercise.py) · [答案](lessons/67-information-theory/solution.py) · [测试](lessons/67-information-theory/test_lab.py) · [进阶](lessons/67-information-theory/DEEP_DIVE.zh-CN.md) · [教材](lessons/67-information-theory/TEXTBOOK.zh-CN.md) |
| [18. 数值稳定性与采样](lessons/18-sampling/README.zh-CN.md) | 数值稳定的 softmax、温度与 nucleus 采样。 | [练习](lessons/18-sampling/exercise.py) · [答案](lessons/18-sampling/solution.py) · [测试](lessons/18-sampling/test_lab.py) · [进阶](lessons/18-sampling/DEEP_DIVE.zh-CN.md) · [教材](lessons/18-sampling/TEXTBOOK.zh-CN.md) |
| [64. 有限语言约束解码](lessons/64-constrained-decoding/README.zh-CN.md) | L2  \|  合法序列 [1,2] 与 [1,3]；前缀 [1] 允许 {2,3}，完整 [1,2] 允许 EOS。 | [练习](lessons/64-constrained-decoding/exercise.py) · [答案](lessons/64-constrained-decoding/solution.py) · [测试](lessons/64-constrained-decoding/test_lab.py) · [进阶](lessons/64-constrained-decoding/DEEP_DIVE.zh-CN.md) · [教材](lessons/64-constrained-decoding/TEXTBOOK.zh-CN.md) |
| [19. 流式响应与事件组装](lessons/19-streaming/README.zh-CN.md) | 把分块缓存成完整事件：以显式结束信号为准。 | [练习](lessons/19-streaming/exercise.py) · [答案](lessons/19-streaming/solution.py) · [测试](lessons/19-streaming/test_lab.py) · [进阶](lessons/19-streaming/DEEP_DIVE.zh-CN.md) · [教材](lessons/19-streaming/TEXTBOOK.zh-CN.md) |
| [69. 流式停止序列检测](lessons/69-stop-sequences/README.zh-CN.md) | L1  \|  停止 [2,3]，chunk [1,2] 与 [3,4]，只输出 [1]。 | [练习](lessons/69-stop-sequences/exercise.py) · [答案](lessons/69-stop-sequences/solution.py) · [测试](lessons/69-stop-sequences/test_lab.py) · [进阶](lessons/69-stop-sequences/DEEP_DIVE.zh-CN.md) · [教材](lessons/69-stop-sequences/TEXTBOOK.zh-CN.md) |
| [20. Deadline、重试与抖动](lessons/20-retry/README.zh-CN.md) | 分类重试、带抖动的指数退避、单一单调 deadline。 | [练习](lessons/20-retry/exercise.py) · [答案](lessons/20-retry/solution.py) · [测试](lessons/20-retry/test_lab.py) · [进阶](lessons/20-retry/DEEP_DIVE.zh-CN.md) · [教材](lessons/20-retry/TEXTBOOK.zh-CN.md) |

[↑ 返回总目录](#contents)

<a name="part-3"></a>

## Part 3 · Agent 核心机制、工具与推理规划

**学什么：** 从零构建 Agent Loop、工具调用、工作流、路由及有界搜索。

**前置知识：** 第 1–2 部分。

**什么情况下可以跳过：** 已有 Agent 开发经验且能实现状态、权限、终止和交接不变量，可跳过熟悉课；确定性工作流可先不学高级搜索。

**学完应能做到：** 构建有界、类型化、只读 Agent，同任务比较规划或搜索策略。

![Agent 核心机制、工具与推理规划](docs/diagrams/agent-loop.svg)

| 课程 | 内容要点 | 实践与进阶资料 |
|---|---|---|
| [05. Tool Calling 与工具契约](lessons/05-tool-calling/README.zh-CN.md) | 命名、可校验的工具注册表：模型提议，代码决定。 | [练习](lessons/05-tool-calling/exercise.py) · [答案](lessons/05-tool-calling/solution.py) · [测试](lessons/05-tool-calling/test_lab.py) · [进阶](lessons/05-tool-calling/DEEP_DIVE.zh-CN.md) · [教材](lessons/05-tool-calling/TEXTBOOK.zh-CN.md) · [📓 研究 Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/05-tool-calling/research.ipynb) · [实验代码](lessons/05-tool-calling/research.py) |
| [06. Agent Loop 与终止条件](lessons/06-agent-loop/README.zh-CN.md) | 观察—行动循环：显式终止条件与步数预算。 | [练习](lessons/06-agent-loop/exercise.py) · [答案](lessons/06-agent-loop/solution.py) · [测试](lessons/06-agent-loop/test_lab.py) · [进阶](lessons/06-agent-loop/DEEP_DIVE.zh-CN.md) · [教材](lessons/06-agent-loop/TEXTBOOK.zh-CN.md) · [📓 基础 Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/06-agent-loop/notebook.ipynb) · [📓 研究 Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/06-agent-loop/research.ipynb) · [实验代码](lessons/06-agent-loop/research.py) |
| [07. Workflow、规划与 DAG](lessons/07-workflows-planning/README.zh-CN.md) | 顺序链、路由、fan-out 与 DAG 规划：依赖须校验。 | [练习](lessons/07-workflows-planning/exercise.py) · [答案](lessons/07-workflows-planning/solution.py) · [测试](lessons/07-workflows-planning/test_lab.py) · [进阶](lessons/07-workflows-planning/DEEP_DIVE.zh-CN.md) · [教材](lessons/07-workflows-planning/TEXTBOOK.zh-CN.md) |
| [11. MCP 与 JSON-RPC 基础](lessons/11-mcp/README.zh-CN.md) | MCP 背后的 JSON-RPC 信封、生命周期与能力协商。 | [练习](lessons/11-mcp/exercise.py) · [答案](lessons/11-mcp/solution.py) · [测试](lessons/11-mcp/test_lab.py) · [进阶](lessons/11-mcp/DEEP_DIVE.zh-CN.md) · [教材](lessons/11-mcp/TEXTBOOK.zh-CN.md) |
| [12. Multi-Agent 路由与交接](lessons/12-multi-agent/README.zh-CN.md) | 专业角色、路由与交接：副作用须有唯一负责人。 | [练习](lessons/12-multi-agent/exercise.py) · [答案](lessons/12-multi-agent/solution.py) · [测试](lessons/12-multi-agent/test_lab.py) · [进阶](lessons/12-multi-agent/DEEP_DIVE.zh-CN.md) · [教材](lessons/12-multi-agent/TEXTBOOK.zh-CN.md) |
| [53. 有界 Beam Search 与规划](lessons/53-beam-search/README.zh-CN.md) | L5  \|  贪心选 A(+4) 后续 0；宽度 2 保留 B(+3) 后续 +10，总分 13。 | [练习](lessons/53-beam-search/exercise.py) · [答案](lessons/53-beam-search/solution.py) · [测试](lessons/53-beam-search/test_lab.py) · [进阶](lessons/53-beam-search/DEEP_DIVE.zh-CN.md) · [教材](lessons/53-beam-search/TEXTBOOK.zh-CN.md) |
| [74. UCB 上置信界探索](lessons/74-ucb/README.zh-CN.md) | L5  \|  观察 [[1],[]] 时选动作 1；全部访问后比较均值加 bonus。 | [练习](lessons/74-ucb/exercise.py) · [答案](lessons/74-ucb/solution.py) · [测试](lessons/74-ucb/test_lab.py) · [进阶](lessons/74-ucb/DEEP_DIVE.zh-CN.md) · [教材](lessons/74-ucb/TEXTBOOK.zh-CN.md) |
| [75. Self-Consistency 与答案聚合](lessons/75-self-consistency/README.zh-CN.md) | L5  \|  ['2',' 2 ','3',None] 得胜者 '2'，支持 2/4，一次拒答。 | [练习](lessons/75-self-consistency/exercise.py) · [答案](lessons/75-self-consistency/solution.py) · [测试](lessons/75-self-consistency/test_lab.py) · [进阶](lessons/75-self-consistency/DEEP_DIVE.zh-CN.md) · [教材](lessons/75-self-consistency/TEXTBOOK.zh-CN.md) |
| [76. 独立验证器驱动 Best-of-N](lessons/76-best-of-n/README.zh-CN.md) | L5  \|  候选 [(A,.9),(B,.8)]、预算 1 选 A；平局取首个。 | [练习](lessons/76-best-of-n/exercise.py) · [答案](lessons/76-best-of-n/solution.py) · [测试](lessons/76-best-of-n/test_lab.py) · [进阶](lessons/76-best-of-n/DEEP_DIVE.zh-CN.md) · [教材](lessons/76-best-of-n/TEXTBOOK.zh-CN.md) |
| [77. A* 图搜索与可采纳启发式](lessons/77-a-star/README.zh-CN.md) | L5  \|  S→A 成本 4，S→B 为 1，B→A 为 1，A→G 为 1，最优 S,B,A,G 成本 3。 | [练习](lessons/77-a-star/exercise.py) · [答案](lessons/77-a-star/solution.py) · [测试](lessons/77-a-star/test_lab.py) · [进阶](lessons/77-a-star/DEEP_DIVE.zh-CN.md) · [教材](lessons/77-a-star/TEXTBOOK.zh-CN.md) |
| [78. 蒙特卡洛树搜索 UCT](lessons/78-mcts/README.zh-CN.md) | L5  \|  根节点有终止子节点 A=.2、B=.9，多次 UCT 后 B 应访问更多。 | [练习](lessons/78-mcts/exercise.py) · [答案](lessons/78-mcts/solution.py) · [测试](lessons/78-mcts/test_lab.py) · [进阶](lessons/78-mcts/DEEP_DIVE.zh-CN.md) · [教材](lessons/78-mcts/TEXTBOOK.zh-CN.md) |
| [79. 依赖任务的关键路径规划](lessons/79-critical-path/README.zh-CN.md) | L4  \|  A=2、B=4 无依赖，C=3 依赖 A、B，最早完成为 7。 | [练习](lessons/79-critical-path/exercise.py) · [答案](lessons/79-critical-path/solution.py) · [测试](lessons/79-critical-path/test_lab.py) · [进阶](lessons/79-critical-path/DEEP_DIVE.zh-CN.md) · [教材](lessons/79-critical-path/TEXTBOOK.zh-CN.md) |

[↑ 返回总目录](#contents)

<a name="part-4"></a>

## Part 4 · 上下文工程、RAG 与记忆系统

**学什么：** 在 Token 预算下选证据，构建检索与记忆，保留溯源并处理更正、删除和引用。

**前置知识：** 第 1–3 部分；第 68 课补向量几何。

**什么情况下可以跳过：** IR/RecSys 工程师通过熟悉检索课验收即可跳过；检索经验不等于掌握压缩、记忆作用域和删除。

**学完应能做到：** 构建基于证据的助手，独立评价检索和回答，演示记忆更正测试。

![上下文工程、RAG 与记忆系统](docs/diagrams/rag-pipeline.svg)

| 课程 | 内容要点 | 实践与进阶资料 |
|---|---|---|
| [08. Context Engineering 与预算分配](lessons/08-context-engineering/README.zh-CN.md) | 每次模型调用放什么内容，以及如何做预算。 | [练习](lessons/08-context-engineering/exercise.py) · [答案](lessons/08-context-engineering/solution.py) · [测试](lessons/08-context-engineering/test_lab.py) · [进阶](lessons/08-context-engineering/DEEP_DIVE.zh-CN.md) · [教材](lessons/08-context-engineering/TEXTBOOK.zh-CN.md) · [📓 研究 Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/08-context-engineering/research.ipynb) · [实验代码](lessons/08-context-engineering/research.py) |
| [68. 余弦几何与向量归一化](lessons/68-cosine-geometry/README.zh-CN.md) | L1  \|  [3,4] 与 [6,8] 余弦 1，[1,0] 与 [0,1] 为 0。 | [练习](lessons/68-cosine-geometry/exercise.py) · [答案](lessons/68-cosine-geometry/solution.py) · [测试](lessons/68-cosine-geometry/test_lab.py) · [进阶](lessons/68-cosine-geometry/DEEP_DIVE.zh-CN.md) · [教材](lessons/68-cosine-geometry/TEXTBOOK.zh-CN.md) |
| [09. Embedding、向量检索与 RAG](lessons/09-rag-retrieval/README.zh-CN.md) | 稀疏、稠密与混合检索，支撑有证据的生成。 | [练习](lessons/09-rag-retrieval/exercise.py) · [答案](lessons/09-rag-retrieval/solution.py) · [测试](lessons/09-rag-retrieval/test_lab.py) · [进阶](lessons/09-rag-retrieval/DEEP_DIVE.zh-CN.md) · [教材](lessons/09-rag-retrieval/TEXTBOOK.zh-CN.md) · [📓 基础 Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/09-rag-retrieval/notebook.ipynb) · [📓 研究 Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/09-rag-retrieval/research.ipynb) · [实验代码](lessons/09-rag-retrieval/research.py) |
| [21. 文档切分、索引与溯源](lessons/21-chunking/README.zh-CN.md) | 带来源、偏移与版本的重叠切片。 | [练习](lessons/21-chunking/exercise.py) · [答案](lessons/21-chunking/solution.py) · [测试](lessons/21-chunking/test_lab.py) · [进阶](lessons/21-chunking/DEEP_DIVE.zh-CN.md) · [教材](lessons/21-chunking/TEXTBOOK.zh-CN.md) |
| [22. BM25 关键词检索](lessons/22-bm25/README.zh-CN.md) | IDF、词频饱和与长度归一化：精确词项检索。 | [练习](lessons/22-bm25/exercise.py) · [答案](lessons/22-bm25/solution.py) · [测试](lessons/22-bm25/test_lab.py) · [进阶](lessons/22-bm25/DEEP_DIVE.zh-CN.md) · [教材](lessons/22-bm25/TEXTBOOK.zh-CN.md) |
| [23. 混合检索与 RRF](lessons/23-hybrid/README.zh-CN.md) | RRF 融合稀疏与稠密排序，无需比较原始分数。 | [练习](lessons/23-hybrid/exercise.py) · [答案](lessons/23-hybrid/solution.py) · [测试](lessons/23-hybrid/test_lab.py) · [进阶](lessons/23-hybrid/DEEP_DIVE.zh-CN.md) · [教材](lessons/23-hybrid/TEXTBOOK.zh-CN.md) |
| [24. 召回、MRR 与 nDCG](lessons/24-retrieval-metrics/README.zh-CN.md) | 检索指标：空标注需有明确策略。 | [练习](lessons/24-retrieval-metrics/exercise.py) · [答案](lessons/24-retrieval-metrics/solution.py) · [测试](lessons/24-retrieval-metrics/test_lab.py) · [进阶](lessons/24-retrieval-metrics/DEEP_DIVE.zh-CN.md) · [教材](lessons/24-retrieval-metrics/TEXTBOOK.zh-CN.md) |
| [63. 后交互 Token 检索 MaxSim](lessons/63-maxsim/README.zh-CN.md) | L3  \|  q=[[1,0],[0,1]], d=[[1,0],[0,1],[-1,0]] 得 MaxSim=2。 | [练习](lessons/63-maxsim/exercise.py) · [答案](lessons/63-maxsim/solution.py) · [测试](lessons/63-maxsim/test_lab.py) · [进阶](lessons/63-maxsim/DEEP_DIVE.zh-CN.md) · [教材](lessons/63-maxsim/TEXTBOOK.zh-CN.md) |
| [10. 短期、长期记忆与 SQLite](lessons/10-memory/README.zh-CN.md) | 工作记忆、情景、语义与程序记忆：带来源与删除机制。 | [练习](lessons/10-memory/exercise.py) · [答案](lessons/10-memory/solution.py) · [测试](lessons/10-memory/test_lab.py) · [进阶](lessons/10-memory/DEEP_DIVE.zh-CN.md) · [教材](lessons/10-memory/TEXTBOOK.zh-CN.md) · [📓 研究 Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/10-memory/research.ipynb) · [实验代码](lessons/10-memory/research.py) |
| [25. 版本化记忆与冲突处理](lessons/25-memory-versioning/README.zh-CN.md) | 乐观并发：版本化写入、显式冲突、合并或拒绝。 | [练习](lessons/25-memory-versioning/exercise.py) · [答案](lessons/25-memory-versioning/solution.py) · [测试](lessons/25-memory-versioning/test_lab.py) · [进阶](lessons/25-memory-versioning/DEEP_DIVE.zh-CN.md) · [教材](lessons/25-memory-versioning/TEXTBOOK.zh-CN.md) |
| [26. 上下文压缩与证据保留](lessons/26-compaction/README.zh-CN.md) | 压缩保留目标、决策与原始证据引用。 | [练习](lessons/26-compaction/exercise.py) · [答案](lessons/26-compaction/solution.py) · [测试](lessons/26-compaction/test_lab.py) · [进阶](lessons/26-compaction/DEEP_DIVE.zh-CN.md) · [教材](lessons/26-compaction/TEXTBOOK.zh-CN.md) |
| [37. 证据溯源与引用验证](lessons/37-grounding/README.zh-CN.md) | 引用须指向可访问来源并真正支持主张。 | [练习](lessons/37-grounding/exercise.py) · [答案](lessons/37-grounding/solution.py) · [测试](lessons/37-grounding/test_lab.py) · [进阶](lessons/37-grounding/DEEP_DIVE.zh-CN.md) · [教材](lessons/37-grounding/TEXTBOOK.zh-CN.md) |
| [43. 记忆血缘、删除传播与派生产物](lessons/43-memory-lineage/README.zh-CN.md) | 删除影响是派生图上的传递闭包。 | [练习](lessons/43-memory-lineage/exercise.py) · [答案](lessons/43-memory-lineage/solution.py) · [测试](lessons/43-memory-lineage/test_lab.py) · [进阶](lessons/43-memory-lineage/DEEP_DIVE.zh-CN.md) · [教材](lessons/43-memory-lineage/TEXTBOOK.zh-CN.md) |
| [80. 字节预算 LRU Cache](lessons/80-weighted-lru/README.zh-CN.md) | L4  \|  预算 5，a=2、b=3；访问 a，再插入 c=3，淘汰 b。 | [练习](lessons/80-weighted-lru/exercise.py) · [答案](lessons/80-weighted-lru/solution.py) · [测试](lessons/80-weighted-lru/test_lab.py) · [进阶](lessons/80-weighted-lru/DEEP_DIVE.zh-CN.md) · [教材](lessons/80-weighted-lru/TEXTBOOK.zh-CN.md) |
| [81. TTL 与时间感知记忆检索](lessons/81-memory-ttl/README.zh-CN.md) | L3  \|  t=10 写入 TTL=5 的事实，14.9 有效，15 无效。 | [练习](lessons/81-memory-ttl/exercise.py) · [答案](lessons/81-memory-ttl/solution.py) · [测试](lessons/81-memory-ttl/test_lab.py) · [进阶](lessons/81-memory-ttl/DEEP_DIVE.zh-CN.md) · [教材](lessons/81-memory-ttl/TEXTBOOK.zh-CN.md) |
| [82. 新鲜度、相关性与重要性记忆排序](lessons/82-memory-ranking/README.zh-CN.md) | L3  \|  相关性与重要性相同，年龄 0 在新鲜度权重大于零时胜过年龄等于半衰期的记忆。 | [练习](lessons/82-memory-ranking/exercise.py) · [答案](lessons/82-memory-ranking/solution.py) · [测试](lessons/82-memory-ranking/test_lab.py) · [进阶](lessons/82-memory-ranking/DEEP_DIVE.zh-CN.md) · [教材](lessons/82-memory-ranking/TEXTBOOK.zh-CN.md) |
| [83. MMR 最大边际相关性与上下文多样性](lessons/83-mmr/README.zh-CN.md) | L3  \|  A 相关性 1、B .9、C .7；sim(A,B)=1、sim(A,C)=0、λ=.5，A 后选 C。 | [练习](lessons/83-mmr/exercise.py) · [答案](lessons/83-mmr/solution.py) · [测试](lessons/83-mmr/test_lab.py) · [进阶](lessons/83-mmr/DEEP_DIVE.zh-CN.md) · [教材](lessons/83-mmr/TEXTBOOK.zh-CN.md) |
| [84. 预算约束证据覆盖](lessons/84-evidence-cover/README.zh-CN.md) | L3  \|  预算 3；A 覆盖 {x,y} 成本 2，B 覆盖 {z} 成本 1，C 覆盖 {x} 成本 2，A+B 全覆盖。 | [练习](lessons/84-evidence-cover/exercise.py) · [答案](lessons/84-evidence-cover/solution.py) · [测试](lessons/84-evidence-cover/test_lab.py) · [进阶](lessons/84-evidence-cover/DEEP_DIVE.zh-CN.md) · [教材](lessons/84-evidence-cover/TEXTBOOK.zh-CN.md) |
| [94. 依赖感知的上下文打包](lessons/94-context-dependencies/README.zh-CN.md) | L3  \|  A 成本 4 依赖 B 成本 3，预算 6 无法含 A；B 可独立放入。 | [练习](lessons/94-context-dependencies/exercise.py) · [答案](lessons/94-context-dependencies/solution.py) · [测试](lessons/94-context-dependencies/test_lab.py) · [进阶](lessons/94-context-dependencies/DEEP_DIVE.zh-CN.md) · [教材](lessons/94-context-dependencies/TEXTBOOK.zh-CN.md) |

[↑ 返回总目录](#contents)

<a name="part-5"></a>

## Part 5 · Harness、分布式系统与生产安全

**学什么：** 处理崩溃、权限、过载、成本、Deadline 和可观测性。

**前置知识：** 第 1、3 部分；SQL 事务先于 Outbox；检索 ACL 需第 4 部分。

**什么情况下可以跳过：** 后端/SRE 可通过熟悉队列、事务、SLO 验收跳过；Agent 特有审批、不可信内容、租户隔离及不确定副作用不熟仍需学。

**学完应能做到：** 演示无重复模拟副作用的恢复、租户隔离、有界过载和失败 Trace。

![Harness、分布式系统与生产安全](docs/diagrams/production-topology.svg)

| 课程 | 内容要点 | 实践与进阶资料 |
|---|---|---|
| [13. Harness、事务与幂等](lessons/13-harness/README.zh-CN.md) | 模型之外的 runtime：持久状态、幂等键与恢复。 | [练习](lessons/13-harness/exercise.py) · [答案](lessons/13-harness/solution.py) · [测试](lessons/13-harness/test_lab.py) · [进阶](lessons/13-harness/DEEP_DIVE.zh-CN.md) · [教材](lessons/13-harness/TEXTBOOK.zh-CN.md) · [📓 基础 Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/13-harness/notebook.ipynb) · [📓 研究 Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/13-harness/research.ipynb) · [实验代码](lessons/13-harness/research.py) |
| [27. 持久化任务检查点](lessons/27-checkpoint/README.zh-CN.md) | 成功后持久化：崩溃后从检查点恢复，而非重跑。 | [练习](lessons/27-checkpoint/exercise.py) · [答案](lessons/27-checkpoint/solution.py) · [测试](lessons/27-checkpoint/test_lab.py) · [进阶](lessons/27-checkpoint/DEEP_DIVE.zh-CN.md) · [教材](lessons/27-checkpoint/TEXTBOOK.zh-CN.md) |
| [28. 事务 Outbox 与去重](lessons/28-outbox/README.zh-CN.md) | 业务变更与 outbox 事件同一事务：至少一次投递。 | [练习](lessons/28-outbox/exercise.py) · [答案](lessons/28-outbox/solution.py) · [测试](lessons/28-outbox/test_lab.py) · [进阶](lessons/28-outbox/DEEP_DIVE.zh-CN.md) · [教材](lessons/28-outbox/TEXTBOOK.zh-CN.md) |
| [40. 确定性重放与事件溯源执行](lessons/40-deterministic-replay/README.zh-CN.md) | 按顺序折叠事件历史重建状态：记录非确定性输入，永不重执行。 | [练习](lessons/40-deterministic-replay/exercise.py) · [答案](lessons/40-deterministic-replay/solution.py) · [测试](lessons/40-deterministic-replay/test_lab.py) · [进阶](lessons/40-deterministic-replay/DEEP_DIVE.zh-CN.md) · [教材](lessons/40-deterministic-replay/TEXTBOOK.zh-CN.md) |
| [41. 分布式 Worker 租约与 Fencing Token](lessons/41-fencing-tokens/README.zh-CN.md) | 单调递增的 fencing token：拒绝过期 worker 的写入。 | [练习](lessons/41-fencing-tokens/exercise.py) · [答案](lessons/41-fencing-tokens/solution.py) · [测试](lessons/41-fencing-tokens/test_lab.py) · [进阶](lessons/41-fencing-tokens/DEEP_DIVE.zh-CN.md) · [教材](lessons/41-fencing-tokens/TEXTBOOK.zh-CN.md) |
| [96. 部分工作流的 Saga 补偿](lessons/96-saga/README.zh-CN.md) | L4  \|  预留库存、预留付款、配送失败：先补偿付款再补偿库存。 | [练习](lessons/96-saga/exercise.py) · [答案](lessons/96-saga/solution.py) · [测试](lessons/96-saga/test_lab.py) · [进阶](lessons/96-saga/DEEP_DIVE.zh-CN.md) · [教材](lessons/96-saga/TEXTBOOK.zh-CN.md) |
| [16. 安全、权限与人工审批](lessons/16-security/README.zh-CN.md) | Prompt 注入防御：权限在模型之外执行。 | [练习](lessons/16-security/exercise.py) · [答案](lessons/16-security/solution.py) · [测试](lessons/16-security/test_lab.py) · [进阶](lessons/16-security/DEEP_DIVE.zh-CN.md) · [教材](lessons/16-security/TEXTBOOK.zh-CN.md) |
| [29. 审批绑定与防重放](lessons/29-approval/README.zh-CN.md) | 审批绑定 actor、action、规范化参数、有效期与 nonce。 | [练习](lessons/29-approval/exercise.py) · [答案](lessons/29-approval/solution.py) · [测试](lessons/29-approval/test_lab.py) · [进阶](lessons/29-approval/DEEP_DIVE.zh-CN.md) · [教材](lessons/29-approval/TEXTBOOK.zh-CN.md) |
| [30. 多租户隔离与检索 ACL](lessons/30-tenant-isolation/README.zh-CN.md) | 排序前执行授权，而非生成后过滤。 | [练习](lessons/30-tenant-isolation/exercise.py) · [答案](lessons/30-tenant-isolation/solution.py) · [测试](lessons/30-tenant-isolation/test_lab.py) · [进阶](lessons/30-tenant-isolation/DEEP_DIVE.zh-CN.md) · [教材](lessons/30-tenant-isolation/TEXTBOOK.zh-CN.md) |
| [42. Prompt Injection 与权限信任边界](lessons/42-authority-boundaries/README.zh-CN.md) | 工具输出只是数据，不是授权：runtime 是引用监控器。 | [练习](lessons/42-authority-boundaries/exercise.py) · [答案](lessons/42-authority-boundaries/solution.py) · [测试](lessons/42-authority-boundaries/test_lab.py) · [进阶](lessons/42-authority-boundaries/DEEP_DIVE.zh-CN.md) · [教材](lessons/42-authority-boundaries/TEXTBOOK.zh-CN.md) |
| [95. 工具网络出口白名单策略](lessons/95-egress-policy/README.zh-CN.md) | L4  \|  https://api.example.com/v1 精确匹配通过，api.example.com.evil.test 与 user@host 拒绝。 | [练习](lessons/95-egress-policy/exercise.py) · [答案](lessons/95-egress-policy/solution.py) · [测试](lessons/95-egress-policy/test_lab.py) · [进阶](lessons/95-egress-policy/DEEP_DIVE.zh-CN.md) · [教材](lessons/95-egress-policy/TEXTBOOK.zh-CN.md) |
| [17. 生产可靠性与 Circuit Breaker](lessons/17-production/README.zh-CN.md) | Liveness 与 readiness、超时、熔断与限流。 | [练习](lessons/17-production/exercise.py) · [答案](lessons/17-production/solution.py) · [测试](lessons/17-production/test_lab.py) · [进阶](lessons/17-production/DEEP_DIVE.zh-CN.md) · [教材](lessons/17-production/TEXTBOOK.zh-CN.md) |
| [31. Token Bucket 限流与准入](lessons/31-rate-limit/README.zh-CN.md) | 按补充速率准入：允许突发，其余拒绝。 | [练习](lessons/31-rate-limit/exercise.py) · [答案](lessons/31-rate-limit/solution.py) · [测试](lessons/31-rate-limit/test_lab.py) · [进阶](lessons/31-rate-limit/DEEP_DIVE.zh-CN.md) · [教材](lessons/31-rate-limit/TEXTBOOK.zh-CN.md) |
| [32. 成本预算与预留](lessons/32-budget/README.zh-CN.md) | 调用前预留最坏成本，结束后按真实用量结算。 | [练习](lessons/32-budget/exercise.py) · [答案](lessons/32-budget/solution.py) · [测试](lessons/32-budget/test_lab.py) · [进阶](lessons/32-budget/DEEP_DIVE.zh-CN.md) · [教材](lessons/32-budget/TEXTBOOK.zh-CN.md) |
| [38. 有界队列与背压](lessons/38-backpressure/README.zh-CN.md) | Little 定律、有界准入与过载时显式拒绝。 | [练习](lessons/38-backpressure/exercise.py) · [答案](lessons/38-backpressure/solution.py) · [测试](lessons/38-backpressure/test_lab.py) · [进阶](lessons/38-backpressure/DEEP_DIVE.zh-CN.md) · [教材](lessons/38-backpressure/TEXTBOOK.zh-CN.md) |
| [88. 变成本工具的亏损轮询调度](lessons/88-fair-queue/README.zh-CN.md) | L4  \|  A 任务成本 3、B 三个成本 1 的任务，quantum=1：A 累积信用期间 B 执行小任务。 | [练习](lessons/88-fair-queue/exercise.py) · [答案](lessons/88-fair-queue/solution.py) · [测试](lessons/88-fair-queue/test_lab.py) · [进阶](lessons/88-fair-queue/DEEP_DIVE.zh-CN.md) · [教材](lessons/88-fair-queue/TEXTBOOK.zh-CN.md) |
| [97. 端到端 Deadline 传播](lessons/97-deadline-propagation/README.zh-CN.md) | L4  \|  deadline=10、now=8、本地上限 5，得 2 秒；now=10 得 0。 | [练习](lessons/97-deadline-propagation/exercise.py) · [答案](lessons/97-deadline-propagation/solution.py) · [测试](lessons/97-deadline-propagation/test_lab.py) · [进阶](lessons/97-deadline-propagation/DEEP_DIVE.zh-CN.md) · [教材](lessons/97-deadline-propagation/TEXTBOOK.zh-CN.md) |
| [15. Tracing、Metrics 与 Debugging](lessons/15-observability/README.zh-CN.md) | 日志、指标与 trace：把一次请求内的 span 串起来。 | [练习](lessons/15-observability/exercise.py) · [答案](lessons/15-observability/solution.py) · [测试](lessons/15-observability/test_lab.py) · [进阶](lessons/15-observability/DEEP_DIVE.zh-CN.md) · [📓 基础 Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/15-observability/notebook.ipynb) · [教材](lessons/15-observability/TEXTBOOK.zh-CN.md) |
| [44. Trace 采样与无偏指标估计](lessons/44-trace-sampling/README.zh-CN.md) | Head 与 tail 采样；Horvitz–Thompson 加权恢复无偏估计。 | [练习](lessons/44-trace-sampling/exercise.py) · [答案](lessons/44-trace-sampling/solution.py) · [测试](lessons/44-trace-sampling/test_lab.py) · [进阶](lessons/44-trace-sampling/DEEP_DIVE.zh-CN.md) · [教材](lessons/44-trace-sampling/TEXTBOOK.zh-CN.md) |
| [87. SLO 错误预算与燃烧率](lessons/87-error-budget/README.zh-CN.md) | L4  \|  SLO .99、1000 请求、20 失败，预算 10、剩余 -10、燃烧率 2。 | [练习](lessons/87-error-budget/exercise.py) · [答案](lessons/87-error-budget/solution.py) · [测试](lessons/87-error-budget/test_lab.py) · [进阶](lessons/87-error-budget/DEEP_DIVE.zh-CN.md) · [教材](lessons/87-error-budget/TEXTBOOK.zh-CN.md) |

[↑ 返回总目录](#contents)

<a name="part-6"></a>

## Part 6 · 评估科学、模型选择与发布

**学什么：** 评价结果、轨迹及统计不确定性，分析质量成本取舍和发布门槛。

**前置知识：** 至少一个可运行 Agent；第 2 部分概率基础。

**什么情况下可以跳过：** 有实验统计经验者通过配对/分组评估验收后可跳过熟悉统计；终态评估、Agent 发布护栏不熟仍需学。

**学完应能做到：** 冻结留出集，配对比较两策略效果与成本，定义回滚准则。

![评估科学、模型选择与发布](docs/diagrams/mermaid/14-evaluation.svg)

| 课程 | 内容要点 | 实践与进阶资料 |
|---|---|---|
| [14. Evaluation 与回归测试](lessons/14-evaluation/README.zh-CN.md) | 黄金数据集与留出用例：任务成功与表达流畅分开度量。 | [练习](lessons/14-evaluation/exercise.py) · [答案](lessons/14-evaluation/solution.py) · [测试](lessons/14-evaluation/test_lab.py) · [进阶](lessons/14-evaluation/DEEP_DIVE.zh-CN.md) · [📓 基础 Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/14-evaluation/notebook.ipynb) · [教材](lessons/14-evaluation/TEXTBOOK.zh-CN.md) |
| [34. 轨迹评估与状态验证](lessons/34-trace-evals/README.zh-CN.md) | 评估 trace 与最终状态，而非流畅的最终答案。 | [练习](lessons/34-trace-evals/exercise.py) · [答案](lessons/34-trace-evals/solution.py) · [测试](lessons/34-trace-evals/test_lab.py) · [进阶](lessons/34-trace-evals/DEEP_DIVE.zh-CN.md) · [教材](lessons/34-trace-evals/TEXTBOOK.zh-CN.md) |
| [33. 配对评估与 Bootstrap 置信区间](lessons/33-paired-evals/README.zh-CN.md) | 相同任务上的配对比较与 bootstrap 区间。 | [练习](lessons/33-paired-evals/exercise.py) · [答案](lessons/33-paired-evals/solution.py) · [测试](lessons/33-paired-evals/test_lab.py) · [进阶](lessons/33-paired-evals/DEEP_DIVE.zh-CN.md) · [教材](lessons/33-paired-evals/TEXTBOOK.zh-CN.md) · [📓 研究 Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/33-paired-evals/research.ipynb) · [实验代码](lessons/33-paired-evals/research.py) |
| [46. 评估数据泄漏与分组留出](lessons/46-grouped-eval-splits/README.zh-CN.md) | 按 group ID 划分，而非按行：近重复样本不跨越训练/测试边界。 | [练习](lessons/46-grouped-eval-splits/exercise.py) · [答案](lessons/46-grouped-eval-splits/solution.py) · [测试](lessons/46-grouped-eval-splits/test_lab.py) · [进阶](lessons/46-grouped-eval-splits/DEEP_DIVE.zh-CN.md) · [教材](lessons/46-grouped-eval-splits/TEXTBOOK.zh-CN.md) |
| [45. 置信度校准与选择性预测](lessons/45-calibration-abstention/README.zh-CN.md) | Brier 分数、覆盖率与选择性风险；阈值只在验证集上拟合。 | [练习](lessons/45-calibration-abstention/exercise.py) · [答案](lessons/45-calibration-abstention/solution.py) · [测试](lessons/45-calibration-abstention/test_lab.py) · [进阶](lessons/45-calibration-abstention/DEEP_DIVE.zh-CN.md) · [教材](lessons/45-calibration-abstention/TEXTBOOK.zh-CN.md) |
| [85. ECE 与可靠性分箱](lessons/85-ece/README.zh-CN.md) | L5  \|  (.9,true)、(.1,false)，2 箱：绝对差均 .1，ECE .1。 | [练习](lessons/85-ece/exercise.py) · [答案](lessons/85-ece/solution.py) · [测试](lessons/85-ece/test_lab.py) · [进阶](lessons/85-ece/DEEP_DIVE.zh-CN.md) · [教材](lessons/85-ece/TEXTBOOK.zh-CN.md) |
| [86. 配对二元检验：精确 McNemar](lessons/86-mcnemar/README.zh-CN.md) | L5  \|  b=0、c=4 时双侧 p=.125；无不一致时 p=1。 | [练习](lessons/86-mcnemar/exercise.py) · [答案](lessons/86-mcnemar/solution.py) · [测试](lessons/86-mcnemar/test_lab.py) · [进阶](lessons/86-mcnemar/DEEP_DIVE.zh-CN.md) · [教材](lessons/86-mcnemar/TEXTBOOK.zh-CN.md) |
| [36. 模型级联与质量成本前沿](lessons/36-model-routing/README.zh-CN.md) | 简单任务走低成本模型，不确定时升级；质量—时延—成本 Pareto 前沿。 | [练习](lessons/36-model-routing/exercise.py) · [答案](lessons/36-model-routing/solution.py) · [测试](lessons/36-model-routing/test_lab.py) · [进阶](lessons/36-model-routing/DEEP_DIVE.zh-CN.md) · [教材](lessons/36-model-routing/TEXTBOOK.zh-CN.md) |
| [35. 灰度发布与门槛](lessons/35-release-gates/README.zh-CN.md) | 小流量 canary：监控、回滚与预定义门槛。 | [练习](lessons/35-release-gates/exercise.py) · [答案](lessons/35-release-gates/solution.py) · [测试](lessons/35-release-gates/test_lab.py) · [进阶](lessons/35-release-gates/DEEP_DIVE.zh-CN.md) · [教材](lessons/35-release-gates/TEXTBOOK.zh-CN.md) |
| [62. 有限样本无偏 pass@k](lessons/62-pass-at-k/README.zh-CN.md) | L5  \|  n=5,c=2,k=2 时结果 1−3/5×2/4=.7。 | [练习](lessons/62-pass-at-k/exercise.py) · [答案](lessons/62-pass-at-k/solution.py) · [测试](lessons/62-pass-at-k/test_lab.py) · [进阶](lessons/62-pass-at-k/DEEP_DIVE.zh-CN.md) · [教材](lessons/62-pass-at-k/TEXTBOOK.zh-CN.md) |

[↑ 返回总目录](#contents)

<a name="part-7"></a>

## Part 7 · Agent 强化学习与后训练

**学什么：** 推导价值更新、策略梯度、GAE、PPO、DPO、GRPO、RLOO 及奖励审计。

**前置知识：** 第 2、6 部分及基础导数。

**什么情况下可以跳过：** 仅做应用/FDE 且不训练策略可选学；RL 研究者可通过推导和实验跳过熟悉目标函数。

**学完应能做到：** 复现小型策略梯度实验，区分教学组件与完整 LLM 训练。

| 课程 | 内容要点 | 实践与进阶资料 |
|---|---|---|
| [70. MDP 价值迭代与 Bellman 最优性](lessons/70-value-iteration/README.zh-CN.md) | L5  \|  自环奖励 1、γ=.5 的状态价值为 2；无动作终止状态为 0。 | [练习](lessons/70-value-iteration/exercise.py) · [答案](lessons/70-value-iteration/solution.py) · [测试](lessons/70-value-iteration/test_lab.py) · [进阶](lessons/70-value-iteration/DEEP_DIVE.zh-CN.md) · [教材](lessons/70-value-iteration/TEXTBOOK.zh-CN.md) |
| [47. 折扣回报与终止掩码](lessons/47-discounted-returns/README.zh-CN.md) | L5  \|  奖励 [1,2,3]、终止标记 [False,True,False]、γ=.5、bootstrap=4，回报 [2,2,5]。 | [练习](lessons/47-discounted-returns/exercise.py) · [答案](lessons/47-discounted-returns/solution.py) · [测试](lessons/47-discounted-returns/test_lab.py) · [进阶](lessons/47-discounted-returns/DEEP_DIVE.zh-CN.md) · [教材](lessons/47-discounted-returns/TEXTBOOK.zh-CN.md) |
| [71. 表格 Q-learning 更新](lessons/71-q-learning/README.zh-CN.md) | L5  \|  旧值 2、奖励 1、下一最大 4、γ=.5、α=.1 得 2.1；终止得 1.9。 | [练习](lessons/71-q-learning/exercise.py) · [答案](lessons/71-q-learning/solution.py) · [测试](lessons/71-q-learning/test_lab.py) · [进阶](lessons/71-q-learning/DEEP_DIVE.zh-CN.md) · [教材](lessons/71-q-learning/TEXTBOOK.zh-CN.md) |
| [52. 可验证 Bandit 上的 REINFORCE](lessons/52-reinforce-bandit/README.zh-CN.md) | L5  \|  动作 1 奖励 1，否则 0。精确梯度 p(1−p)，多次更新应增大 p。 | [练习](lessons/52-reinforce-bandit/exercise.py) · [答案](lessons/52-reinforce-bandit/solution.py) · [测试](lessons/52-reinforce-bandit/test_lab.py) · [进阶](lessons/52-reinforce-bandit/DEEP_DIVE.zh-CN.md) · [教材](lessons/52-reinforce-bandit/TEXTBOOK.zh-CN.md) |
| [48. 广义优势估计 GAE](lessons/48-gae/README.zh-CN.md) | L5  \|  奖励 [1,2]、价值 [.5,1,9]、终止 [False,True]、γ=.9 时残差 [1.4,1]，λ=.5 时优势 [1.85,1]。 | [练习](lessons/48-gae/exercise.py) · [答案](lessons/48-gae/solution.py) · [测试](lessons/48-gae/test_lab.py) · [进阶](lessons/48-gae/DEEP_DIVE.zh-CN.md) · [教材](lessons/48-gae/TEXTBOOK.zh-CN.md) |
| [49. PPO 裁剪代理目标](lessons/49-ppo-objective/README.zh-CN.md) | L5  \|  比率 1.5、优势 2、ε=.2 时目标 2.4；比率 .5、优势 -2 时目标 -1.6。 | [练习](lessons/49-ppo-objective/exercise.py) · [答案](lessons/49-ppo-objective/solution.py) · [测试](lessons/49-ppo-objective/test_lab.py) · [进阶](lessons/49-ppo-objective/DEEP_DIVE.zh-CN.md) · [教材](lessons/49-ppo-objective/TEXTBOOK.zh-CN.md) · [📓 研究 Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/49-ppo-objective/research.ipynb) · [实验代码](lessons/49-ppo-objective/research.py) |
| [50. DPO 成对偏好损失](lessons/50-dpo-loss/README.zh-CN.md) | L5  \|  策略和参考 margin 相同时损失 log(2)，大正 margin 的损失趋近零。 | [练习](lessons/50-dpo-loss/exercise.py) · [答案](lessons/50-dpo-loss/solution.py) · [测试](lessons/50-dpo-loss/test_lab.py) · [进阶](lessons/50-dpo-loss/DEEP_DIVE.zh-CN.md) · [教材](lessons/50-dpo-loss/TEXTBOOK.zh-CN.md) |
| [51. GRPO 组相对优势](lessons/51-grpo-advantages/README.zh-CN.md) | L5  \|  [0,2] 的归一化结果趋近 [-1,1]；[3,3] 两项均为零。 | [练习](lessons/51-grpo-advantages/exercise.py) · [答案](lessons/51-grpo-advantages/solution.py) · [测试](lessons/51-grpo-advantages/test_lab.py) · [进阶](lessons/51-grpo-advantages/DEEP_DIVE.zh-CN.md) · [教材](lessons/51-grpo-advantages/TEXTBOOK.zh-CN.md) · [📓 研究 Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/51-grpo-advantages/research.ipynb) · [实验代码](lessons/51-grpo-advantages/research.py) |
| [72. 留一奖励基线 RLOO](lessons/72-rloo/README.zh-CN.md) | L5  \|  奖励 [0,1,2] 得 [-1.5,0,1.5]；K=1 未定义。 | [练习](lessons/72-rloo/exercise.py) · [答案](lessons/72-rloo/solution.py) · [测试](lessons/72-rloo/test_lab.py) · [进阶](lessons/72-rloo/DEEP_DIVE.zh-CN.md) · [教材](lessons/72-rloo/TEXTBOOK.zh-CN.md) |
| [73. 奖励投机与代理指标审计](lessons/73-reward-audit/README.zh-CN.md) | L5  \|  两个格式满分答案中一个错误，平均奖励 1、正确率 .5、高奖励失败比例 .5。 | [练习](lessons/73-reward-audit/exercise.py) · [答案](lessons/73-reward-audit/solution.py) · [测试](lessons/73-reward-audit/test_lab.py) · [进阶](lessons/73-reward-audit/DEEP_DIVE.zh-CN.md) · [教材](lessons/73-reward-audit/TEXTBOOK.zh-CN.md) |

[↑ 返回总目录](#contents)

<a name="part-8"></a>

## Part 8 · 大模型推理与性能优化

**学什么：** 推导在线 Attention、计算 KV 显存，理解前缀复用、推测采样、批调度与延迟指标。

**前置知识：** 第 2、5 部分。

**什么情况下可以跳过：** 仅调用模型 API 可选学；Infra 工程师可通过推导和实测/模拟辨析跳过熟悉机制。

**学完应能做到：** 验证保分布采样与 KV 估算，解释吞吐和延迟权衡。

| 课程 | 内容要点 | 实践与进阶资料 |
|---|---|---|
| [54. 在线 Softmax 与分块 Attention](lessons/54-online-attention/README.zh-CN.md) | L5  \|  分数 [1000,1000] 对应值 [2,4] 得 3 且不溢出；新增 1001 必须重缩放历史项。 | [练习](lessons/54-online-attention/exercise.py) · [答案](lessons/54-online-attention/solution.py) · [测试](lessons/54-online-attention/test_lab.py) · [进阶](lessons/54-online-attention/DEEP_DIVE.zh-CN.md) · [教材](lessons/54-online-attention/TEXTBOOK.zh-CN.md) · [📓 研究 Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/54-online-attention/research.ipynb) · [实验代码](lessons/54-online-attention/research.py) |
| [55. KV Cache 显存与分页碎片](lessons/55-kv-memory/README.zh-CN.md) | L5  \|  32 层、8 KV 头、头维度 128、bf16：131072 字节/token。长度 [17,32]、页 16，分配 64 槽，浪费 15。 | [练习](lessons/55-kv-memory/exercise.py) · [答案](lessons/55-kv-memory/solution.py) · [测试](lessons/55-kv-memory/test_lab.py) · [进阶](lessons/55-kv-memory/DEEP_DIVE.zh-CN.md) · [教材](lessons/55-kv-memory/TEXTBOOK.zh-CN.md) |
| [56. 前缀复用与缓存隔离](lessons/56-prefix-cache/README.zh-CN.md) | L5  \|  缓存 (tenant-A, model-v1, [1,2,3])；[1,2,4] 仅在含该前缀、相同租户和模型时复用两 token。 | [练习](lessons/56-prefix-cache/exercise.py) · [答案](lessons/56-prefix-cache/solution.py) · [测试](lessons/56-prefix-cache/test_lab.py) · [进阶](lessons/56-prefix-cache/DEEP_DIVE.zh-CN.md) · [教材](lessons/56-prefix-cache/TEXTBOOK.zh-CN.md) |
| [57. 推测采样的分布修正](lessons/57-speculative-sampling/README.zh-CN.md) | L5  \|  p=[.8,.2],q=[.5,.5]：接受质量 [.5,.2]、拒绝 .3、残差 [.3,0]。 | [练习](lessons/57-speculative-sampling/exercise.py) · [答案](lessons/57-speculative-sampling/solution.py) · [测试](lessons/57-speculative-sampling/test_lab.py) · [进阶](lessons/57-speculative-sampling/DEEP_DIVE.zh-CN.md) · [教材](lessons/57-speculative-sampling/TEXTBOOK.zh-CN.md) · [📓 研究 Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/57-speculative-sampling/research.ipynb) · [实验代码](lessons/57-speculative-sampling/research.py) |
| [58. 连续批处理调度](lessons/58-continuous-batching/README.zh-CN.md) | L5  \|  长度 [1,5,1,1]、容量 2 时静态完成 [1,5,6,6]，连续完成 [1,5,2,3]。 | [练习](lessons/58-continuous-batching/exercise.py) · [答案](lessons/58-continuous-batching/solution.py) · [测试](lessons/58-continuous-batching/test_lab.py) · [进阶](lessons/58-continuous-batching/DEEP_DIVE.zh-CN.md) · [教材](lessons/58-continuous-batching/TEXTBOOK.zh-CN.md) |
| [98. TTFT、Token 间延迟与吞吐](lessons/98-stream-latency/README.zh-CN.md) | L5  \|  start=0，token 时刻 [.5,.7,1.]，TTFT .5，间隔 [.2,.3]，均值 .25，吞吐 3/s。 | [练习](lessons/98-stream-latency/exercise.py) · [答案](lessons/98-stream-latency/solution.py) · [测试](lessons/98-stream-latency/test_lab.py) · [进阶](lessons/98-stream-latency/DEEP_DIVE.zh-CN.md) · [教材](lessons/98-stream-latency/TEXTBOOK.zh-CN.md) |

[↑ 返回总目录](#contents)

<a name="part-9"></a>

## Part 9 · Coding Agent 与代码仓库工程

**学什么：** 索引符号与依赖、选代码上下文、保护补丁及选择回归测试。

**前置知识：** 第 1、3、5 部分及第 4 部分上下文预算。

**什么情况下可以跳过：** 非 Coding Agent 方向可选学；熟悉工具链可跳过 AST/图基础，但仍需验证陈旧编辑和沙箱边界。

**学完应能做到：** 构建拒绝陈旧补丁和越界路径、发布前测试的仓库 Agent。

| 课程 | 内容要点 | 实践与进阶资料 |
|---|---|---|
| [59. Python AST 与代码符号索引](lessons/59-ast-index/README.zh-CN.md) | L3  \|  类 A 及方法 run 产生 A 和 A.run；run 内 helper 为 A.run.helper。 | [练习](lessons/59-ast-index/exercise.py) · [答案](lessons/59-ast-index/solution.py) · [测试](lessons/59-ast-index/test_lab.py) · [进阶](lessons/59-ast-index/DEEP_DIVE.zh-CN.md) · [教材](lessons/59-ast-index/TEXTBOOK.zh-CN.md) |
| [60. 有界代码文件窗口](lessons/60-file-windows/README.zh-CN.md) | L3  \|  请求第 4–10 行且 max_lines=3 时返回 4–6 行并标记截断。 | [练习](lessons/60-file-windows/exercise.py) · [答案](lessons/60-file-windows/solution.py) · [测试](lessons/60-file-windows/test_lab.py) · [进阶](lessons/60-file-windows/DEEP_DIVE.zh-CN.md) · [教材](lessons/60-file-windows/TEXTBOOK.zh-CN.md) |
| [61. 受保护代码编辑与乐观并发](lessons/61-guarded-edits/README.zh-CN.md) | L4  \|  若哈希来自 x=1，但当前内容变成 x=2，即使另有匹配片段也必须失败。 | [练习](lessons/61-guarded-edits/exercise.py) · [答案](lessons/61-guarded-edits/solution.py) · [测试](lessons/61-guarded-edits/test_lab.py) · [进阶](lessons/61-guarded-edits/DEEP_DIVE.zh-CN.md) · [教材](lessons/61-guarded-edits/TEXTBOOK.zh-CN.md) |
| [89. 静态 Import 依赖抽取](lessons/89-import-graph/README.zh-CN.md) | L3  \|  import a.b, c；from .utils import f；from .. import x 得 {'a.b','c','.utils','..'}。 | [练习](lessons/89-import-graph/exercise.py) · [答案](lessons/89-import-graph/solution.py) · [测试](lessons/89-import-graph/test_lab.py) · [进阶](lessons/89-import-graph/DEEP_DIVE.zh-CN.md) · [教材](lessons/89-import-graph/TEXTBOOK.zh-CN.md) |
| [90. 反向依赖变更影响分析](lessons/90-change-impact/README.zh-CN.md) | L3  \|  A→B、B→C、D 独立；C 变更影响 {A,B,C}。 | [练习](lessons/90-change-impact/exercise.py) · [答案](lessons/90-change-impact/solution.py) · [测试](lessons/90-change-impact/test_lab.py) · [进阶](lessons/90-change-impact/DEEP_DIVE.zh-CN.md) · [教材](lessons/90-change-impact/TEXTBOOK.zh-CN.md) |
| [91. 精确行 Hunk 补丁应用](lessons/91-line-hunks/README.zh-CN.md) | L4  \|  ['a','b','c'] 中第 2 行 ['b']→['B','B2']、第 3 行 ['c']→[]，得 ['a','B','B2']。 | [练习](lessons/91-line-hunks/exercise.py) · [答案](lessons/91-line-hunks/solution.py) · [测试](lessons/91-line-hunks/test_lab.py) · [进阶](lessons/91-line-hunks/DEEP_DIVE.zh-CN.md) · [教材](lessons/91-line-hunks/TEXTBOOK.zh-CN.md) |
| [92. 仓库路径边界与符号链接](lessons/92-path-boundary/README.zh-CN.md) | L4  \|  根目录 /repo，src/a.py 通过；../secret 及指向外部的链接拒绝。 | [练习](lessons/92-path-boundary/exercise.py) · [答案](lessons/92-path-boundary/solution.py) · [测试](lessons/92-path-boundary/test_lab.py) · [进阶](lessons/92-path-boundary/DEEP_DIVE.zh-CN.md) · [教材](lessons/92-path-boundary/TEXTBOOK.zh-CN.md) |
| [93. 基于覆盖率的回归测试选择](lessons/93-test-selection/README.zh-CN.md) | L4  \|  t1 覆盖 a,b 成本 2，t2 覆盖 c 成本 1，预算 3 覆盖 a,b,c。 | [练习](lessons/93-test-selection/exercise.py) · [答案](lessons/93-test-selection/solution.py) · [测试](lessons/93-test-selection/test_lab.py) · [进阶](lessons/93-test-selection/DEEP_DIVE.zh-CN.md) · [教材](lessons/93-test-selection/TEXTBOOK.zh-CN.md) |

[↑ 返回总目录](#contents)

<a name="part-10"></a>

## Part 10 · 多模态与语音 Agent

**学什么：** 对齐时间戳证据，从流式事件检测轮次及打断。

**前置知识：** 第 2–3、5 部分。

**什么情况下可以跳过：** 纯文本系统可选学；语音工程师通过区间/VAD 验收可跳过熟悉基础。

**学完应能做到：** 测端点延迟和轮次拆合错误，区分声学活动与语义完成。

| 课程 | 内容要点 | 实践与进阶资料 |
|---|---|---|
| [99. 多模态时间戳对齐](lessons/99-temporal-alignment/README.zh-CN.md) | L5  \|  窗口 [2,5)，证据 [1,3) 重叠 1，[5,7) 重叠 0。 | [练习](lessons/99-temporal-alignment/exercise.py) · [答案](lessons/99-temporal-alignment/solution.py) · [测试](lessons/99-temporal-alignment/test_lab.py) · [进阶](lessons/99-temporal-alignment/DEEP_DIVE.zh-CN.md) · [教材](lessons/99-temporal-alignment/TEXTBOOK.zh-CN.md) |
| [100. 语音 Agent 轮次切分与滞回](lessons/100-vad-turns/README.zh-CN.md) | L5  \|  帧 [0,1,1,0,1,0,0]，onset=2、offset=2，输出 [1,5)。 | [练习](lessons/100-vad-turns/exercise.py) · [答案](lessons/100-vad-turns/solution.py) · [测试](lessons/100-vad-turns/test_lab.py) · [进阶](lessons/100-vad-turns/DEEP_DIVE.zh-CN.md) · [教材](lessons/100-vad-turns/TEXTBOOK.zh-CN.md) |

[↑ 返回总目录](#contents)

<a name="part-11"></a>

## Part 11 · 端到端项目与毕业设计

**学什么：** 把机制组合成可测试的离线 Agent。Demo 是可运行教学基线，不是真实 LLM 集成或生产服务。

**前置知识：** 第 3 部分，额外建议先修见下表。

**什么情况下可以跳过：** 已有同类项目、测试和可复现评估，可跳过重复项目；建议至少选一个匹配方向，不必做完 12 个。

**学完应能做到：** 演示任务成功、失败恢复、测试与已知局限。

| 项目 | 仓库根目录运行 | 建议先修部分 |
|---|---|---|
| [客服 Agent](capstone/README.zh-CN.md) | `python capstone/demo.py` | 3,5 |
| [知识检索 Agent](capstone/README.zh-CN.md) | `python capstone/knowledge_demo.py` | 4 |
| [证据优先的研究 Agent](projects/research/README.zh-CN.md) | `python -m projects.demo research` | 3,4,6 |
| [持久化工作流与故障恢复](projects/durable/README.zh-CN.md) | `python -m projects.demo durable` | 5 |
| [版本感知记忆 Agent](projects/memory/README.zh-CN.md) | `python -m projects.demo memory` | 4,5 |
| [成本感知模型级联](projects/cascade/README.zh-CN.md) | `python -m projects.demo cascade` | 6 |
| [代码仓库导航与受保护编辑 Agent](projects/coding/README.zh-CN.md) | `python -m projects.demo coding` | 9,5 |
| [结构化查询数据分析 Agent](projects/analytics/README.zh-CN.md) | `python -m projects.demo analytics` | 3,5 |
| [带显式审批的日程助手](projects/calendar/README.zh-CN.md) | `python -m projects.demo calendar` | 3,5 |
| [文档抽取与 Schema 验证 Agent](projects/extraction/README.zh-CN.md) | `python -m projects.demo extraction` | 2,3 |
| [SRE 故障诊断 Agent](projects/incident/README.zh-CN.md) | `python -m projects.demo incident` | 5,6 |
| [多模态证据路由模拟器](projects/multimodal/README.zh-CN.md) | `python -m projects.demo multimodal` | 10 |

[毕业设计扩展任务（8 个方向）](capstone/README.zh-CN.md) · [专家架构设计与评分](docs/EXPERT.zh-CN.md) · [可选真实模型调用示例（未在线测试）](examples/live_model.py)

[↑ 返回总目录](#contents)

<a name="part-12"></a>

## Part 12 · 50 篇经典论文阅读与复现

**学什么：** 通过双语精读教程理解原始研究、假设、失效模式与复现方案。已撰写研读及复现计划，不代表 50 篇均已完整复现。

**前置知识：** 先学习对应主题部分。

**什么情况下可以跳过：** 应用方向按项目挑选论文即可；熟悉论文能解释机制和限制即可跳过，研究方向应实际复现选定组件。

**学完应能做到：** 解释一篇论文，复现一个机制并记录证据与差异。

### LLM 基础与指令微调（建议先修 Part 2）

| 论文 / 精读 | 领域 | 状态 |
|---|---|---|
| [01. Attention Is All You Need](papers/01.zh-CN.md) | Foundation | 精读已发布 |
| [02. Language Models are Few-Shot Learners](papers/02.zh-CN.md) | Foundation | 精读已发布 |
| [03. Training language models to follow instructions with human feedback](papers/03.zh-CN.md) | RL | 精读已发布 |

### Agent 推理与工具（建议先修 Part 3）

| 论文 / 阅读卡 | 领域 | 状态 |
|---|---|---|
| [04. Chain-of-Thought Prompting Elicits Reasoning in Large Language Models](papers/04.zh-CN.md) | Reasoning | 精读已发布 |
| [05. Self-Consistency Improves Chain of Thought Reasoning in Language Models](papers/05.zh-CN.md) | Reasoning | 精读已发布 |
| [06. ReAct: Synergizing Reasoning and Acting in Language Models](papers/06.zh-CN.md) | Agent | 精读已发布 |
| [07. Toolformer: Language Models Can Teach Themselves to Use Tools](papers/07.zh-CN.md) | Agent | 精读已发布 |
| [08. Reflexion: Language Agents with Verbal Reinforcement Learning](papers/08.zh-CN.md) | Agent | 精读已发布 |
| [09. Self-Refine: Iterative Refinement with Self-Feedback](papers/09.zh-CN.md) | Agent | 精读已发布 |
| [10. Tree of Thoughts: Deliberate Problem Solving with Large Language Models](papers/10.zh-CN.md) | Reasoning | 精读已发布 |
| [11. Language Agent Tree Search Unifies Reasoning, Acting, and Planning in Language Models](papers/11.zh-CN.md) | Reasoning | 精读已发布 |
| [12. Large Language Models as Optimizers](papers/12.zh-CN.md) | Reasoning | 精读已发布 |

### 记忆与检索（建议先修 Part 4）

| 论文 / 阅读卡 | 领域 | 状态 |
|---|---|---|
| [13. Generative Agents: Interactive Simulacra of Human Behavior](papers/13.zh-CN.md) | Memory | 精读已发布 |
| [14. MemGPT: Towards LLMs as Operating Systems](papers/14.zh-CN.md) | Memory | 精读已发布 |
| [15. Lost in the Middle: How Language Models Use Long Contexts](papers/15.zh-CN.md) | Memory | 精读已发布 |
| [16. Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks](papers/16.zh-CN.md) | Retrieval | 精读已发布 |
| [17. Dense Passage Retrieval for Open-Domain Question Answering](papers/17.zh-CN.md) | Retrieval | 精读已发布 |
| [18. BEIR: A Heterogeneous Benchmark for Zero-shot Evaluation of Information Retrieval Models](papers/18.zh-CN.md) | Retrieval | 精读已发布 |
| [19. ColBERT: Efficient and Effective Passage Search via Contextualized Late Interaction over BERT](papers/19.zh-CN.md) | Retrieval | 精读已发布 |
| [20. HyDE: Precise Zero-Shot Dense Retrieval without Relevance Labels](papers/20.zh-CN.md) | Retrieval | 精读已发布 |
| [21. Self-RAG: Learning to Retrieve, Generate, and Critique through Self-Reflection](papers/21.zh-CN.md) | Retrieval | 精读已发布 |
| [22. RAPTOR: Recursive Abstractive Processing for Tree-Organized Retrieval](papers/22.zh-CN.md) | Retrieval | 精读已发布 |
| [23. Retrieval-Augmented Generation for Large Language Models: A Survey](papers/23.zh-CN.md) | Retrieval | 精读已发布 |

### 后训练与强化学习（建议先修 Part 7）

| 论文 / 阅读卡 | 领域 | 状态 |
|---|---|---|
| [24. Proximal Policy Optimization Algorithms](papers/24.zh-CN.md) | RL | 精读已发布 |
| [25. Trust Region Policy Optimization](papers/25.zh-CN.md) | RL | 精读已发布 |
| [26. Policy Gradient Methods for Reinforcement Learning with Function Approximation](papers/26.zh-CN.md) | RL | 精读已发布 |
| [27. High-Dimensional Continuous Control Using Generalized Advantage Estimation](papers/27.zh-CN.md) | RL | 精读已发布 |
| [28. Direct Preference Optimization: Your Language Model is Secretly a Reward Model](papers/28.zh-CN.md) | RL | 精读已发布 |
| [29. DeepSeekMath: Pushing the Limits of Mathematical Reasoning in Open Language Models](papers/29.zh-CN.md) | RL | 精读已发布 |
| [30. Back to Basics: Revisiting REINFORCE Style Optimization for Learning from Human Feedback in LLMs](papers/30.zh-CN.md) | RL | 精读已发布 |
| [31. DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via Reinforcement Learning](papers/31.zh-CN.md) | RL | 精读已发布 |

### 推理系统（建议先修 Part 8）

| 论文 / 阅读卡 | 领域 | 状态 |
|---|---|---|
| [32. FlashAttention: Fast and Memory-Efficient Exact Attention with IO-Awareness](papers/32.zh-CN.md) | Inference | 精读已发布 |
| [33. FlashAttention-2: Faster Attention with Better Parallelism and Work Partitioning](papers/33.zh-CN.md) | Inference | 精读已发布 |
| [34. Efficient Memory Management for Large Language Model Serving with PagedAttention](papers/34.zh-CN.md) | Inference | 精读已发布 |
| [35. Fast Inference from Transformers via Speculative Decoding](papers/35.zh-CN.md) | Inference | 精读已发布 |
| [36. Accelerating Large Language Model Decoding with Speculative Sampling](papers/36.zh-CN.md) | Inference | 精读已发布 |
| [37. Orca: A Distributed Serving System for Transformer-Based Generative Models](papers/37.zh-CN.md) | Inference | 精读已发布 |
| [38. SGLang: Efficient Execution of Structured Language Model Programs](papers/38.zh-CN.md) | Inference | 精读已发布 |
| [39. DistServe: Disaggregating Prefill and Decoding for Goodput-optimized Large Language Model Serving](papers/39.zh-CN.md) | Inference | 精读已发布 |

### Coding Agent（建议先修 Part 9）

| 论文 / 阅读卡 | 领域 | 状态 |
|---|---|---|
| [40. SWE-bench: Can Language Models Resolve Real-World GitHub Issues?](papers/40.zh-CN.md) | Coding | 精读已发布 |
| [41. SWE-agent: Agent-Computer Interfaces Enable Automated Software Engineering](papers/41.zh-CN.md) | Coding | 精读已发布 |
| [42. RepoCoder: Repository-Level Code Completion Through Iterative Retrieval and Generation](papers/42.zh-CN.md) | Coding | 精读已发布 |
| [43. Evaluating Large Language Models Trained on Code](papers/43.zh-CN.md) | Coding | 精读已发布 |

### Agent 评估与安全（建议先修 Part 5,6）

| 论文 / 阅读卡 | 领域 | 状态 |
|---|---|---|
| [44. AgentBench: Evaluating LLMs as Agents](papers/44.zh-CN.md) | Benchmark | 精读已发布 |
| [45. WebShop: Towards Scalable Real-World Web Interaction with Grounded Language Agents](papers/45.zh-CN.md) | Benchmark | 精读已发布 |
| [46. WebArena: A Realistic Web Environment for Building Autonomous Agents](papers/46.zh-CN.md) | Benchmark | 精读已发布 |
| [47. OSWorld: Benchmarking Multimodal Agents for Open-Ended Tasks in Real Computer Environments](papers/47.zh-CN.md) | Benchmark | 精读已发布 |
| [48. τ-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains](papers/48.zh-CN.md) | Benchmark | 精读已发布 |
| [49. GAIA: a benchmark for General AI Assistants](papers/49.zh-CN.md) | Benchmark | 精读已发布 |
| [50. AgentDojo: A Dynamic Environment to Evaluate Prompt Injection Attacks and Defenses for LLM Agents](papers/50.zh-CN.md) | Security | 精读已发布 |

[↑ 返回总目录](#contents)

<a name="part-13"></a>

## Part 13 · Benchmark 与可复现研究实验

**学什么：** 比较基线、运行消融、记录实际结果与限制。

**前置知识：** 第 6 部分及相关专题（4、7、8）。

**什么情况下可以跳过：** 仅需第一个 Demo 可暂缓，作性能结论前应回来；比较 Agent 时不能跳过评估。

**学完应能做到：** 复现一个实验、保存结果，区分实测和模拟。

| 资料 | 范围 | 运行与证据 |
|---|---|---|
| [Benchmark 协议](benchmarks/README.zh-CN.md) | 真实公开 BEIR SciFact 检索；合成组件消融；未来评测方案 | `python -m benchmarks.scifact --download` · `python -m benchmarks.components` |
| [首批实测报告](benchmarks/RESULTS.zh-CN.md) | 实际 SciFact 分数与合成组件输出，非完整 Agent/GPU 成绩 | [CI run](https://github.com/chenhuiyu/agent-engineering-from-scratch/actions/runs/48977741397) |
| [12 个教材研究实验](textbook/README.zh-CN.md) | 合成研究程序和 Notebook，已在上面课程表逐项列出 | `python -m textbook.run_research` · [CI run](https://github.com/chenhuiyu/agent-engineering-from-scratch/actions/runs/48983452921) |

未来尚未运行的方案：SWE-bench、AgentBench、AgentDojo（见 Benchmark 协议）。模拟 tick 不是 GPU 延迟，玩具奖励实验不是完整 LLM 训练。

[↑ 返回总目录](#contents)

<a name="part-14"></a>

## Part 14 · 面试、架构答辩与进一步学习

**学什么：** 用 Coding、系统设计、故障排查、FDE 场景和架构答辩巩固能力，按需使用参考资源。

**前置知识：** 通用面试建议第 1–6 部分，高级专题按岗位选择。

**什么情况下可以跳过：** 近期不求职可跳过面试题，按需查阅架构评分与资源。

**学完应能做到：** 完成一次相关模拟面试，用测试证明一项设计取舍。

### 60 道面试题

60 道题，附答案提纲，另有模拟面试方案。先看[总览页](docs/INTERVIEW.zh-CN.md)。

![Coding 题库地图：正确性与失败（6 道）](docs/diagrams/localized/interview-coding-map-correctness.zh-CN.svg)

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

### 学习与架构指南

![毕业项目：客服 Agent](docs/diagrams/mermaid/capstone.svg)

| 项目 | 内容 |
|---|---|
| [毕业项目：从客服 Agent 到生产架构](capstone/README.zh-CN.md) | 不用框架、从组件搭建本地客服 agent：确定性模拟器、合成订单库、显式租户授权。 |
| [24 周学习与能力验收](docs/STUDY_GUIDE.zh-CN.md) | 学习计划：每周 8–12 小时，约 192–288 小时，按课程顺序而非编号学习。 |
| [专家专题研究与架构设计](docs/EXPERT.zh-CN.md) | 研究与设计作业：RFC、实验与架构研究，不是生产系统。 |
| [精选学习资源](docs/RESOURCES.zh-CN.md) | 官方教材、论文与工程博客精选；API 与协议以当前官方版本为准。 |

### 贡献与许可

[面试题库](docs/INTERVIEW.zh-CN.md) · [贡献指南](CONTRIBUTING.md) · [安全政策](SECURITY.md)

SciFact 使用真实公开数据，其余离线示例使用合成样例。核心实验不需要 API key。可选的在线模型示例需要网络与 key，且未经在线测试。采用 [MIT License](LICENSE) 授权。

[100 门进阶研读备用目录](docs/DEEP_DIVES.zh-CN.md) · [100 章完整教材备用目录](textbook/README.zh-CN.md) · [高级算法备用目录](docs/ADVANCED.zh-CN.md) · [专家机制备用目录](docs/MASTERY.zh-CN.md) · [基础长讲义备用目录](docs/foundations/README.zh-CN.md)

[↑ 返回总目录](#contents)
