# LLM 基础：token、概率与采样

[English](llm-basics.md) · [回到完整章节](../foundations/03-llm.zh-CN.md)

本页是 [LLM 基础章节](../foundations/03-llm.zh-CN.md) 的入门页。不假设任何背景。每个概念给一段通俗解释加一个小例子。

## 什么是大语言模型？

一个读文本、逐块预测下一段文本的程序。你给它 "The capital of France is"，它预测 " Paris"；再读 "The capital of France is Paris"，预测下一块，如此继续。它不是在数据库里查事实，而是按训练学到的模式预测。这就是它能流利地说错话的原因。
![语言模型怎么写字：预测一个 token，追加，再重复](../diagrams/mermaid/basics-llm-basics-1.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart LR
    A["Text in<br/>The capital of France is"] --> B["Split into tokens"]
    B --> C["Model predicts<br/>the next token"]
    C --> D["Pick one token<br/>Paris"]
    D --> E["Append it<br/>and repeat"]
    E --> B
```
</details>


## 什么是 token？

模型读写的基本单位，通常是一个词的片段，而不是整个词。

- "Hello world" 是 2 个 token：`["Hello", " world"]`。
- "I am refactoring the parser" 约 8 个 token：`["I", " am", " ref", "actor", "ing", " the", " par", "ser"]`。
- 经验法则：1 个 token ≈ 4 个英文字符，75 个英文单词 ≈ 100 个 token。

为什么重要：计费、上下文上限、速度都是按 token 算的。6,000 token 的提示在同样单价下大约是 500 token 提示的 12 倍价格。

## 什么是概率分布？

模型读完输入后，给每一个可能的下一个 token 分配一个概率，所有数字加起来等于 1。

例子：输入 "The capital of France is" 之后，模型可能给 " Paris" 0.90、" Lyon" 0.05、" Marseille" 0.03、其余所有加起来 0.02。这串数字*就是*模型的输出。解码设置决定如何从中挑出一个 token。分布说的是什么*可能*，不是什么*真实*——模型可能给错误答案 0.95 的概率。

## 什么是 logit？

概率背后的原始分数，在 softmax 之前。logit 越高，概率越高。logit 可以是任意实数，甚至负数；softmax 把它们变成加起来等于 1 的概率。你很少直接用到 logit——但温度作用在 logit 上，所以理解它有助于理解温度。

## 什么是温度？

一个在采样前把分布变尖锐或变平坦的旋钮。

- 温度 0（贪心）：永远取概率最高的 token。确定、可复现。
- 温度 1：按原分布采样。
- 温度高于 1：拉平分布；不太可能的 token 更容易被抽中。多样性更高，错误也更多。

小例子，logits `[2.0, 1.0, 0.0]`：T = 0.7 时首选 token 概率为 0.771；T = 1.5 时降到 0.563，而第三个 token 从 0.044 升到 0.148。温度控制分散程度，不控制正确性。

## 什么是熵？

衡量分布分散程度的数字。熵低表示模型几乎确定（例如概率 `[0.97, 0.02, 0.01]`）；熵高表示它在多个选项间摇摆（例如 `[0.34, 0.33, 0.33]`）。熵的单位是 nat 或 bit。警告：熵低不代表正确。错得自信的答案熵也很低。

## 什么是 top-p（nucleus）采样？

第二个控制手段：只保留概率和至少达到 p 的最小 token 集合，再在集合内采样。概率为 `[0.665, 0.245, 0.090]`、p = 0.9 时，保留前两个 token（0.665 + 0.245 = 0.910），第三个永远不会被采样。Top-p 切掉高温下才会被触及的长尾低概率 token。
![从概率分布到一个被采样的 token：先温度，再 top-p](../diagrams/mermaid/basics-llm-basics-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart LR
    A["Distribution<br/>Paris 0.90, Lyon 0.05<br/>Marseille 0.03"] --> B["Temperature<br/>sharpens or flattens"]
    B --> C["Top-p 0.9<br/>keep 0.665 + 0.245"]
    C --> D["Sample<br/>one token"]
```
</details>


## 什么是上下文窗口？

模型一次请求能处理的最大 token 数——输入加输出合计。32,000 token 的窗口装了 30,000 token 的对话，就只剩 2,000 token 给答案。窗口是工作记忆，不是存储：对话结束，它就消失了，除非你的代码把它存到了别处。

## 什么是 KV cache？

生成时，模型把已处理 token 的中间结果（key 与 value）存起来，每个新 token 不必重新计算。32 层模型每个 token 约 0.5 MB——8,000 token 的对话约需 4 GB 缓存。这就是长上下文在显存上也很贵的原因，不只是花钱多。

## 什么是工具调用？

模型不执行动作，它以结构化格式*提议*一个动作，例如 `{"tool": "refund", "order_id": "ORD-1042"}`。你的代码校验提议、检查授权、执行它，再把结果以文本形式返回给模型读取。提议错了——工具错、ID 错、租户错——你的代码必须拦住，因为模型拦不住。

## 什么是幻觉？

自信、流利、但错误或无依据的输出：编造的引用、捏造的订单号、听起来合理但错误的事实。发生的原因是模型预测的是可能的文本，而不是验证过的文本。修复方法是 grounding——给模型可引用的证据、并对照证据核查答案——而不是调低温度。
![修复幻觉：调低温度没用，grounding 才有用](../diagrams/mermaid/basics-llm-basics-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TB
    subgraph Wrong["Wrong fix for hallucination"]
        W["Turn temperature down<br/>still predicts, still wrong"]
    end
    subgraph Right["Right fix"]
        R["Ground it: give evidence<br/>and check the answer"]
    end
```
</details>


## 下一步

读 [LLM 基础章节](../foundations/03-llm.zh-CN.md)，看温度/熵算例、KV cache 数学、成本表与故障模式。再练第 [04-llm-foundations](../../lessons/04-llm-foundations/README.md) 课和第 [18-sampling](../../lessons/18-sampling/README.md) 课。
