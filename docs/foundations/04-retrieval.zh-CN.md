# Embedding、检索与记忆基础

[English](04-retrieval.md) · [基础导航](README.zh-CN.md)

## 本讲义分篇

- [第 1 部分：这是什么，为什么重要; 先讲概念：向量、embedding、相似度; 向量与相似度](04-retrieval.zh-CN.md)
- [第 2 部分：关键词、向量与重排](04-retrieval-part-2.zh-CN.md)
- [第 3 部分：RAG 流程与评估; 切片与过滤; 记忆架构; 常见故障模式; 实践](04-retrieval-part-3.zh-CN.md)

> 对前置知识不熟悉？先读通俗版配套页：[检索基础](../basics/retrieval-basics.zh-CN.md)。它用中文、无门槛地解释向量、embedding 与相似度，读完再回到本页。

## 这是什么，为什么重要

检索让 agent 根据*你的*文档回答，而不是凭模型训练时记住的东西。你把文档存起来，把用户问题变成一次搜索，取回最相关的段落，交给模型作为证据。这套“先检索、再根据证据生成”的模式叫 RAG（检索增强生成）。记忆是检索在时间上的延伸：agent 记住 earlier 会话的事实，用同样的方式取回。

这对你为什么重要：没有 grounding 的模型会编造听起来合理但错误的事实，再怎么调提示也修不好——知识根本不在权重里，或者已经过时。检索把事实放进上下文窗口，解决了这个问题。但检索也会悄悄失败：返回错误的段落、返回另一个租户的段落，或者什么有用的都没返回，模型却照样自信作答。本章教你用算术衡量检索质量，分清“模型错了”和“检索给错了证据”。

## 先讲概念：向量、embedding、相似度

**什么是向量？** 向量就是一串数字，如 `[0.8, 0.6, 0.0]`。两个数字的向量可以画成平面上的一支箭（方向 + 长度）；三个数字的向量是房间里的一支箭。Embedding 向量有几百上千个数字，画不出来——但算术是一样的：比较方向，比较长度。

**什么是 embedding？** embedding 是用模型把一段文本（或图像、音频）表示成一串数字，训练目标是让语义相近的内容在向量空间里靠得近。“怎么重置密码？”和“我忘了登录凭证”几乎没有共同词，但 embedding 应该靠得很近；“怎么重置密码？”和“怎么搭帐篷？”则应该离得远。两个警告：不同模型的 embedding 属于不同空间——维度相同不代表兼容；embedding 不是文本的可逆复制，但仍可能泄露信息，所以存储的 embedding 要按敏感数据对待。

![embedding 的警告：不同模型属于不同空间，embedding 可能泄露信息。](../diagrams/mermaid/foundations-04-retrieval-3.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["Embeddings from different models<br/>live in different spaces"] --> B["Same dimension does NOT mean<br/>compatible: never mix versions<br/>in one index"]
    B --> C["Model upgrade:<br/>re-embed the whole corpus"]
    D["An embedding is not a reversible<br/>copy of the text"] --> E["But it can still leak information"]
    E --> F["Treat stored embeddings<br/>as sensitive data"]
    A --> G["Similar meanings land near<br/>each other: reset my password<br/>near forgot my login credentials"]
```
</details>

*图 3：embedding 的警告：不同模型属于不同空间，embedding 可能泄露信息。*

**相似度是什么意思？** 相似度是一个数字，表示两个向量有多接近。最常用的是*余弦相似度*：两支箭之间夹角的余弦。方向相同 → 1；垂直（无关）→ 0；相反 → −1。两个向量都归一化到长度 1 时，余弦相似度就等于点积。下面的算例会手算一遍，因为本章每一个排序决策都是这个计算重复成千上万次。

## 向量与相似度

点积 a·b=sum a_i b_i，L2 范数 sqrt(sum a_i²)。余弦相似度 cos(a,b)=a·b/(||a||||b||)，零向量不可计算。Embedding 可来自文本、图像或音频模型，必须保证向量处于兼容空间。维度相同不代表语义空间兼容。

示例：查询 `[1,0]`，文档 `[1,1]` 与 `[0,1]`，余弦相似度分别约为 0.707 与 0.0。这些合成向量用于练习算术，不能证明语义质量。
![余弦相似度：两个向量夹角的余弦；1 是同向，0 是无关，−1 是反向。](../diagrams/mermaid/foundations-04-retrieval-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["Query vector 1, 0"] --> B["Doc 1, 1: cosine 0.707<br/>partly the same direction"]
    A --> C["Doc 0, 1: cosine 0.0<br/>perpendicular, unrelated"]
    B --> D["Cosine = cosine of the angle<br/>1 = same direction<br/>0 = unrelated<br/>-1 = opposite"]
    C --> D
    D --> E["Normalized vectors:<br/>cosine = dot product"]
    E --> F["Zero vector:<br/>cosine is undefined"]
```
</details>

*图 1：余弦相似度：两个向量夹角的余弦；1 是同向，0 是无关，−1 是反向。*


### 算例：三维余弦相似度

查询 q = `[0.6, 0.8, 0]`，文档 d1 = `[0.8, 0.6, 0]`，文档 d2 = `[1, 0, 0]`。三者长度均为 1（0.6² + 0.8² = 1），所以余弦等于点积：

- cos(q, d1) = 0.6×0.8 + 0.8×0.6 + 0×0 = 0.48 + 0.48 = **0.96**
- cos(q, d2) = 0.6×1 + 0.8×0 + 0×0 = **0.60**

d1 排在 d2 前面。再看一个未归一化的例子，说明归一化为什么重要：文档 d3 = `[8, 6, 0]` 与 d1 方向完全相同，但长度是 10。它与 q 的点积是 0.6×8 + 0.8×6 = 9.6——是 d1 的十倍——但 cos(q, d3) = 9.6 / (1 × 10) = **0.96**，与 d1 完全相同。原始点积会奖励长向量，余弦不会。如果索引里存的是未归一化向量、又按点积排序，长文档会白白占便宜。要么在建索引时归一化，要么明确按余弦排序。

![[0.6, 0.8, 0] 上的余弦：d1 得 0.96，d2 得 0.60，d3 的点积是 9.6、余弦仍是 0.96。](../diagrams/mermaid/foundations-04-retrieval-2.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["Query q = 0.6, 0.8, 0<br/>length 1"] --> B["d1 = 0.8, 0.6, 0<br/>cos = 0.48 + 0.48 = 0.96"]
    A --> C["d2 = 1, 0, 0<br/>cos = 0.60"]
    A --> D["d3 = 8, 6, 0<br/>same direction as d1, length 10"]
    B --> E["Ranking: d1 (0.96)<br/>above d2 (0.60)"]
    D --> F["Dot product with q = 9.6<br/>ten times d1, yet cos = 0.96"]
    F --> G["Raw dot product rewards long vectors<br/>cosine does not<br/>normalize at index time"]
    E --> G
```
</details>

*图 2：[0.6, 0.8, 0] 上的余弦：d1 得 0.96，d2 得 0.60，d3 的点积是 9.6、余弦仍是 0.96。*

```python
import math

def dot(a, b):
    return sum(x * y for x, y in zip(a, b))

def norm(a):
    return math.sqrt(sum(x * x for x in a))

def cosine(a, b):
    na, nb = norm(a), norm(b)
    if na == 0 or nb == 0:
        raise ValueError("cosine is undefined for a zero vector")
    return dot(a, b) / (na * nb)

print(round(cosine([0.6, 0.8, 0], [0.8, 0.6, 0]), 3))  # 0.96
print(round(cosine([0.6, 0.8, 0], [8, 6, 0]), 3))      # 0.96
print(round(cosine([1, 0], [1, 1]), 3))                # 0.707
```

---

[基础导航](README.zh-CN.md) · [下一部分：第 2 部分](04-retrieval-part-2.zh-CN.md) →
