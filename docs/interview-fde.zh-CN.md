# 面试题库：D. FDE-style scenarios

[English](interview-fde.md)

10 道题，附答题要点。[← 返回题库主页](INTERVIEW.zh-CN.md)

## D. FDE 场景题

![FDE 场景题地图：10 道题按主题分组](diagrams/mermaid/interview-fde-1.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["FDE scenarios: 10 questions"] --> S["Scoping"]
    A --> X["Expectations"]
    A --> T["Trust and data"]
    A --> C["Communication"]
    A --> P["Prioritization and incidents"]
    S --> S1["Q51 refunds with no policy doc"]
    S --> S2["Q54 two-week pilot, unclear criteria"]
    X --> X1["Q52 client wants 100 percent accuracy"]
    X --> X2["Q58 real-time on a 30s pipeline"]
    T --> T1["Q53 act on email instructions"]
    T --> T2["Q57 privacy blocks the design"]
    T --> T3["Q56 legacy system with no API"]
    C --> C1["Q55 explain a refusal"]
    C --> C2["Q60 incident on a client call"]
    P --> P1["Q59 prioritize 5 requests, 1 engineer"]
```
</details>

### 51. 客户想让 agent“直接处理退款”，但没有任何政策文档。怎么界定范围？

- 不在口头政策上建系统：先从过往退款决定、工单和支持团队那里把规则提取出来再写代码。
- 书面界定边界：哪些退款自动批准、哪些需要人工、最高金额多少。
- 先做只读试点：agent 起草决定、人工批准，政策从真实案例里学出来。
- 把缺失的政策变成交付物：客户签字的一页决策表是项目的一部分。
- 客户不愿定义政策，范围就是政策发现阶段，不是开发。

### 52. 客户坚持要求 100% 准确。怎么回应？

- 直说：开放式工作上没有 agent（人或模型）能做到 100%，诚实目标是可度量的错误率。
- 重构需求：哪些错误不可接受（退错款、泄露错误数据），哪些可以容忍（一句别扭的话）？
- 按风险设计：不可逆操作人工审批、验证步骤、度量错误率的评估。
- 把数字写进合同当作 SLO 并附度量方法，而不是当作保证。
- 客户无法接受任何错误，范围就是 human-in-the-loop 工具，不是自主 agent。

![好的 vs 弱的客户回应](diagrams/mermaid/interview-fde-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart LR
    subgraph Strong["Strong response"]
        G1["State the limit plainly"]
        G2["Name which errors are unacceptable"]
        G3["Offer design plus SLO with measurement"]
        G4["Written scope, signed off"]
    end
    subgraph Weak["Weak response"]
        W1["Promise 100 percent accuracy"]
        W2["Blame the model"]
        W3["Build on a verbal policy"]
        W4["Start without a definition of done"]
    end
    G1 --> G2 --> G3 --> G4
    W1 --> W2 --> W3 --> W4
```
</details>

### 53. 客户想让 agent 按邮件指令行动。怎么办？

- 把邮件当作不可信输入：任何人都能发邮件，转发链让发件人身份含糊。
- 要求认证：指令必须来自已验证发件人，走与客户身份绑定的渠道。
- 限定操作范围：先做只读操作，不可逆操作只走显式审批步骤。
- 每次行动都记录来源邮件、发件人和确切指令，任何争议都可追溯。
- 提供更安全的替代方案：经批准的指令队列，或客户审查确认的 dashboard。

### 54. 为一次 2 周试点界定范围，成功标准不明确。

- 拒绝在没有书面完成定义的情况下开工，哪怕只有一段话：试点要证明什么、怎么度量。
- 选一个窄工作流、一个用户群；想什么都证明的试点什么都证明不了。
- 定义基线：今天这项工作怎么做，改善到什么程度才值得继续。
- 约定决策点：谁在哪个日期、凭哪些数字决定 go/no-go。
- 从第一天就埋点，让最终决策依据数据，而不是最后一次会议上的印象。

![如何处理客户场景](diagrams/mermaid/interview-fde-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    L["Listen: what does the client actually want?"] --> R["Restate the constraint in writing"]
    R --> F["Reframe: a measured target, not a guarantee"]
    F --> D["Propose design: guardrails, approval, evals"]
    D --> S["Get written sign-off on scope and SLO"]
    S --> P["Pilot narrow: one workflow, one group, metrics from day one"]
    P --> V["Decide go or no-go from data"]
    F -->|client accepts no error| H["Scope is a human-in-the-loop tool"]
```
</details>

### 55. 向非技术干系人解释 agent 为什么拒绝了一个请求。

- 先讲结果，不讲机制：用户要了什么、agent 做了什么、为什么这样做是对的。
- 用 plain language 说出规则：“公司政策允许 30 天内退款；这单已是 45 天前。”
- 拿出证据：agent 依据的政策条款和订单详情。
- 给出下一步：谁可以 override，用户怎么联系到他们。
- 绝不甩锅给模型、不躲在“AI 决定的”后面；拒绝是产品决策，有负责人。

### 56. 客户要把 agent 接到没有 API 的老系统上。怎么推进？

- 先摸清实际有什么：数据库访问、文件导出、界面、批处理任务，分别归谁管。
- 优先最不脆弱的集成：读副本或定时导出，胜过屏幕抓取或 RPA。
- 写操作要有 sanctioned 路径：存储过程、队列或人工确认步骤，而不是直接写表。
- 诚实报价风险：无文档的集成会悄悄坏掉，报价要包含监控和 fallback。
- 没有可靠路径就直说，试点只覆盖确实有接口的系统。

### 57. 数据隐私约束挡住了最直接的设计。怎么调整？

- 精确重述约束：哪些数据不能离开哪个边界，依据哪条法规或政策。
- 围绕它重新设计：敏感数据在区域内处理、发给模型前脱敏，或用更小的 on-prem 模型。
- 标识符与内容分离：agent 在脱敏记录上推理，只在最后一步重新关联身份。
- 把残余风险和控制措施写下来，让客户的数据负责人签字，不只是项目发起人。
- 约束让用例不可行就尽早直说，而不是建一个无法上线的设计。

### 58. 客户要在 30 秒时延的 pipeline 上实现实时回答。怎么处理？

- 诚实展示时延预算：30 秒花在哪里，哪些环节可压缩。
- 拆分答案：先快速返回确认加部分结果，完整答案随到随流式输出。
- 压缩关键路径：缓存常见答案、并行化独立检索、减少模型调用次数。
- 重置预期：定义这个用例里“实时”到底指什么，并约定 pipeline 能达到的 SLO。
- 时延根源在数据源，答案是重新设计数据源，不是写更快的 prompt。

### 59. 一个工程师，5 个功能需求，怎么排优先级？

- 按用户影响、收入或风险、工作量、可逆性给每个需求打分；打分和客户一起做，不是替他们做。
- 直接砍掉一个需求：只有一个工程师，否掉最弱的那个，其他四个才做得完。
- 按学习价值排序：先做能回答最大开放问题的需求，让后续工作有更好的信息。
- 让取舍可见：一页 roadmap，写明什么何时上线、什么被推迟、为什么。
- 每周重审优先级；两周前的排序在新信息出现的那一刻就过时了。

### 60. 在客户电话上处理生产事故。

- 保持冷静，说清你知道什么、不知道什么、下一步做什么；绝不在客户面前猜测。
- 现场分级：是全面故障还是局部降级，影响了谁？
- 给出即时缓解：回滚、停用 agent，或切到人工处理，同时继续排查。
- 承诺下一次更新的时间，而不是承诺根因；“30 分钟内更新进展”是能兑现的承诺。
- 电话后写下来：时间线、影响、根因、修复，分享给客户。

---

← [C. Troubleshooting](interview-troubleshooting.zh-CN.md) · [题库主页](INTERVIEW.zh-CN.md)
