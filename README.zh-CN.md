# Agent Engineering from Scratch · 从零到 Agent 架构师

[English](README.md) · [简体中文](README.zh-CN.md)

**从第一性原理实现 Agent，而不只是导入框架。**

v0.3 · 46 个双语动手实验 · Python 3.11+ · 核心实验离线可运行

面向零 Agent 经验开发者；专家阶段是能力训练路线，不保证职业级别。高级实验为教学组件而非生产系统。

```mermaid
graph LR
    A[L0 Systems] --> B[L1 LLM apps] --> C[L2 Runtime] --> D[L3 Context and memory] --> E[L4 Production] --> F[L5 Architecture]
    C --> G[Support capstone]
    D --> H[Knowledge capstone]
    E --> I[Durable workflow capstone]
    F --> J[Research and release capstone]
```

## 快速开始

下载或克隆后在项目根目录执行。`--exercise` 模式在完成学生代码前会故意失败。

```bash
python scripts/check.py
python scripts/check.py 02-http-pagination --exercise
python capstone/demo.py
```

## 课程路线（按以下顺序学习，编号为稳定 ID）

[完整学习计划](docs/STUDY_GUIDE.zh-CN.md) · [参考资料](docs/RESOURCES.zh-CN.md) · [基础知识](docs/foundations/README.zh-CN.md) · [专家课题](docs/EXPERT.zh-CN.md) · [毕业项目](capstone/README.zh-CN.md)

### L0 · 编程与计算机系统基础

- [01. Python 数据与消息协议](lessons/01-python-data/README.zh-CN.md)

- [02. HTTP、REST API 与游标分页](lessons/02-http-pagination/README.zh-CN.md)

- [03. 异步 I/O、超时与并发](lessons/03-async-resilience/README.zh-CN.md)

- [39. SQL 事务与原子状态更新](lessons/39-sql-transactions/README.zh-CN.md)

### L1 · LLM 应用工程

- [18. 数值稳定性与采样](lessons/18-sampling/README.zh-CN.md)

- [04. LLM 基础与结构化输出](lessons/04-llm-foundations/README.zh-CN.md)

- [19. 流式响应与事件组装](lessons/19-streaming/README.zh-CN.md)

- [20. Deadline、重试与抖动](lessons/20-retry/README.zh-CN.md)

### L2 · Agent 运行时与编排

- [05. Tool Calling 与工具契约](lessons/05-tool-calling/README.zh-CN.md)

- [06. Agent Loop 与终止条件](lessons/06-agent-loop/README.zh-CN.md)

- [07. Workflow、规划与 DAG](lessons/07-workflows-planning/README.zh-CN.md)

- [11. MCP 与 JSON-RPC 基础](lessons/11-mcp/README.zh-CN.md)

- [12. Multi-Agent 路由与交接](lessons/12-multi-agent/README.zh-CN.md)

### L3 · 上下文、检索与记忆

- [08. Context Engineering 与预算分配](lessons/08-context-engineering/README.zh-CN.md)

- [09. Embedding、向量检索与 RAG](lessons/09-rag-retrieval/README.zh-CN.md)

- [21. 文档切分、索引与溯源](lessons/21-chunking/README.zh-CN.md)

- [22. BM25 关键词检索](lessons/22-bm25/README.zh-CN.md)

- [23. 混合检索与 RRF](lessons/23-hybrid/README.zh-CN.md)

- [24. 召回、MRR 与 nDCG](lessons/24-retrieval-metrics/README.zh-CN.md)

- [10. 短期、长期记忆与 SQLite](lessons/10-memory/README.zh-CN.md)

- [25. 版本化记忆与冲突处理](lessons/25-memory-versioning/README.zh-CN.md)

- [26. 上下文压缩与证据保留](lessons/26-compaction/README.zh-CN.md)

- [37. 证据溯源与引用验证](lessons/37-grounding/README.zh-CN.md)

- [43. 记忆血缘、删除传播与派生产物](lessons/43-memory-lineage/README.zh-CN.md)

### L4 · 可靠安全的生产系统

- [13. Harness、事务与幂等](lessons/13-harness/README.zh-CN.md)

- [27. 持久化任务检查点](lessons/27-checkpoint/README.zh-CN.md)

- [28. 事务 Outbox 与去重](lessons/28-outbox/README.zh-CN.md)

- [16. 安全、权限与人工审批](lessons/16-security/README.zh-CN.md)

- [29. 审批绑定与防重放](lessons/29-approval/README.zh-CN.md)

- [30. 多租户隔离与检索 ACL](lessons/30-tenant-isolation/README.zh-CN.md)

- [17. 生产可靠性与 Circuit Breaker](lessons/17-production/README.zh-CN.md)

- [31. Token Bucket 限流与准入](lessons/31-rate-limit/README.zh-CN.md)

- [32. 成本预算与预留](lessons/32-budget/README.zh-CN.md)

- [15. Tracing、Metrics 与 Debugging](lessons/15-observability/README.zh-CN.md)

- [38. 有界队列与背压](lessons/38-backpressure/README.zh-CN.md)

- [40. 确定性重放与事件溯源执行](lessons/40-deterministic-replay/README.zh-CN.md)

- [41. 分布式 Worker 租约与 Fencing Token](lessons/41-fencing-tokens/README.zh-CN.md)

- [42. Prompt Injection 与权限信任边界](lessons/42-authority-boundaries/README.zh-CN.md)

- [44. Trace 采样与无偏指标估计](lessons/44-trace-sampling/README.zh-CN.md)

### L5 · 评估、优化与架构

- [14. Evaluation 与回归测试](lessons/14-evaluation/README.zh-CN.md)

- [33. 配对评估与 Bootstrap 置信区间](lessons/33-paired-evals/README.zh-CN.md)

- [34. 轨迹评估与状态验证](lessons/34-trace-evals/README.zh-CN.md)

- [35. 灰度发布与门槛](lessons/35-release-gates/README.zh-CN.md)

- [36. 模型级联与质量成本前沿](lessons/36-model-routing/README.zh-CN.md)

- [45. 置信度校准与选择性预测](lessons/45-calibration-abstention/README.zh-CN.md)

- [46. 评估数据泄漏与分组留出](lessons/46-grouped-eval-splits/README.zh-CN.md)

## 项目与贡献

[面试题](docs/INTERVIEW.zh-CN.md) · [贡献指南](CONTRIBUTING.md) · [安全说明](SECURITY.md)

所有数据为合成数据；无需 API key。真实模型示例需网络及密钥，未在线验证。采用 [MIT 许可证](LICENSE)。
