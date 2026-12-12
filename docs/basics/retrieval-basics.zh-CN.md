# 检索基础：向量、embedding 与相似度

[English](retrieval-basics.md) · [回到完整章节](../foundations/04-retrieval.zh-CN.md)

本页是 [检索基础章节](../foundations/04-retrieval.zh-CN.md) 的入门页。不假设任何背景。每个概念给一段通俗解释加一个小例子。

## 什么是检索？

回答之前先查资料，而不是凭记忆回答。你提一个问题，系统在你的文档里搜索相关段落，模型根据这些段落作答。如果文档里没有答案，诚实的输出是“我不知道”——而不是猜一个。
![检索一张图讲清：先搜索，再根据段落作答](../diagrams/mermaid/basics-retrieval-basics-1.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart LR
    A["Question"] --> B["Search documents"]
    B --> C["Relevant passages"]
    C --> D["Model answers<br/>from the passages"]
    D --> E["No answer in docs?<br/>say I don't know"]
```
</details>


## 什么是向量？

一串数字，如 `[0.8, 0.6, 0.0]`。两个数字可以画成页面上的一支箭：有方向和长度。三个数字是房间里的一支箭。Embedding 向量有几百个数字，画不出来——但算术（比较方向和长度）完全一样。

## 什么是 embedding？

代表一段文本（或图像、音频）的向量。由模型生成，训练目标是让语义相近的内容靠得近。

- “怎么重置密码？”和“我忘了登录凭证”几乎没有共同词，但 embedding 应该靠得很近。
- “怎么重置密码？”和“怎么搭帐篷？”应该离得远。

两个警告：不同模型的 embedding 属于不同空间——维度相同不代表兼容，绝不要把它们混进同一个索引。Embedding 不是文本的复制品，但仍可能泄露文本信息，所以存储的 embedding 要按敏感数据保护。

## 相似度是什么意思？

一个表示两个向量有多接近的数字。最常用的是*余弦相似度*：两支箭之间夹角的余弦。

- 方向相同 → 1（最相似）。
- 垂直、无关 → 0。
- 方向相反 → −1。

小例子：查询 `[1, 0]`，文档 A `[1, 1]`，文档 B `[0, 1]`。与 A 的余弦是 0.707，与 B 的余弦是 0.0。所以 A 比 B 与查询更相似——查询沿 x 轴方向，A 部分指向该方向，B 直指上方。

## 什么是点积？

对应数字相乘再相加：`[0.6, 0.8] · [0.8, 0.6]` = 0.6×0.8 + 0.8×0.6 = 0.96。两个向量长度都为 1 时，点积*就是*余弦相似度。长度不为 1 时，点积还会奖励长向量——长文档可能仅凭长度就压过短的相关文档。这就是向量比较前通常要归一化到长度 1 的原因。

## 什么是 BM25？

一种关键词打分方法。奖励包含查询词的文档，越罕见的词奖励越高，并按文档长度修正，让长文档不会自动获胜。它擅长精确词条——订单号、产品名、错误码——但看不懂改述：它不知道“忘了登录”和“重置密码”是相关的。这正是 dense 检索要补的缺口。

## 什么是 dense 检索？

按 embedding 相似度而不是关键词搜索。查询被 embedding，每个文档切片也被 embedding，最近的向量获胜。它能抓住 BM25 错过的改述，但可能漏掉罕见精确词条（某个 embedding 后没什么特别邻居的零件号）。大多数生产系统两者都用——这种组合叫混合检索。
![BM25 与 dense 检索：精确词条 vs 改述](../diagrams/mermaid/basics-retrieval-basics-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TB
    subgraph BM25["BM25: keywords"]
        B1["Great for exact terms<br/>order IDs, error codes"]
        B2["Blind to paraphrases"]
    end
    subgraph Dense["Dense: embeddings"]
        D1["Catches paraphrases<br/>forgot login = reset password"]
        D2["Can miss rare exact terms"]
    end
    H["Most systems use both<br/>that is hybrid retrieval"]
```
</details>


## 什么是 RAG？

检索增强生成：先检索相关段落，再*根据这些段落*生成答案。流程是：文档 → 切片 → embedding → 搜索 → 过滤 → 重排 → 把证据打包进提示 → 带引用作答。关键纪律：答案必须有检索证据支持。引用一篇不支持主张的文档比不引用更糟，因为它看起来已经验证过。
![RAG 流程：文档 → 切片 → embedding → 带引用的答案](../diagrams/mermaid/basics-retrieval-basics-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart LR
    A["Documents"] --> B["Chunks"]
    B --> C["Embeddings"]
    C --> D["Search"]
    D --> E["Filter and rerank"]
    E --> F["Pack evidence<br/>into the prompt"]
    F --> G["Answer<br/>with citations"]
```
</details>


## 什么是切片（chunk）？

文档中足够小、可以 embedding 与检索的一块。一篇 10,000 token 的政策文档可能变成 45 个 256 token 的切片，或 12 个 1,024 token 的切片。小切片精确，但可能把答案切在边界两边；大切片保留上下文，但 token 成本更高、相关性被稀释。没有通用的最佳大小——要在你自己的查询上测量。

## 什么是重排？

对 top 候选做第二遍更仔细的筛选。第一遍（BM25 + dense）快而粗；重排器把每个候选与查询一起读入，更准确地打分相关性。它通常只看 top 10–20，因为它慢得多——完整章节的算例里，重排占检索总时延 241 ms 中的 180 ms。

## 这里说的记忆是什么？

Agent 跨会话记住的事实——“用户搬到柏林了”“用户喜欢简洁回答”——连同来源、时间戳、过期时间一起存储，用同样的检索机制取回。记忆不是逐字稿：它是有选择地写入、可版本化（新事实取代旧事实）、可删除的。删除请求必须从存储*和*所有派生摘要里删掉该事实。

## 下一步

读 [检索基础章节](../foundations/04-retrieval.zh-CN.md)，看余弦、BM25、RRF、nDCG 算例、切片大小预算表与故障模式。再练第 [09-rag-retrieval](../../lessons/09-rag-retrieval/README.md)、[22-bm25](../../lessons/22-bm25/README.md)、[23-hybrid](../../lessons/23-hybrid/README.md) 课。
