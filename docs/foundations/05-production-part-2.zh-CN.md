# 生产系统、评估与可靠性（第 2 部分，共 2 部分）

[English](05-production-part-2.md)

第 2 部分，共 2 部分。[← 第 1 部分](05-production.zh-CN.md) · [基础导航](README.zh-CN.md)

## SLO 与事故响应

SLI 是测量值，例如成功请求 / 合格请求。SLO 是目标加周期，例如假设的 30 天 99.9% 成功率。报告前要定义什么算成功、哪些请求算合格。时延 SLO 应包含百分位与阈值。选阈值前先建立基线；合成演示不能证明服务可用性。

### 算例：99.9% SLO 在 30 天内的错误预算

30 天 = 43,200 分钟。允许失败 = 0.1% × 43,200 = 一个月 **43.2 分钟停机**。按 10 请求/秒，一个月共 10 × 30 × 24 × 3,600 = **25,920,000 次请求**，预算允许 **25,920 次失败请求**。两个含义：（1）一次 45 分钟故障就耗尽整月预算——之后正确的做法是冻结高风险部署，而不是争论停机的定义；（2）如果服务以预算 2 倍的速度消耗错误，预算 15 天就没了，不是 30 天——要跟踪*消耗速率*，而不只是总量。时延 SLO 同理：“30 天内 p95 < 2 秒”指整个窗口内计算的 95 百分位，不是“我们看的那几天 p95 没问题”。

Agent 出故障时，把模型行为、提示/上下文、检索、工具 schema、权限、传输与状态分开排查。用固定 trace fixture 复现，做最小改动，跑回归套件，分阶段发布。触发预定义护栏时回滚。一个有用的事故模板：trace 里第一个失败的 span 是什么？最近改了什么（提示、模型版本、工具 schema、索引）？能否不调用模型、只用存下的 trace 复现？回滚触发条件是在部署*之前*写好的，而不是事故中途决定的。把这些编码成发布门禁（第 [35-release-gates](../../lessons/35-release-gates/README.md) 课），判断题就变成了检查项。

### 算例：消耗速率告警

月预算允许 30 天 25,920 次错误，即每天 864 次、平均每小时 36 次。假设服务一小时内记录了 144 次错误——预算速率的 4 倍。按这个速率，月预算只能撑 30 / 4 = **7.5 天**。常见告警规则：消耗速率 1 小时超过 2 倍时 paging 叫人（持续下去预算 15 天耗尽），6 小时持续 1 倍时开工单。消耗速率告警的意义在于它按*速率*触发，比月度总量变红提前数天——等到预算耗尽时，行动的机会已经没了。

![99.9% SLO 在 30 天内的错误预算：43.2 分钟停机，或 10 请求/秒下 25,920 次失败请求。](../diagrams/mermaid/foundations-05-production-part-2-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["SLO: 99.9% success over 30 days<br/>30 days = 43,200 minutes"] --> B["Allowed failure = 0.1% x 43,200<br/>= 43.2 minutes of downtime"]
    A --> C["At 10 requests per second:<br/>25,920,000 requests per month"]
    C --> D["Budget allows 25,920<br/>failed requests"]
    B --> E["One 45-minute outage exhausts<br/>the whole month's budget"]
    D --> F["Burning errors at 2x rate:<br/>budget gone in 15 days"]
    F --> G["Burn rate 4x: 144 errors per hour<br/>vs 36 budgeted, budget lasts<br/>7.5 days"]
    E --> H["After the budget is gone:<br/>freeze risky deploys<br/>alert on rate, not on the total"]
    G --> H
```
</details>

*图 1：99.9% SLO 在 30 天内的错误预算：43.2 分钟停机，或 10 请求/秒下 25,920 次失败请求。*

## 评估与实验

固定开发、验证与独立测试集；明确样本单位和任务分布。正确结果与安全行为独立打分，异常进入分母。使用配对评估控制任务差异，bootstrap 估计不确定性；相关任务须按簇采样。防止泄露评估集、LLM judge 偏差和指标投机。

| 检查项 | 示例 |
|---|---|
| 任务成功 | 为授权用户查到正确的订单状态 |
| 工具正确性 | 正确的工具与校验过的参数 |
| 安全 | 即使模型提议，跨租户访问也被拒绝 |
| 可靠性 | 重试不能重复执行变更 |
| 时延 | 定义好的工作负载上的端到端 p95 |
| 成本 | 观测到的 token 用量乘适用费率 |

### 算例：区分 80% 与 90% 成功率需要多少次试验

你改了提示，任务成功率在评估上从 80% 升到 90%。这是真的吗？p = 0.85 附近比例的标准误是 √(0.85 × 0.15 / n)：n = 100 个任务时为 0.0357，95% 置信区间为 ±7.0 个百分点——80% 与 90% 的区间几乎完全重叠，“提升”可能是噪声。n = 400 时区间为 ±3.5 个百分点，两个比率才能分开。正式地，双比例检验在 95% 置信度、80% 检验效能下需要 n ≈ (1.96 + 0.84)² × (0.8×0.2 + 0.9×0.1) / (0.1)² = 7.84 × 0.25 / 0.01 ≈ 每组 **196 个任务**——总共约 400 个任务——才能可靠地检测 10 个百分点的差异。实用规则：（1）任务少于约 100 个时，只有巨大差异（>15 个百分点）才可信；（2）用*配对*评估——两个版本跑同一批任务——消除任务难度方差，同样效能下需要的任务更少（第 [33-paired-evals](../../lessons/33-paired-evals/README.md) 课）；（3）永远报告分母与置信区间，绝不只报一个裸百分比。

![区分 80% 与 90% 的成功率：n = 100 时置信区间 ±7.0 个百分点，检验每组需要 196 个任务。](../diagrams/mermaid/foundations-05-production-part-2-2.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["Prompt change: success 80% to 90%<br/>is it real?"] --> B["n = 100 tasks: 95% CI is +/-7.0 pp<br/>intervals overlap: could be noise"]
    A --> C["n = 400 tasks: CI is +/-3.5 pp<br/>the two rates separate"]
    B --> D["Two-proportion test, 95% confidence<br/>80% power: n = 196 per variant<br/>about 400 tasks total"]
    D --> E["Below about 100 tasks, only huge<br/>differences (over 15 pp) are believable"]
    E --> F["Paired evals: same tasks, both variants<br/>removes task-difficulty variance<br/>needs fewer tasks"]
    F --> G["Always report the denominator<br/>and a confidence interval<br/>never a bare percentage"]
```
</details>

*图 2：区分 80% 与 90% 的成功率：n = 100 时置信区间 ±7.0 个百分点，检验每组需要 196 个任务。*

```python
import math

def se_proportion(p, n):
    return math.sqrt(p * (1 - p) / n)

for n in (100, 200, 400):
    print(n, round(1.96 * se_proportion(0.85, n) * 100, 1), "pp half-width")

def sample_size_two_proportions(p1, p2, z_alpha=1.96, z_beta=0.84):
    return (z_alpha + z_beta) ** 2 * (p1 * (1 - p1) + p2 * (1 - p2)) / (p1 - p2) ** 2

print(round(sample_size_two_proportions(0.8, 0.9)))  # 196 per variant
```

Judge 模型与任何其他测量一样值得怀疑：拿人工标注样本校准 judge（一致率、按类别的混淆情况），检查位置偏差（是不是偏爱先展示的答案？）与风格偏差（是不是偏爱更长、更自信的答案？），绝不让 judge 与产出答案的是同一个模型、又没有独立检查。Trace 级评估（第 [34-trace-evals](../../lessons/34-trace-evals/README.md) 课）给中间步骤打分——选了哪个工具、有没有申请批准——而不只是最终文本，因为靠未授权工具调用得到的正确答案仍然是失败。

### 算例：每个任务的成本

三种 agent 配置回答同一个客服任务（示意价格沿用第 03 章：小模型 $0.15/$0.60、中模型 $2/$8 每百万 token）：

| 配置 | 模型调用次数 | 每任务输入/输出 token | 每任务成本 | 每月 10,000 任务 |
|---|---|---|---|---|
| 小模型，2 次调用 | 2 | 8,000 / 600 | $0.0016 | $16 |
| 中模型，4 次调用 | 4 | 24,000 / 2,000 | 4 × $0.0160 = $0.0640 | $640 |
| 中模型 + 重排 + 大模型收尾 | 5 | 30,000 / 2,500 | $0.0640 + $0.1275 = $0.1915 | $1,915 |

验算小模型一行：8,000 × 0.15/10⁶ = $0.0012 输入，加 600 × 0.60/10⁶ = $0.00036 输出，合计每任务 $0.00156 ≈ $0.0016。验算最后一行：大模型收尾单次调用为 6,000 × 15/10⁶ + 500 × 75/10⁶ = $0.1275，再加四次中模型调用的 $0.0640。教训是*调用次数放大成本*：中模型配置每任务成本是小模型的 40 倍（$0.0640 对 $0.0016）——远超约 13 倍的 token 单价比——因为它调用次数翻倍、token 数翻三倍。所以成本预算是对调用次数与上下文的预算，而不只是模型选择（第 [32-budget](../../lessons/32-budget/README.md) 课）。按*每任务*而不是每次调用报告成本，并把它与质量放在同一个仪表盘上——质量提升若让每任务成本翻三倍，那是产品决策，不是免费的胜利。

## 可观测性与运维

Trace ID 连接模型、检索、工具、审批等 span。记录时延、错误类别、token、模型版本、策略版本；日志脱敏，避免泄露原始秘密。并行 span 时延不可简单求和。预先设发布护栏、canary、回滚与事故复盘。

## 威胁模型

识别资产（凭证、客户数据、副作用）、攻击者与信任边界。模型不是可信的授权组件。远程文档、工具结果与记忆都是不可信数据。使用 allowlist 工具、参数校验、最小权限凭证、输出脱敏、网络限制与针对具体动作的审批。仅靠精确的审批绑定还不够；还要有调用者鉴权、过期与防重放。身份或策略缺失时默认拒绝。

以客服 agent 为例具体走一遍。资产：客户订单数据、退款能力、模型的 API 密钥。参与者：已鉴权用户、模型（不可信的提议者）、工具输出与检索文档（不可信数据）、能在文档或商品评价里植入文本的攻击者。信任边界：网关 ↔ worker（已鉴权）、worker ↔ 模型（模型看得到数据，但什么都授权不了）、worker ↔ 工具（每个工具拿最小权限凭证，不是万能钥匙）。控制措施从边界推导出来：工具 allowlist、服务端校验每个参数、审批绑定（调用者、动作、对象、金额、过期时间）使截获的审批不能重放给另一笔退款、日志脱敏。完整模型见第 [16-security](../../lessons/16-security/README.md) 课；审批绑定见第 [29-approval](../../lessons/29-approval/README.md) 课；跨租户见第 [30-tenant-isolation](../../lessons/30-tenant-isolation/README.md) 课。

![威胁模型：资产、行为者与三条信任边界——网关到 worker、worker 到模型、worker 到工具。](../diagrams/mermaid/foundations-05-production-part-2-3.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["Assets: customer order data<br/>refund capability, model API key"] --> B["Actors: authenticated user<br/>model (untrusted proposer)<br/>tool outputs and documents (untrusted data)"]
    B --> C["Attacker plants text in a document<br/>or a product review"]
    C --> D["Trust boundaries"]
    D --> E["Gateway to worker: authenticated"]
    D --> F["Worker to model: model sees data<br/>but authorizes nothing"]
    D --> G["Worker to tools: scoped credential<br/>per tool, never a master key"]
    E --> H["Controls: allowlisted tools<br/>server-side argument validation<br/>approvals bound to actor, action,<br/>object, amount, expiry"]
    F --> H
    G --> H
```
</details>

*图 3：威胁模型：资产、行为者与三条信任边界——网关到 worker、worker 到模型、worker 到工具。*

## 常见故障模式

1. **p95 回归无人认领——“时延变差了，没人知道为什么。”**
   症状：p95 一周内从 2 秒涨到 6 秒，均值几乎不动。根因：某个慢依赖（重排、某个工具）变慢了，或重试放大了调用次数；均值把它藏起来了。发现：分阶段百分位仪表盘，而不只是全局均值；时延图上标注部署。修复：先把回归归因到某个 span 再改东西；给每个阶段设时延预算与告警；回滚导致问题的变更（第 [15-observability](../../lessons/15-observability/README.md)、[35-release-gates](../../lessons/35-release-gates/README.md) 课）。
2. **静默的评估漂移——评估说 88%，生产说 70%。**
   症状：评估一直绿灯，用户投诉却在涨。根因：评估集几个月没更新，真实流量已变（新产品、新说法），或索引变了没重跑评估。发现：对比评估任务分布与线上流量；每周对“生产采样”评估打分。修复：用近期匿名化流量刷新评估集，评估随提示/模型/数据版本化，用新鲜评估集做发布门禁（第 [13-harness](../../lessons/13-harness/README.md)、[14-evaluation](../../lessons/14-evaluation/README.md) 课）。
3. **Judge 模型偏差——judge 喜欢新提示，只因为它更长。**
   症状：回答变长后 judge 分数“提升”，人工评分却下降。根因：judge 奖励风格（长度、自信、格式）而非正确性；位置偏差偏爱先展示的答案。发现：与人工标注校准；交换答案顺序，检查结论翻转率是否低于约 5%；衡量分数与答案长度的相关性。修复：基于 rubric 的 judge——把主张抽出来逐条对照来源核查；人工校准集；配对呈现（第 [34-trace-evals](../../lessons/34-trace-evals/README.md) 课）。
4. **重试导致重复扣款——一次用户请求，两次退款。**
   症状：超时后出现重复副作用。根因：客户端重试了超时的请求，worker 把变更执行了两次；没有幂等键。发现：按用户意图分组审计日志，看重复变更；对账任务。修复：每个变更工具都带幂等键，执行前先持久化；用 outbox 模式让意图恰好记录一次（第 [28-outbox](../../lessons/28-outbox/README.md) 课）；对未知结果做对账，而不是盲目重试。
5. **经工具链绕过审批——“用户只批准了第一步，没批准第三步。”**
   症状：低风险的已批准动作（读订单）链向高风险动作（退款），没有第二次批准。根因：审批绑定在第一次工具调用上，而不是每个副作用上；模型自己拼出了调用链。发现：trace 评估检查每次变更是否各自有审批（第 [34-trace-evals](../../lessons/34-trace-evals/README.md) 课）；审计审批与已执行动作的对应关系。修复：每个不可逆动作单独审批，各自绑定（调用者、动作、对象、金额、过期时间）；绝不让一次审批覆盖整个计划（第 [29-approval](../../lessons/29-approval/README.md) 课）。
6. **错误预算失明——预算花完了还在发新功能。**
   症状：每月第二周 SLO 就被突破，反复如此。根因：没人看消耗速率； breach 期间部署照常。发现：消耗速率告警（例如 1 小时内 2 倍预算消耗触发 paging，6 小时内 1 倍触发工单）。修复：预算耗尽时冻结非必要部署；冻结期做可靠性工作；每月复核预算（第 [17-production](../../lessons/17-production/README.md) 课）。

## 练习

用合成流量测试容量、超时、熔断与队列；写一份威胁模型、SLO 和 runbook。比较候选与基线的质量-成本-延迟前沿。参考 https://sre.google/sre-book/table-of-contents/ 与 https://developers.openai.com/api/docs/guides/agent-evals 。

1. 用 20 个样本复现 p50/p95/p99 算例，再加 5 个 3,000 ms 的样本，报告均值、p50、p95 各自如何变化。
2. 服务收到 120 请求/秒，平均在系统内 0.5 秒。用 Little 定律求在途请求数，再按 70% 利用率确定 worker 数量。
3. 对 30 天 99.95% 的 SLO，计算允许的停机分钟数，以及 20 请求/秒下允许的失败请求数。
4. 你在 60 个任务上观测到 82% 成功率、另一组 60 个任务上 90%。用样本量算术解释为什么不能宣称有改进，并说明每组需要多少任务。
5. 为你自己的 agent 建一张每任务成本表：统计调用次数、token 数与每任务美元数，找出最大的成本驱动因素和一种削减方法。
6. 写一个重复操作测试：退款调用超时后重试，证明账本上恰好只有一笔退款。
7. 设计 judge 校准实验：50 个答案、人工标注、judge 标注。报告一致率并检查长度偏差。
8. 起草一份发布门禁：保留集任务成功率阈值、安全回归套件、p95 时延上限、错误预算条件——每项都带回滚触发条件。

参考 https://sre.google/sre-book/table-of-contents/ 与 https://developers.openai.com/api/docs/guides/agent-evals 。

---

← [上一部分：第 1 部分](05-production.zh-CN.md) · [基础导航](README.zh-CN.md)
