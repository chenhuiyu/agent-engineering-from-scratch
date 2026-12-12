# 04. LLM、Token 与结构化输出

[English](README.md) · [课程首页](../../README.zh-CN.md) · [上一课](../03-async-resilience/README.zh-CN.md) · [下一课](../05-tool-calling/README.zh-CN.md)

**基础篇 · 建议 120–150 分钟 · Python 3.11+**

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/04-llm-foundations/notebook.ipynb)

> 语言模型为什么会生成文字？为什么能生成 JSON，却仍不能替代代码里的业务判断？

| 学习目标 | 本课产出 |
|---|---|
| Token 与自回归生成 | 手算一个序列的概率 |
| Logits、Softmax 与 Temperature | 实现最小概率计算器 |
| Context window 与消息角色 | 设计一次模型调用的预算 |
| 结构化输出、语义与权限 | 实现可验证的意图解析器 |

**快速导航：** [Token](#tokens) · [概率](#probability) · [采样](#sampling) · [上下文](#context) · [结构化输出](#structured) · [实现](#implementation) · [习题](#practice)

---

<a name="tokens"></a>
## 1. 模型为什么不是一个知识数据库？

设你输入「今天的天气」，模型可能接着生成「很好」。它不是在数据库里寻找固定答案，而是在根据已有输入估计下一个 Token 的概率分布。

### 1.1 Token 是什么？

Token 是分词器使用的离散单位。它可能对应一个单词、词的一部分、多个字符或字节序列。不同分词器可能以不同方式编码同一句话。

一个简化示意：

```text
text:  "unbelievable!"
tokens: ["un", "believ", "able", "!"]
```

这只是解释 Token 的示意，不是某一真实模型分词器的输出。

模型通常把 Token 映射成整数 ID，再通过 Embedding 查找得到向量。模型内部处理的是这些向量，而不是直接操作 Python 字符串。

### 1.2 为什么不能用字符数直接计算模型成本？

同样字符长度的中文、代码、英文可能产生不同 Token 数。真实预算应使用对应模型的分词器以及最终序列化格式。

| 概念 | 含义 |
|---|---|
| Vocabulary | 分词器的离散 Token 集合 |
| Token ID | 词表中的编号 |
| Embedding | Token ID 对应的向量表示 |
| Context | 当前调用可访问的输入与生成前缀 |

<a name="probability"></a>
## 2. 从一个 Token 到完整序列

### 2.1 自回归分解

假设输入 x、答案 y 由 T 个 Token 组成。一个自回归模型的生成概率可写为：

$$P(y\mid x)=\prod_{t=1}^{T}P(y_t\mid x,y_{<t})$$

意思是：先根据输入生成第一个 Token，然后把它追加到前缀，再生成下一个。

### 2.2 手算序列概率

一个玩具模型依次生成三个 Token，对应条件概率为 0.8、0.5、0.25。

$$P(y\mid x)=0.8\times0.5\times0.25=0.1$$

| 生成位置 | 条件概率 | 累计概率 |
|---:|---:|---:|
| 1 | .8 | .8 |
| 2 | .5 | .4 |
| 3 | .25 | .1 |

长序列的概率乘积可能非常小。为了避免浮点下溢，通常使用 Log Probability，把乘法变成加法：

$$\log P(y\mid x)=\sum_t\log P(y_t\mid x,y_{<t})$$

序列概率不是答案真实正确的概率。模型可能为流畅但错误的回答分配高概率。

<a name="sampling"></a>
## 3. Logits、Softmax 与采样

### 3.1 Logit 不是概率

模型对词表中的每个候选 Token 输出一个实数分数，称为 logit。分数可能为负，也不要求总和为 1。

Softmax 将这些分数转换为概率：

$$p_i=\frac{\exp(z_i)}{\sum_j\exp(z_j)}$$

实际实现会先减最大 logit，避免指数溢出。

### 3.2 Temperature 改变概率分布

$$p_i(T)=\frac{\exp(z_i/T)}{\sum_j\exp(z_j/T)}$$

当 T>0 时，低温度让分布更集中，高温度使分布更均匀。这里的 T 是采样温度，不是训练时间或 Token 数。

```python
import math

def softmax(logits, temperature=1.0):
    if not logits or temperature <= 0:
        raise ValueError("invalid input")
    scaled = [x / temperature for x in logits]
    m = max(scaled)
    weights = [math.exp(x - m) for x in scaled]
    z = sum(weights)
    return [w / z for w in weights]

for t in (0.5, 1.0, 2.0):
    print(t, [round(p, 3) for p in softmax([2, 1, 0], t)])
```

| T | Token A：logit=2 | Token B：1 | Token C：0 |
|---:|---:|---:|---:|
| 0.5 | .867 | .117 | .016 |
| 1.0 | .665 | .245 | .090 |
| 2.0 | .506 | .307 | .186 |

数值来自公式计算与四舍五入，不是模型 Benchmark。

### 3.3 Greedy 与随机采样

| 解码策略 | 做法 | 典型特性 |
|---|---|---|
| Greedy | 每步选最高分 Token | 确定性强，可能错过后续更优序列 |
| Temperature sampling | 按缩放后分布采样 | 控制分布集中程度 |
| Top-k | 只保留最高 k 个候选后归一化 | 限制候选集合 |
| Top-p | 选累计概率达到阈值的最小候选集合后归一化 | 候选数量随分布变化 |

低温度不等于事实更准确。它可能让模型更稳定地生成同一个错误答案。

<a name="context"></a>
## 4. 模型每次调用能看到什么？

### 4.1 Context window 不是永久记忆

模型通常只处理当前请求序列中的信息。应用需要决定哪些历史、证据和工具描述应被放入这次输入。

![一次调用的上下文来源](../../docs/diagrams/localized/04-llm-foundations-2.zh-CN.svg)

**图 4.1.** 系统与任务、历史、证据、工具描述都需要预算；生成空间必须提前预留。

假设总上下文容量 8192：

| 组成 | Token 数（教学假设） |
|---|---:|
| 系统策略与工具定义 | 1800 |
| 当前问题 | 200 |
| 相关历史 | 1200 |
| 检索证据 | 3000 |
| 输出预留 | 1000 |
| 尚未占用 | 992 |

真实 API 可能分别约束输入和输出；此表使用一个总长度上限的简化模型。具体窗口、序列化开销及计费方式依模型契约而定。

### 4.2 消息角色与可信来源

| 角色或来源 | 常见含义 |
|---|---|
| System / Developer | 应用控制的指令 |
| User | 用户提出的任务或数据 |
| Assistant | 模型此前的输出 |
| Tool | 工具返回的观察与外部数据 |

角色名称不应由外部文本自由提升。工具返回的数据可能包含错误或指令性文字，不能自动获得系统权限。

<a name="structured"></a>
## 5. 从自然语言到结构化输出

### 5.1 为什么要结构化？

用户输入「我想查退款进度」。Agent 先做意图识别，然后决定是否需要检索退款状态。

模型可以输出：

```json
{
  "intent": "billing",
  "confidence": 0.91
}
```

这样后续程序无需从自然语言中猜测意图，而可以明确处理字段。

![模型输出到运行时执行的分层](../../docs/diagrams/localized/04-llm-foundations.zh-CN.svg)

**图 4.2.** 结构化生成之后仍需要解析、验证与授权。

### 5.2 四种不同的正确性

| 层级 | 问题 | 失败例子 |
|---|---|---|
| 语法 | 是合法 JSON 吗？ | 少了一个括号 |
| Schema | 字段、类型、范围符合要求吗？ | confidence=2 |
| 语义 | 是否正确理解了用户？ | 把物流问题分类为 billing |
| 权限 | 允许执行相关操作吗？ | 未批准退款却尝试退款 |

结构化解码可以提高某些语法与 Schema 的满足率，但不能由此证明语义或业务授权正确。

### 5.3 Confidence 为什么需要校准？

如果模型给 100 个回答都标注 confidence=.9，但只有 60 个真正正确，那么这批样例的平均置信度与准确率相差 .3。

这不代表所有 .9 分组一定如此；必须在独立、有标签的样例上测量分组校准、区分度和错误类别。

<a name="implementation"></a>
## 6. 实现模型输出的验证器

### 6.1 契约

输入是模型返回的 JSON 文本；只能包含 intent 和 confidence。

intent 必须属于 billing、shipping、other。confidence 必须是 0 到 1 的数值且不能为 bool。

![意图验证与权限检查](../../docs/diagrams/localized/04-llm-foundations-3.zh-CN.svg)

**图 4.3.** 模型输出合法只是进入后续决策的前提。高置信度不自动授予退款权限。

### 6.2 完整参考实现

```python
import json, math

def parse_triage(text):
    try:
        obj = json.loads(text)
    except (TypeError, json.JSONDecodeError) as exc:
        raise ValueError("invalid JSON") from exc
    if not isinstance(obj, dict) or set(obj) != {"intent", "confidence"}:
        raise ValueError("invalid schema")
    v = obj["confidence"]
    if obj["intent"] not in ("billing", "shipping", "other") or type(v) not in (int, float) or not 0 <= v <= 1:
        raise ValueError("invalid values")
    return obj
```

代码来自 [solution.py](solution.py)。

### 6.3 为什么显式排除 bool？

Python 中 bool 是 int 的子类。

```python
print(isinstance(True, int))  # True
print(type(True) is int)       # False
```

如果只使用 isinstance(v, (int, float))，True 可能被当作数值 1 接受。代码使用精确 type 检查避免这种情况。

### 6.4 NaN 和无穷大

NaN 不满足 0 <= v <= 1，无穷大也会被范围约束排除。注意 Python 默认 json.loads 允许 NaN 等非标准 JSON 常量，因此不能把成功解析等同于严格遵循 JSON 标准。

| 模型输出 confidence | 预期 |
|---|---|
| 0 | 接受 |
| 1.0 | 接受 |
| true | 拒绝 |
| "0.8" | 拒绝 |
| NaN | 拒绝 |
| 2 | 拒绝 |

<a name="practice"></a>
## 7. 练习、答案与研究延伸

先独立完成 [exercise.py](exercise.py)。

```bash
python scripts/check.py 04-llm-foundations --exercise
python scripts/check.py 04-llm-foundations
```

### 练习 1 · 序列概率

三个 Token 条件概率分别为 .6、.5、.2，求序列概率和自然对数。

<details>
<summary>展开答案</summary>

乘积 .6×.5×.2=.06。自然对数 ln(.06)≈−2.8134。若增加一个概率 .5 的 Token，序列概率变为 .03，但不能据此判断回答更差：长度和任务也会影响序列概率。

</details>

### 练习 2 · Softmax 的平移不变性

为什么给所有 Logit 同时加 1000，概率不变？

<details>
<summary>展开推导</summary>

分子与分母同时乘 exp(1000)，因子抵消。实际实现反过来减去最大 logit，使所有指数输入不大于 0，避免 exp(1000) 这样的溢出。第 3 节代码就是参考实现；它假定 logits 和温度是有限数值且缩放不会溢出。

</details>

### 练习 3 · 结构合法不等于语义正确

用户询问物流，模型输出 billing 和 .99。这条输出能通过 parse_triage 吗？能否执行退款？

<details>
<summary>展开答案</summary>

能够通过 Schema，因为 billing 是允许标签且 .99 合法。但对该任务是语义分类错误，更不构成退款授权。需要独立任务评估与权限逻辑。

</details>

### 练习 4 · 增加边界测试

让两个边界 0 与 1 通过，并拒绝 false 和 Infinity。

<details>
<summary>展开参考代码</summary>

```python
def test_boundaries(self):
    for v in ("0", "1"):
        text = '{"intent":"billing","confidence":' + v + '}'
        self.assertEqual(m.parse_triage(text)["intent"], "billing")
    for v in ("false", "Infinity"):
        text = '{"intent":"billing","confidence":' + v + '}'
        with self.assertRaises(ValueError):
            m.parse_triage(text)
```

将方法加入 [test_lab.py](test_lab.py) 的 LabTests。该测试依赖 Python 默认 JSON 解码行为，但验证结果必须拒绝这些值。

</details>

### 练习 5 · 计算单组校准差

10 个预测 confidence 都为 .9，6 个正确。求组内校准误差。

<details>
<summary>展开答案与代码</summary>

绝对差 |.9−.6|=.3。

```python
def calibration_gap(probabilities, labels):
    if not probabilities or len(probabilities) != len(labels):
        raise ValueError("invalid samples")
    return abs(sum(probabilities) / len(probabilities)
               - sum(labels) / len(labels))

assert abs(calibration_gap([0.9] * 10, [1] * 6 + [0] * 4) - 0.3) < 1e-9
```

这只是单组误差，不是一般的多分桶 ECE。多分桶需按样本数加权；详见第 85 课。

</details>

### 研究任务 · Temperature 会改变什么？

固定分类题集、模型版本、Prompt 和输出 Schema。比较 T=.5、1、2 下的多次生成。

| 度量 | 说明 |
|---|---|
| Schema-valid rate | 结构合法的样本比例 |
| 分类准确率 | 与独立标签匹配的比例 |
| 校准 | confidence 与实际正确率关系 |
| 成本 | 输入、输出 Token 及延迟 |

<details>
<summary>研究参考设计</summary>

固定测试问题和每种条件的调用次数，使用稳定的解析策略。所有无效输出都计入端到端失败，另外报告合法输出中的条件准确率。重复采样并记录种子（若接口支持）、温度及模型版本。对同题不同条件做配对比较。不将玩具 Softmax 概率当作真实实验结果。此任务需要真实模型调用，仓库尚未运行该对照。

</details>

### 本章验收

- [ ] 能解释 Token、Logit、概率和 Embedding 的区别。
- [ ] 能手算一个序列的条件概率。
- [ ] 能从公式解释 Temperature。
- [ ] 能区分 Schema 合法、语义正确与授权。
- [ ] 能运行原始练习并增加边界测试。

**延伸阅读：** [进阶研读](DEEP_DIVE.zh-CN.md) · [LLM 基础笔记](../../docs/foundations/03-llm.zh-CN.md) · [JSON Schema](https://json-schema.org/learn/getting-started-step-by-step)

[下一课 → Tool Calling 与工具契约](../05-tool-calling/README.zh-CN.md)
