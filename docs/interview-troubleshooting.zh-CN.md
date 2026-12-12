# 面试题库：C. Troubleshooting

[English](interview-troubleshooting.md)

10 道题，附答题要点。[← 返回题库主页](INTERVIEW.zh-CN.md)

## C. 故障排查

![故障排查题型地图：10 个事故按症状分组](diagrams/mermaid/interview-troubleshooting-1.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["Troubleshooting drills: 10 incidents"] --> L["Latency"]
    A --> P["Loops and state"]
    A --> R["Retrieval"]
    A --> S["Safety and isolation"]
    A --> E["Environment and cost"]
    L --> L1["Q41 p95 doubled after a prompt change"]
    L --> L2["Q50 intermittent 500s on long conversations"]
    P --> P1["Q42 same tool called 40 times"]
    P --> P2["Q47 state never advances"]
    R --> R1["Q43 recall dropped after a re-chunk"]
    R --> R2["Q46 answers worse after compaction"]
    S --> S1["Q44 user saw another tenant's order"]
    S --> S2["Q49 model keeps calling a deprecated tool"]
    E --> E1["Q45 evals pass locally, fail in CI"]
    E --> E2["Q48 cost tripled with no traffic change"]
```
</details>

### 41. 改了 prompt 后 p95 翻倍。哪里坏了，怎么找？

- 对比改动前后的 trace：哪个 span 变长了，模型时延、token 数，还是工具往返次数？
- 更长的 prompt 会增加 time-to-first-token 和单 token 成本；更含糊的 prompt 会导致额外工具调用或重试。
- 检查受影响人群：是全部请求，还是某个切片（长对话、某个租户、某个模型）？
- 检查发布：prompt 改动是不是唯一变化，还是模型版本或配置一起发了？
- 用旧 prompt 在同样输入上复现；p95 恢复了就是 prompt 的问题，不是基础设施。

### 42. Agent 循环调用同一个工具 40 次。哪里坏了，怎么找？

- 读 trace：每次参数完全相同，还是模型在微调参数？
- 相同参数、相同结果意味着循环没有进度信号：agent 判断不出调用已成功。
- 检查工具结果格式：含糊或空的结果给不了模型可行动的信息，于是它重试。
- 检查终止条件：最大步数、重复调用检测、停滞检测本应更早触发。
- 修复：让工具结果显式说明（改了什么、还缺什么），并强制重复调用上限。

![调试决策树](diagrams/mermaid/interview-troubleshooting-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    S["Symptom reported"] --> C["Contain first if data leak or outage"]
    C --> R["Reproduce on the same inputs"]
    R --> B["Compare before vs after: what changed?"]
    B --> I["Isolate the span or slice in traces"]
    I --> L["Which layer? prompt, tool, data, infra"]
    L --> F["Fix plus a regression test that proves it"]
    F --> V["Verify on the eval set before closing"]
    R -->|cannot reproduce| N["Check hidden state: cache, seed, environment"]
    N --> B
```
</details>

### 43. 重新分块后检索召回下降。哪里坏了，怎么找？

- 在标注检索集上跑改动前后对比：哪些 query 丢了相关文档？
- 检查 chunk 边界：关键段落可能被切进两个 chunk，两个 chunk 单独打分都不高。
- 检查 chunk 大小：chunk 变小会稀释 BM25 词频；变大会把答案埋进噪声。
- 检查索引：旧索引是否完全替换，还是新旧 chunk 混在一起？
- 按 recall@k 重调 chunk 大小和 overlap，旧索引保留到新索引在评估集上胜出为止。

### 44. 用户看到了另一个租户的订单。哪里坏了，怎么找？

- 先止血：这是数据泄漏事故，不是普通调试。
- 追踪那次确切请求：会话里的租户 ID 是哪个，查询用的租户 ID 是哪个？
- 检查租户过滤是在数据层生效，还是只写在 prompt 里；prompt 里的过滤不是控制手段。
- 检查工具：它是不是接受了模型传来的租户或订单 ID，而不是用已认证会话里的？
- 加回归测试：尝试跨租户读取并证明会失败，同时审计日志里是否有其他同类情况。

### 45. 评估本地通过、CI 失败。哪里坏了，怎么找？

- 对比环境：模型版本、temperature、prompt 文件、工具版本、环境变量。
- 检查非确定性：随机 agent 本地靠运气通过、CI 靠运气失败；两边都跑 N 次。
- 检查隐藏状态：本地缓存、热索引、已播种的数据库，CI 里都没有。
- 检查时间和网络差异：CI 可能触发限流或更慢的接口，改变超时行为。
- 锁定所有依赖和 seed，以 CI 为准；只在本地通过不算通过。

### 46. 压缩后 agent 的答案变差了。哪里坏了，怎么找？

- 对比摘要和原始 transcript：agent 后来需要的哪些事实被丢了或写歪了？
- 检查摘要是否保留了可行动状态（约束、已确认的值、待处理副作用），还是只有叙事。
- 检查压缩触发时机：是不是触发太早，把 agent 还需要原文的轮次压掉了？
- 同一批下游任务在压缩前和压缩后的 transcript 上各跑一次，比较通过率。
- 修复：结构化摘要（决策、事实、待办项），最近轮次保留原文更久。

### 47. 工具调用都成功，但状态始终不推进。哪里坏了，怎么找？

- 检查工具结果是否真的追加进了 transcript，以及 message role 是否正确。
- 检查写入路径：工具可能返回成功，但数据库写入失败或被悄悄回滚。
- 检查幂等性：重放的 key 可能返回缓存的成功，而没有重新执行副作用。
- 检查状态机：步骤可能在副作用提交前就被标记完成，crash 后就丢了。
- 加端到端检查：每次写工具后把状态读回来，确认变了再继续。

### 48. 流量没变，成本翻了三倍。哪里坏了，怎么找？

- 按模型、token 类型、步骤拆分每任务成本；激增通常集中在一处。
- 检查上下文膨胀：历史变长、检索 chunk 变多，或最近改动让 prompt 变长。
- 检查重试和循环：错误率上升或 agent 循环会让每任务调用数成倍增加。
- 检查路由变化：流量可能从便宜模型切到了强模型。
- 检查缓存回归：缓存 key 变了或缓存被关掉，命中全变成全价调用。

![好的 vs 弱的故障排查回答](diagrams/mermaid/interview-troubleshooting-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart LR
    subgraph Good["Strong answer"]
        G1["Contain first if leak"]
        G2["Trace evidence: span and slice"]
        G3["Root cause by layer"]
        G4["Regression test and audit"]
    end
    subgraph Weak["Weak answer"]
        W1["Guesses a cause"]
        W2["No trace or slice"]
        W3["Fixes the symptom only"]
        W4["No test to prevent recurrence"]
    end
    G1 --> G2 --> G3 --> G4
    W1 --> W2 --> W3 --> W4
```
</details>

### 49. 模型一直调用已废弃的工具。哪里坏了，怎么找？

- 检查模型实际收到的工具列表：废弃工具可能还在注册表里，或还写在 system prompt 中。
- 检查描述：如果旧工具的描述比新工具更贴合任务，模型会优先选它。
- 检查缓存的 prompt 或已部署配置里的过期工具定义。
- 从注册表里删掉工具，不只从文档里删；模型看得见的工具就是模型能调用的工具。
- 需要迁移窗口时，让旧工具返回错误并指引到新工具。

### 50. 只有长对话间歇性报 500。哪里坏了，怎么找？

- 把失败与上下文大小关联：长对话逼近 token 上限、超时或 payload 大小上限。
- 检查 trace 里失败的那一跳：是模型调用、工具调用，还是响应序列化？
- 检查无界增长：历史无压缩追加、工具结果无截断累积。
- 检查只有长轮次才会超出的超时：总轮次时延随上下文增长，固定超时开始失败。
- 用合成的长 transcript 复现，二分出开始失败的长度。

---

← [B. System design](interview-system-design.zh-CN.md) · [题库主页](INTERVIEW.zh-CN.md) · [D. FDE-style scenarios](interview-fde.zh-CN.md) →
