# LLM、概率与推理基础

[English](03-llm.md) · [基础导航](README.zh-CN.md)

## 本讲义分篇

- [第 1 部分：这是什么，为什么重要; 先讲概念：token、分布、采样; 从 Token 到输出](03-llm.zh-CN.md)
- [第 2 部分：Attention 与上下文; 角色与工具; 成本与时延计算](03-llm-part-2.zh-CN.md)
- [第 3 部分：Prompting 与上下文工程; 常见故障模式; 练习与资料](03-llm-part-3.zh-CN.md)

> 对前置知识不熟悉？先读通俗版配套页：[LLM 基础](../basics/llm-basics.zh-CN.md)。它用中文、无门槛地解释 token、概率分布与采样，读完再回到本页。

## 这是什么，为什么重要

大语言模型（LLM）本质上是一个程序：给定一段文本，预测接下来最可能出现的文本——一次预测一小块。这就是全部诀窍。Agent 工程的一切——工具调用、多步循环、检索、评估——都是围绕这个预测搭建的脚手架：我们塑造输入文本、约束输出、检查结果、决定下一步。

这对你为什么重要：作为应用工程师，你几乎永远不需要训练模型，你需要的是*使用*模型。而“演示跑通一次”和“每天稳定跑一千次”的差别，在于理解三件事：（1）输出是从概率分布中采样得到的，所以它会变化，而且可能错得理直气壮；（2）每个 token 都要花钱花时间，上下文随循环轮次不断增长；（3）模型只*提议*动作，不*授权*动作——授权的是你的代码。本章用算术讲清这三点。

## 先讲概念：token、分布、采样

**什么是 token？** token 是模型实际读写的基本单位，通常是一个词的片段，而不是整个词。句子 "I am refactoring the parser" 可能被切成 `["I", " am", " ref", "actor", "ing", " the", " par", "ser"]`——5 个词、8 个 token。经验法则：1 个 token ≈ 4 个英文字符，75 个英文单词 ≈ 100 个 token；代码和非英文文本每个词占更多 token。计费、上下文上限、时延都是按 token 算的，所以会数 token 是核心技能，不是冷知识。

**什么是概率分布？** 模型读完输入后，会给*每一个*可能的下一个 token 分配一个概率——一串加起来等于 1 的数字。如果下一个 token 几乎肯定是 "Paris"（概率 0.9），分布就是尖锐的；如果 "Paris"（0.3）、"London"（0.25）、"Rome"（0.2）等分摊概率，分布就是平坦的。模型从不直接给你一个事实，它给你的是这个分布，解码设置决定如何从中挑出一个 token。

**什么是采样？** 采样就是从分布中抽取一个 token。*贪心解码*永远取概率最高的 token（确定、可复现）。*温度采样*先重塑分布再随机抽取。同一提示、同一模型、抽取结果不同——这就是 agent 输出不确定的原因，也是评估需要重复试验的原因（见第 [14-evaluation](../../lessons/14-evaluation/README.md) 课）。

**什么是熵？** 熵衡量分布的分散程度，单位是 nat（自然对数）或 bit（以 2 为底）。熵接近 0 表示模型几乎确定；熵高表示它在多个选项间摇摆。熵是*分布*的属性，不是真实性：模型可能错得非常自信（熵低、答案错）。记住这句话——本章一半的故障模式都源于此。

![贪心与温度采样：低熵只说明模型确定，不说明它正确。](../diagrams/mermaid/foundations-03-llm-3.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["The model hands you a distribution<br/>probabilities sum to 1"] --> B{"How is one token picked?"}
    B -- Greedy --> C["Always the top token<br/>deterministic, repeatable"]
    B -- "Temperature sampling" --> D["Reshape the distribution,<br/>then draw at random<br/>same prompt, different outputs"]
    C --> E["Low entropy, near 0:<br/>the model is effectively certain"]
    D --> F["High entropy:<br/>the model is guessing<br/>among many options"]
    E --> G["Confidently wrong is possible:<br/>low entropy, wrong answer<br/>entropy measures spread, not truth"]
    F --> G
```
</details>

*图 3：贪心与温度采样：低熵只说明模型确定，不说明它正确。*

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

![logits [2.0, 1.0, 0.0] 上的温度：T = 0.7/1.0/1.5 时 p(Paris) 为 0.771/0.665/0.563，熵为 0.651/0.832/0.965 nats。](../diagrams/mermaid/foundations-03-llm-2.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["Logits 2.0, 1.0, 0.0<br/>Paris, London, Rome"] --> B["T = 0.7<br/>Paris 0.771, London 0.185, Rome 0.044<br/>entropy 0.651 nats"]
    A --> C["T = 1.0<br/>Paris 0.665, London 0.245, Rome 0.090<br/>entropy 0.832 nats"]
    A --> D["T = 1.5<br/>Paris 0.563, London 0.289, Rome 0.148<br/>entropy 0.965 nats"]
    B --> E["T 0.7 to 1.5 triples the<br/>third-ranked token: 0.044 to 0.148"]
    C --> F["Top-p = 0.9 at T = 1.0:<br/>Paris + London = 0.910<br/>Rome is never sampled"]
    E --> G["Temperature controls spread,<br/>not truth"]
    F --> G
```
</details>

*图 2：logits [2.0, 1.0, 0.0] 上的温度：T = 0.7/1.0/1.5 时 p(Paris) 为 0.771/0.665/0.563，熵为 0.651/0.832/0.965 nats。*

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

![生成循环。每一步只产生一个 token；循环进行下去，因此输出长度（而非输入长度）主导整体耗时。](../diagrams/mermaid/foundations-03-llm.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart LR
    A["Input text"] --> B["Tokenizer: text → token IDs"]
    B --> C["Transformer: IDs → hidden states"]
    C --> D["LM head: logits over vocabulary"]
    D --> E["Softmax ÷ temperature → probabilities"]
    E --> F["Sample / greedy-pick one token"]
    F --> G["Append token, repeat until stop"]
```
</details>

*图 1：生成循环。每一步只产生一个 token；循环进行下去，因此输出长度（而非输入长度）主导整体耗时。*

---

[基础导航](README.zh-CN.md) · [下一部分：第 2 部分](03-llm-part-2.zh-CN.md) →
