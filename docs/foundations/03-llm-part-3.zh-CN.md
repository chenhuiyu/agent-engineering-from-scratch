# LLM、概率与推理基础（第 3 部分，共 3 部分）

[English](03-llm-part-3.md)

第 3 部分，共 3 部分。[← 第 2 部分](03-llm-part-2.zh-CN.md) · [基础导航](README.zh-CN.md)

## Prompting 与上下文工程

Prompting 负责指令、示例与输出约束。上下文工程还管理检索、历史轮次、工具 schema、记忆、压缩、策略与输出预留。先用一个小的显式提示和固定的评估用例，每次只改一个变量。不要只在用来设计提示的用例上优化。

一个有用的心智模型：提示是*初始*上下文；上下文工程是每一步都决定窗口里该放什么的*持续*工作。32k 窗口的典型轮次预算可能是：2k 系统指令、4k 工具 schema、8k 检索证据、8k 对话历史、2k 工作笔记、8k 预留输出——每一项都与其他项竞争。循环每轮追加工具结果，历史不断增长，直到必须取舍：截断、摘要（压缩，第 [26-compaction](../../lessons/26-compaction/README.md) 课），或 checkpoint 后重启（第 [27-checkpoint](../../lessons/27-checkpoint/README.md) 课）。Few-shot 示例同样占用预算、遵守同样纪律：两个好示例胜过十个平庸示例，从评估集里取示例是泄露，不是帮助（第 [14-evaluation](../../lessons/14-evaluation/README.md) 课）。

![一轮的 32k 预算：2k 系统指令、4k schema、8k 检索证据、8k 对话历史、2k 工作笔记、8k 预留输出。](../diagrams/mermaid/foundations-03-llm-part-3-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["32k context window<br/>one turn's budget"] --> B["System instructions: 2k"]
    A --> C["Tool schemas: 4k"]
    A --> D["Retrieved evidence: 8k"]
    A --> E["Conversation history: 8k"]
    A --> F["Working notes: 2k"]
    A --> G["Reserved for output: 8k"]
    E --> H["Every item competes<br/>with every other"]
    G --> H
    H --> I["History grows each turn:<br/>truncate, summarize,<br/>or checkpoint and restart"]
```
</details>

*图 1：一轮的 32k 预算：2k 系统指令、4k schema、8k 检索证据、8k 对话历史、2k 工作笔记、8k 预留输出。*

## 常见故障模式

1. **温度混淆——“温度调低了还是幻觉。”**
   症状：T = 0 时事实错误依然存在。根因：温度控制分散程度，不控制真实性；T = 0 时模型确定性地返回最可能的 token，它仍可能是错的。发现：用固定用例把贪心输出与可信来源对比；记录答案的同时记录熵。修复：事实类任务用检索证据 grounding 并验证答案（第 [37-grounding](../../lessons/37-grounding/README.md) 课）；温度只用来调*风格*多样性，不用来提准确率。
2. **JSON 合法、事实错误——错租户的订单号。**
   症状：schema 校验通过，退款却打到另一个客户的订单上。根因：schema 只约束形状，不约束引用完整性与授权。发现：用两个租户近似相同的 ID 做集成测试；审计已执行动作与登录用户的对应关系。修复：所有 ID 在服务端按调用方权限范围解析，授权在 runtime 里再查一次，绝不写在提示里（第 [05-tool-calling](../../lessons/05-tool-calling/README.md)、[30-tenant-isolation](../../lessons/30-tenant-isolation/README.md) 课）。
3. **Prompt cache 过期——前缀正确，行为却像旧指令。**
   症状：改了配置，模型行为还像旧指令。根因：供应商缓存了前缀（系统提示、工具 schema），新请求复用了它；或你自己的缓存键忽略了某个变化字段。发现：缓存键和日志里带上配置版本；部署前后用固定提示对比行为。修复：每个缓存前缀都要版本化，指令、schema 或策略一变就失效；绝不在共享键下缓存用户专属内容。
4. **循环中途上下文溢出——第六轮 agent 挂了。**
   症状：长任务临近结束时因截断或超长错误失败。根因：历史与工具结果线性增长，输出预留却固定不变；没有压缩策略。发现：记录每轮 token 数与剩余预算；用量超过窗口 70% 时告警。修复：先预留输出 token，达到阈值就压缩历史（第 [26-compaction](../../lessons/26-compaction/README.md) 课），用 checkpoint 保存进度，重启后接着做而不是重做（第 [27-checkpoint](../../lessons/27-checkpoint/README.md) 课）。
![循环中途上下文溢出：历史在增长，输出预留固定不变；用到 70% 就压缩并 checkpoint。](../diagrams/mermaid/foundations-03-llm-part-3-2.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["Each turn appends a tool result<br/>history grows linearly"] --> B["Output reservation stays fixed"]
    B --> C["Usage crosses 70% of the window<br/>alert and compact"]
    C --> D["Compact: summarize history<br/>checkpoint progress"]
    D --> E["Restart resumes from the checkpoint<br/>instead of redoing work"]
    A --> F["No compaction policy:<br/>the agent dies on turn six<br/>truncation or context-length error"]
```
</details>

*图 2：循环中途上下文溢出：历史在增长，输出预留固定不变；用到 70% 就压缩并 checkpoint。*

5. **工具 schema 漂移——模型调用了不存在的工具。**
   症状：部署后 "unknown tool" 或参数校验错误上升。根因：提示/工具注册表只在一处更新（代码），另一处（提示模板、缓存前缀、另一个服务）没同步。发现：契约测试断言提示里的工具列表等于 runtime 注册表；对 unknown-tool 错误告警。修复：工具 schema 从单一事实来源生成；版本化 schema；把 schema 变更当作破坏性变更，跑一轮评估（第 [05-tool-calling](../../lessons/05-tool-calling/README.md)、[13-harness](../../lessons/13-harness/README.md) 课）。
6. **采样不确定性破坏测试——“昨天还通过。”**
   症状：无代码变更，评估结果来回波动。根因：T > 0 或 top-p < 1.0 使输出随机；单次试验测的是运气，不是质量。发现：固定种子重跑同一评估，再用 T = 0 跑一遍，对比方差。修复：回归测试用贪心解码；采样设置下用多次重复试验的通过率加置信区间报告（第 [33-paired-evals](../../lessons/33-paired-evals/README.md) 课）。

![六种 LLM 故障模式，共同点：修复在 runtime 里，不在提示里。](../diagrams/mermaid/foundations-03-llm-part-3-3.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["Six LLM failure modes"] --> B["Temperature confusion:<br/>T = 0 still hallucinates"]
    A --> C["JSON valid, factually wrong:<br/>wrong tenant's order ID"]
    A --> D["Prompt-cache staleness:<br/>old instructions still apply"]
    A --> E["Context overflow mid-loop:<br/>dies on turn six"]
    A --> F["Tool-schema drift:<br/>model calls a tool that<br/>no longer exists"]
    A --> G["Sampling non-determinism:<br/>evals flap with no code change"]
    B --> H["Common thread: the fix lives<br/>in the runtime, not in the prompt"]
    C --> H
    D --> H
    E --> H
    F --> H
    G --> H
```
</details>

*图 3：六种 LLM 故障模式，共同点：修复在 runtime 里，不在提示里。*

## 练习与资料

1. 实现稳定 softmax，比较温度与熵；把分类结构合法率、语义准确率与校准误差分开。
2. 构建 JSON 输出解析器，把校验与授权分开。
3. 用假设用量计算三次模型调用的单次成本；比较串行与并行时延。
4. 画出模型、工具与 runtime 的消息流。
5. 用 logits `[2.0, 1.0, 0.0]` 复现上文的温度/熵表，再加一行 T = 0.3；用一句话解释熵为什么随 T 下降而下降。
6. 计算 32 层、d = 4096 的模型处理 16k token 对话的 KV cache 显存；再假设 GQA 让 KV 头减半，重算一次；说明你的答案依赖哪个假设。
7. 写一个预算函数：给定上下文窗口和每轮增长率，预测循环在哪一轮溢出；再加 70% 触发的压缩，展示新的溢出轮次（或永不溢出）。
8. 设计双租户测试：两个用户各有一个近似相同的订单号。证明 schema 校验对两者都通过，只有服务端权限范围检查能拦住跨租户调用。

参考 https://stanford-cs336.github.io/spring2025/ 与 https://developers.google.com/machine-learning/crash-course/ 。

---

← [上一部分：第 2 部分](03-llm-part-2.zh-CN.md) · [基础导航](README.zh-CN.md)
