# 毕业项目：从客服 Agent 到生产架构

[English](README.md) · [课程主页](../README.zh-CN.md)

所有示例数据为虚构数据。离线参考实现不是可直接部署的生产系统。先运行 `python capstone/demo.py` 和 `python -m unittest discover -s capstone -v`。

![毕业项目：客服 Agent — 架构图](../docs/diagrams/mermaid/capstone.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
sequenceDiagram
    participant U as User
    participant R as Runtime
    participant M as Decision function
    participant T as Order tool
    U->>R: Where is A100?
    R->>M: Question and history
    M->>R: lookup_order(A100)
    R->>T: Actor + validated arguments
    T->>R: Authorized status or generic error
    R->>M: Tool result
    M->>R: Final answer
    R->>U: Answer and trace
```
</details>

## 项目 1：客服 Agent（已有参考实现）

阅读 agent.py：模型模拟器根据历史提出调用，runtime 验证参数，订单工具验证租户权限，结果返回模型，再得到最终答案。六项原有测试覆盖正常请求及权限与执行错误。自行实现只读物流政策工具，加入未知工具、错误参数、跨租户和循环测试。报告任务完成率、平均工具次数、错误类别。

## 项目 2：知识库 Agent（已有离线检索、引用验证基线）

运行 `python capstone/knowledge_demo.py`。实现文档准入、分词、BM25、排名、证据引用和拒答。参考实现只输出原文证据，不声称生成式问答质量。扩展至 dense + RRF，加入 20 份虚构文档、10 个标注查询与超范围问题。分别报告 Recall@k、MRR、答案准确性和引用正确率。必须先过滤租户权限再检索。

![毕业项目架构：runtime、工具与扩展](../docs/diagrams/mermaid/capstone-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    U["User"] --> R["Runtime"]
    R --> M["Decision function: deterministic simulator"]
    M --> R
    R --> T1["Order tool: tenant authorization"]
    T1 --> S["Synthetic order store: read-only"]
    R --> T2["Shipping policy tool: Project 1"]
    R --> K["Knowledge retrieval and citations: Project 2"]
    R --> W["Durable workflow and checkpoint: Project 3"]
    R --> A["Localhost API, rate limits, trace IDs: Project 4"]
    M --> MEM["Versioned memory: Project 5"]
    M --> EV["Eval harness and model cascade: Project 6"]
    R --> V["Voice and multimodal: Project 7"]
    R --> F["FDE architecture defense: Project 8"]
```
</details>

## 项目 3：可恢复的研究工作流（设计与实现作业）

使用分页、异步、DAG 和 checkpoint 实验构建三个依赖阶段：检索、证据整合、报告。用持久存储记录任务进度及产物哈希，注入检查点前后崩溃。比较恢复耗时、重复执行、质量和成本；写入外部服务的副作用需幂等键及对账。至少测试超时、取消、重复消息、不可恢复失败。

## 项目 4：生产风格 Agent（设计与实现作业）

本地 HTTP API、可信身份、租户 ACL、预算预留、审批、熔断、队列、trace、离线和线上评估。定义 SLO、风险门槛、灰度与回滚。对照专家课程提交架构 RFC、威胁模型、压测、故障注入报告与复现说明；不能将模拟服务直接公网部署。

## 项目 5：长期记忆系统（专家作业）

构造 50 个合成用户、不断变化的事实和偏好。比较无记忆、窗口、检索与版本化记忆。测试来源、冲突、过期、撤权、删除及派生索引更新，报告 stale-memory rate、召回、泄露数与成本。

## 项目 6：Agent 评估与模型级联（专家作业）

至少 100 个独立任务，按难度和工具类型分层；设计开发/测试集，比较小模型、大模型与级联策略。配对 bootstrap 报告质量差、成本、p95，绘制 Pareto 前沿。发布前定义硬安全门槛和最低样本量。

## 项目 7：多模态/语音 Agent（专家作业）

模拟转录流、打断、视觉证据、工具执行和确认，评价首响应延迟、纠错、任务状态及安全性。真实 ASR/TTS 接入可选，必须有授权及隐私设计。

## 项目 8：企业 FDE 架构答辩（专家作业）

针对虚构企业，访谈需求、建立业务基线、提出 PoC、集成契约和生产部署方案。交付 ADR、容量估计、数据治理、风险登记册、评估方案和回滚计划。依据 [专家评分标准](../docs/EXPERT.zh-CN.md) 答辩。

真实模型接入请参考 [示例](../examples/README.zh-CN.md)，需要网络和 API key，尚未在线验证。

![毕业项目搭建顺序：项目 1–8](../docs/diagrams/mermaid/capstone-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    P1["Project 1: customer support agent baseline<br/>6 automated tests pass"]
    P2["Project 2: knowledge assistant<br/>recall at k plus citation eval"]
    P3["Project 3: durable research workflow<br/>crash before and after checkpoint, resume"]
    P4["Project 4: production-style agent<br/>SLOs, rollback, threat model"]
    P5["Projects 5 to 7: memory, eval cascade, voice<br/>compare variants on held-out tasks"]
    P8["Project 8: enterprise FDE architecture defense<br/>ADRs, risk register, rollback plan"]
    P1 --> P2 --> P3 --> P4 --> P5 --> P8
```
</details>
