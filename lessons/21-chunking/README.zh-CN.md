# 文档切分、索引与溯源

[English](README.md) · [课程主页](../../README.zh-CN.md)

**L3 · 60–120 min**

## 1. 原理、数学与取舍

切片大小在检索粒度与上下文完整性间取舍。Overlap 改善边界召回，但增加索引与 token 成本。保留来源、偏移和文档版本；生产需用目标 tokenizer，本实验按空白分词。

图：文档被切成带重叠的块，边界处不丢句子，每块保留来源。

![文档切分、索引与溯源 — 图表](../../docs/diagrams/mermaid/21-chunking.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Document"] --> B["Split into chunks"]
    B --> C["Overlap edges"]
    C --> D["Attach source ref"]
    D --> E["Embed chunk"]
    E --> F["Store in index"]
```
</details>

## 2. 工程案例

size=3、overlap=1 时，a b c d e 切成 [a b c] 与 [c d e]，末尾不得无限重复。

图：单词 a b c d e 切成 [a b c] 和 [c d e]，步长为 size 减 overlap；每块保留 doc_id、start、end 和文本，词偏移为左闭右开。

![分块示例：size 3、overlap 1 — 图表](../../docs/diagrams/mermaid/21-chunking-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Words: a b c d e"] --> B["size 3, overlap 1"]
    B --> C["Window 1: a b c"]
    C --> D["Slide by size minus overlap = 2"]
    D --> E["Window 2: c d e"]
    E --> F["Stop: no infinite final window"]
    G["Each chunk"] --> H["doc_id, start, end, text"]
    H --> I["Word offsets, exclusive end"]
```
</details>

## 3. 动手实验与契约

实现 chunk(doc_id,text,size,overlap)，返回 (doc_id,start,end,text) 列表，词索引 end 不含，拒绝不合法窗口。

先写正常、边界、失败测试，再实现练习；通过后比较参考答案。 [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 21-chunking --exercise
```

## 4. 进阶研究作业

实现 Markdown 结构切分，在相同 token 预算下评估召回；比较中文 tokenizer。

图：块太小丢上下文，块太大稀释特异性，重叠用索引和 token 成本换边界召回，每块保留来源 id、偏移和文档版本。

![分块大小的取舍 — 图表](../../docs/diagrams/mermaid/21-chunking-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Chunk too small"] --> B["Loses surrounding context"]
    C["Chunk too large"] --> D["Dilutes specificity"]
    E["Overlap"] --> F["Better boundary recall"]
    E --> G["Costs index size and tokens"]
    H["Provenance"] --> I["Source id, offsets, doc version"]
    J["Production"] --> K["Use target tokenizer, not words"]
```
</details>

## 5. 验收与阅读

交付：测试通过、一个新增反例、一份设计决策记录（假设、复杂度、失败模式、生产缺口及验证指标）。阅读一手资料并记录版本。

- https://developers.google.com/machine-learning/crash-course/embeddings

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

Chunking 在检索前选证据单位。固定窗简单；重叠保边界却重复 token 和索引成本。结构感知保标题事实但仍有限制。保存来源偏移及版本非仅文本。

### 先预测，再看答案

**问题：** 10 token，窗4重叠2。从0步2直到末尾，最后满窗到10，列窗。

<details><summary>完整参考解析</summary>

半开 [0,4)、[2,6)、[4,8)、[6,10)。10唯一 token 索引16次；规则跨 [3,5) 重叠窗可同含。过大重叠浪费预算。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def chunk(doc_id,text,size,overlap):
    if not 0<=overlap<size: raise ValueError('window')
    words=text.split(); out=[]
    for i in range(0,len(words),size-overlap):
        j=min(i+size,len(words)); out.append((doc_id,i,j,' '.join(words[i:j])))
        if j==len(words): break
    return out
```

</details>

```bash
python scripts/check.py 21-chunking
python scripts/check.py 21-chunking --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

构造跨边界标注事实、变长章节。扫窗长/重叠，测 Gold Span 包含、召回、重复 token、索引大小。保存偏移及确定尾窗；拒重叠≥窗。生成质量独立。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
