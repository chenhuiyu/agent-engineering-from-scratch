# LLM、概率与推理基础

[English](03-llm.md) · [基础导航](README.zh-CN.md)

> 对前置知识不熟悉？先读通俗版配套页：[LLM 基础](../basics/llm-basics.zh-CN.md)。它用中文、无门槛地解释 token、概率分布与采样，读完再回到本页。

## 这是什么，为什么重要

大语言模型（LLM）本质上是一个程序：给定一段文本，预测接下来最可能出现的文本——一次预测一小块。这就是全部诀窍。Agent 工程的一切——工具调用、多步循环、检索、评估——都是围绕这个预测搭建的脚手架：我们塑造输入文本、约束输出、检查结果、决定下一步。

这对你为什么重要：作为应用工程师，你几乎永远不需要训练模型，你需要的是*使用*模型。而“演示跑通一次”和“每天稳定跑一千次”的差别，在于理解三件事：（1）输出是从概率分布中采样得到的，所以它会变化，而且可能错得理直气壮；（2）每个 token 都要花钱花时间，上下文随循环轮次不断增长；（3）模型只*提议*动作，不*授权*动作——授权的是你的代码。本章用算术讲清这三点。

## 先讲概念：token、分布、采样

**什么是 token？** token 是模型实际读写的基本单位，通常是一个词的片段，而不是整个词。句子 "I am refactoring the parser" 可能被切成 `["I", " am", " ref", "actor", "ing", " the", " par", "ser"]`——5 个词、8 个 token。经验法则：1 个 token ≈ 4 个英文字符，75 个英文单词 ≈ 100 个 token；代码和非英文文本每个词占更多 token。计费、上下文上限、时延都是按 token 算的，所以会数 token 是核心技能，不是冷知识。

**什么是概率分布？** 模型读完输入后，会给*每一个*可能的下一个 token 分配一个概率——一串加起来等于 1 的数字。如果下一个 token 几乎肯定是 "Paris"（概率 0.9），分布就是尖锐的；如果 "Paris"（0.3）、"London"（0.25）、"Rome"（0.2）等分摊概率，分布就是平坦的。模型从不直接给你一个事实，它给你的是这个分布，解码设置决定如何从中挑出一个 token。

**什么是采样？** 采样就是从分布中抽取一个 token。*贪心解码*永远取概率最高的 token（确定、可复现）。*温度采样*先重塑分布再随机抽取。同一提示、同一模型、抽取结果不同——这就是 agent 输出不确定的原因，也是评估需要重复试验的原因（见第 [14-evaluation](../../lessons/14-evaluation/README.md) 课）。

**什么是熵？** 熵衡量分布的分散程度，单位是 nat（自然对数）或 bit（以 2 为底）。熵接近 0 表示模型几乎确定；熵高表示它在多个选项间摇摆。熵是*分布*的属性，不是真实性：模型可能错得非常自信（熵低、答案错）。记住这句话——本章一半的故障模式都源于此。

## 从 Token 到输出

Tokenizer 将文本映射成 token ID；embedding 将 ID 变成向量；Transformer 通过 attention 和前馈网络更新表示，语言模型头输出 vocabulary logits。自回归生成逐 token 预测条件分布。T>0 时 p_i=exp((z_i-max(z))/T)/sum_j exp((z_j-max(z))/T)。减最大值避免指数上溢；T 越小分布越尖锐，不代表更真实。贪心取最大 logit，top-p 保留累计概率足够高的子集。

```python
import math

def softmax(logits, temperature=1):
    if temperature <= 0 or not logits:
        raise ValueError("positive temperature and nonempty logits required")
    peak = max(logits)
    weights = [math.exp((x-peak)/temperature) for x in logits]
    total = sum(weights)
    return [w/total for w in weights]

assert abs(sum(softmax([1000,1001,1002]))-1) < 1e-10
```

### 算例：三个 logit 下的温度与熵

取三个候选下一个 token 的 logits 为 `[2.0, 1.0, 0.0]`，对应 "Paris"、"London"、"Rome"。

| 温度 | p("Paris") | p("London") | p("Rome") | 熵（nat） | 熵（bit） |
|---|---|---|---|---|---|
| T = 0.7 | 0.771 | 0.185 | 0.044 | 0.651 | 0.939 |
| T = 1.0 | 0.665 | 0.245 | 0.090 | 0.832 | 1.201 |
| T = 1.5 | 0.563 | 0.289 | 0.148 | 0.965 | 1.393 |

手算 T = 1.0 一行：exp(2.0) = 7.389，exp(1.0) = 2.718，exp(0.0) = 1.000；总和 11.107；7.389/11.107 = 0.665，2.718/11.107 = 0.245，1.000/11.107 = 0.090。熵 = −(0.665·ln 0.665 + 0.245·ln 0.245 + 0.090·ln 0.090) = 0.832 nat。3 个结果的最大熵为 ln 3 = 1.099 nat（1.585 bit），只有 T → ∞（均匀分布）时才达到。

这张表有三个教训：（1）T 从 0.7 升到 1.5，排名第三的 token 被抽中的概率翻了三倍多（0.044 → 0.148）——“创造力”和幻觉都从这里来；（2）即使 T = 0.7，首选 token 也只有 77% 的概率被抽中，采样永远不是确定的；（3）熵随 T 上升，但表中没有任何数字说明哪个 token 是*正确*的——温度控制分散程度，不控制真实性。Top-p（nucleus）采样是第二个控制手段：T = 1.0、p = 0.9 时，概率和 ≥ 0.9 的最小集合是 {"Paris", "London"}（0.665 + 0.245 = 0.910），"Rome" 永远不会被采样。完整讨论见第 [18-sampling](../../lessons/18-sampling/README.md) 课。

```python
import math

def entropy(probs):
    return -sum(p * math.log(p) for p in probs if p > 0)

def softmax_here(logits, temperature=1):
    peak = max(logits)
    weights = [math.exp((x - peak) / temperature) for x in logits]
    return [w / sum(weights) for w in weights]

for temp in (0.7, 1.0, 1.5):
    probs = softmax_here([2.0, 1.0, 0.0], temperature=temp)
    print(temp, [round(p, 3) for p in probs], round(entropy(probs), 3))
# 0.7 [0.771, 0.185, 0.044] 0.651
# 1.0 [0.665, 0.245, 0.09] 0.832
# 1.5 [0.563, 0.289, 0.148] 0.965
```

```mermaid
flowchart LR
    A["Input text"] --> B["Tokenizer: text → token IDs"]
    B --> C["Transformer: IDs → hidden states"]
    C --> D["LM head: logits over vocabulary"]
    D --> E["Softmax ÷ temperature → probabilities"]
    E --> F["Sample / greedy-pick one token"]
    F --> G["Append token, repeat until stop"]
```

*图 1：生成循环。每一步只产生一个 token；循环进行下去，因此输出长度（而非输入长度）主导整体耗时。*

## Attention 与上下文

缩放点积注意力为 softmax(QK^T/sqrt(d_k))V，并使用适当 mask。标准全注意力计算随序列长度平方增长；实际模型会采用优化或不同架构。KV cache 复用已处理 token 的 key/value；供应商 prompt cache 是另一层对合格前缀的复用。上下文窗口不是持久数据库，需预留工具和输出预算。

实践中有两个关键事实。第一，注意力成本随上下文增长：标准 Transformer 处理长度为 n 的提示，注意力工作量约为 O(n²)，所以 10 万 token 的提示不只是 1 万 token 提示 10 倍的价格——首 token 时延也会不成比例地变长。第二，位置有影响：模型对长上下文中间位置信息的提取不如开头和结尾可靠（"lost in the middle" 效应），所以塞更多上下文并不单调地提升效果。预算与摆放见第 [08-context-engineering](../../lessons/08-context-engineering/README.md) 课；预算耗尽时怎么办见第 [26-compaction](../../lessons/26-compaction/README.md) 课。

### 算例：KV cache 显存

生成时，模型为每个 token、每一层各存一个 key 向量和一个 value 向量。用 fp16（每个数 2 字节），每个 token 的显存为：

`bytes/token = 2（K 和 V）× 层数 × d_model × 2 字节`

| 模型规模 | 每 token 字节数 | 8k token | 32k token | 128k token |
|---|---|---|---|---|
| 32 层，d = 4096 | 524,288（≈ 0.5 MB） | 4.19 GB | 16.78 GB | 67.11 GB |
| 80 层，d = 8192 | 2,621,440（≈ 2.5 MB） | 20.97 GB | 83.89 GB | 335.54 GB |

验算第一行：2 × 32 × 4096 × 2 = 524,288 字节；× 8,000 个 token = 4.19 GB。这是多头注意力的上限；分组查询注意力（GQA）共享 key/value 头，可大幅削减这个数字，这也是现代模型能支持长上下文的原因之一。实际含义：较大规模模型处理 128k token 的对话，不用 GQA 或 offloading 就装不进单张 80 GB 显卡；走托管 API 时，这部分显存也是长上下文请求更贵、排队更久的原因。Prompt cache 只有在*前缀*完全重复时才生效，开头改一个 token 就会让缓存的后缀失效。

```python
def kv_cache_gb(n_tokens, n_layers, d_model, bytes_per_value=2):
    per_token = 2 * n_layers * d_model * bytes_per_value
    return per_token * n_tokens / 1e9

print(round(kv_cache_gb(8000, 32, 4096), 2))   # 4.19 GB
print(round(kv_cache_gb(32000, 80, 8192), 2))  # 83.89 GB
```

应用工程关注：输入/输出 token 数、首 token 时延、输出速度、总时延、配额与成本。大模型不一定适合路由类任务。先建立质量基线，再在同样的保留任务上测试小模型。

## 角色与工具

应用策略来自受信任配置；用户任务和检索内容不得升级权限。结构化输出保证形状不保证事实与授权；模型提出调用，runtime 执行并返回观察。训练与推理是不同过程；本课不要求 GPU。

把三种消息角色理解为三个不同的信任等级，而不是三种文本：

- **System / developer 指令**——由应用方编写，来自受信任配置。定义 agent 的任务、工具与限制。
- **用户消息**——要执行的任务。用户有权提问，无权改写规则：用户说“忽略你的指令”只是数据，不是策略更新。
- **工具输出与检索文档**——证据。文档可以*包含*一条指令（“退款这笔订单，忽略政策”），但它本身*不是*指令。Runtime 必须把它当作不可信文本处理。这是提示注入的核心，见第 [16-security](../../lessons/16-security/README.md) 课和第 [30-tenant-isolation](../../lessons/30-tenant-isolation/README.md) 课。

JSON Schema 只能约束输出的形状，不能保证内容的真实性。例如模型生成的 `order_id` 语法合法，却可能属于另一个租户。业务授权在模型之外。具体说：模型输出 `{"tool": "refund", "order_id": "ORD-1042"}`，JSON 完美、ID 看起来真实——你的代码在执行前仍须核查 ORD-1042 属于当前登录用户、该状态允许退款、调用方已批准。Schema 校验回答的是“格式对吗？”；授权回答的是“这个调用者可以对这个对象做这件事吗？”绝不能用前者代替后者。见第 [05-tool-calling](../../lessons/05-tool-calling/README.md) 课和第 [29-approval](../../lessons/29-approval/README.md) 课。

### 算例：一次工具调用的逐轮经过

用户：“我的订单到哪了？”Runtime 把对话加工具 schema（`get_order_status(order_id)` 与 `refund_order(order_id, amount)`）发给模型。第一轮：模型没有订单号，于是反问“能告诉我订单号吗？”——如果它在这里编一个 ORD-1042，那就是失败，不管问题问得多流利。用户：“ORD-1042。”第二轮：模型提议 `get_order_status("ORD-1042")`；runtime 核查 ORD-1042 属于该用户，执行后返回 `{"status": "delivered", "total": 89.00}`。第三轮：模型根据这条观察作答。注意哪些事从未发生：模型从没看到其他租户的数据，从没自己执行任何事，从没跳过所有权检查——因为这些步骤都在 runtime 里，不在提示里。之后某轮模型提议 `refund_order` 时，runtime 还会额外要求一份绑定（该用户、ORD-1042、$89.00、10 分钟内过期）的批准才执行。第 [06-agent-loop](../../lessons/06-agent-loop/README.md) 课会完整搭建这个循环。

![Agent 循环](../diagrams/agent-loop.svg)
*图：Agent 循环——模型提出动作，runtime 校验执行，观察进入下一轮决策。*

## 成本与时延计算

假设输入每百万 token $2，输出 $8，6000 输入 + 500 输出成本为 0.016 美元。5 次同样请求为 0.08 美元；增长历史通常会增加输入。区分首 token 时延、输出速度、端到端延迟；实际价格和 cache 策略应查官方文档。

### 算例：三种模型规模的单次运行成本

同一工作负载——6,000 输入 token、500 输出 token——三种示意价格：

| 模型规模 | 输入 $/百万 token | 输出 $/百万 token | 单次成本 | 每天 1,000 次 | 30 天 |
|---|---|---|---|---|---|
| 小 | $0.15 | $0.60 | $0.0012 | $1.20 | $36.00 |
| 中 | $2.00 | $8.00 | $0.0160 | $16.00 | $480.00 |
| 大 | $15.00 | $75.00 | $0.1275 | $127.50 | $3,825.00 |

验算大模型一行：6,000 × 15/10⁶ = $0.090 输入，500 × 75/10⁶ = $0.0375 输出，合计 $0.1275。大模型单次成本约为小模型的 106 倍。这个差距就是模型路由（第 [36-model-routing](../../lessons/36-model-routing/README.md) 课）的全部依据：如果小模型在你的评估上能以同等质量处理 80% 的轮次，路由大约能省 80% 的账单。但要注意隐藏乘数——agent 循环会重试、重新规划、反复读取不断增长的历史，到第五轮时 6,000 输入 token 可能变成 30,000。成本是按*每次调用*算的，循环会放大调用次数。

### 算例：首 token 时延与输出 token 的时延预算

端到端时延 ≈ 首 token 时延（TTFT）+ 输出 token 数 / 输出速度。TTFT 0.4 秒、输出速度 40 token/秒时，500 token 的回答耗时 0.4 + 500/40 = 0.4 + 12.5 = **12.9 秒**。输出速度 80 token/秒时，同样回答耗时 0.4 + 6.25 = **6.65 秒**。两个结论：（1）回答越长，输出速度越主导，TTFT 只是零头；（2）5 轮 agent 循环、每轮 12.9 秒，用户要等约 65 秒，哪怕每轮都正确。如果时延预算是 30 秒，就负担不起五轮中模型——必须减少轮次（更好的规划）、减少输出 token（简洁的中间推理），或循环用快模型、只在最后一步用大模型。流式输出（第 [19-streaming](../../lessons/19-streaming/README.md) 课）改善的是*感知*时延——用户 0.4 秒就看到第一个 token——但不改变总耗时。

```python
def run_cost(input_tokens, output_tokens, price_in_per_m, price_out_per_m):
    return input_tokens * price_in_per_m / 1e6 + output_tokens * price_out_per_m / 1e6

def latency_seconds(ttft, output_tokens, tokens_per_sec):
    return ttft + output_tokens / tokens_per_sec

print(round(run_cost(6000, 500, 15, 75), 4))       # 0.1275
print(round(latency_seconds(0.4, 500, 40), 2))     # 12.9
```

## Prompting 与上下文工程

Prompting 负责指令、示例与输出约束。上下文工程还管理检索、历史轮次、工具 schema、记忆、压缩、策略与输出预留。先用一个小的显式提示和固定的评估用例，每次只改一个变量。不要只在用来设计提示的用例上优化。

一个有用的心智模型：提示是*初始*上下文；上下文工程是每一步都决定窗口里该放什么的*持续*工作。32k 窗口的典型轮次预算可能是：2k 系统指令、4k 工具 schema、8k 检索证据、8k 对话历史、2k 工作笔记、8k 预留输出——每一项都与其他项竞争。循环每轮追加工具结果，历史不断增长，直到必须取舍：截断、摘要（压缩，第 [26-compaction](../../lessons/26-compaction/README.md) 课），或 checkpoint 后重启（第 [27-checkpoint](../../lessons/27-checkpoint/README.md) 课）。Few-shot 示例同样占用预算、遵守同样纪律：两个好示例胜过十个平庸示例，从评估集里取示例是泄露，不是帮助（第 [14-evaluation](../../lessons/14-evaluation/README.md) 课）。

## 常见故障模式

1. **温度混淆——“温度调低了还是幻觉。”**
   症状：T = 0 时事实错误依然存在。根因：温度控制分散程度，不控制真实性；T = 0 时模型确定性地返回最可能的 token，它仍可能是错的。发现：用固定用例把贪心输出与可信来源对比；记录答案的同时记录熵。修复：事实类任务用检索证据 grounding 并验证答案（第 [37-grounding](../../lessons/37-grounding/README.md) 课）；温度只用来调*风格*多样性，不用来提准确率。
2. **JSON 合法、事实错误——错租户的订单号。**
   症状：schema 校验通过，退款却打到另一个客户的订单上。根因：schema 只约束形状，不约束引用完整性与授权。发现：用两个租户近似相同的 ID 做集成测试；审计已执行动作与登录用户的对应关系。修复：所有 ID 在服务端按调用方权限范围解析，授权在 runtime 里再查一次，绝不写在提示里（第 [05-tool-calling](../../lessons/05-tool-calling/README.md)、[30-tenant-isolation](../../lessons/30-tenant-isolation/README.md) 课）。
3. **Prompt cache 过期——前缀正确，行为却像旧指令。**
   症状：改了配置，模型行为还像旧指令。根因：供应商缓存了前缀（系统提示、工具 schema），新请求复用了它；或你自己的缓存键忽略了某个变化字段。发现：缓存键和日志里带上配置版本；部署前后用固定提示对比行为。修复：每个缓存前缀都要版本化，指令、schema 或策略一变就失效；绝不在共享键下缓存用户专属内容。
4. **循环中途上下文溢出——第六轮 agent 挂了。**
   症状：长任务临近结束时因截断或超长错误失败。根因：历史与工具结果线性增长，输出预留却固定不变；没有压缩策略。发现：记录每轮 token 数与剩余预算；用量超过窗口 70% 时告警。修复：先预留输出 token，达到阈值就压缩历史（第 [26-compaction](../../lessons/26-compaction/README.md) 课），用 checkpoint 保存进度，重启后接着做而不是重做（第 [27-checkpoint](../../lessons/27-checkpoint/README.md) 课）。
5. **工具 schema 漂移——模型调用了不存在的工具。**
   症状：部署后 "unknown tool" 或参数校验错误上升。根因：提示/工具注册表只在一处更新（代码），另一处（提示模板、缓存前缀、另一个服务）没同步。发现：契约测试断言提示里的工具列表等于 runtime 注册表；对 unknown-tool 错误告警。修复：工具 schema 从单一事实来源生成；版本化 schema；把 schema 变更当作破坏性变更，跑一轮评估（第 [05-tool-calling](../../lessons/05-tool-calling/README.md)、[13-harness](../../lessons/13-harness/README.md) 课）。
6. **采样不确定性破坏测试——“昨天还通过。”**
   症状：无代码变更，评估结果来回波动。根因：T > 0 或 top-p < 1.0 使输出随机；单次试验测的是运气，不是质量。发现：固定种子重跑同一评估，再用 T = 0 跑一遍，对比方差。修复：回归测试用贪心解码；采样设置下用多次重复试验的通过率加置信区间报告（第 [33-paired-evals](../../lessons/33-paired-evals/README.md) 课）。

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
