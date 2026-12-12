# 文档切分、索引与溯源

[English](README.md) · [课程主页](../../README.zh-CN.md)

**L3 · 60–120 min**

## 1. 原理、数学与取舍

切片大小在检索粒度与上下文完整性间取舍。Overlap 改善边界召回，但增加索引与 token 成本。保留来源、偏移和文档版本；生产需用目标 tokenizer，本实验按空白分词。

图：文档被切成带重叠的块，边界处不丢句子，每块保留来源。

```mermaid
graph LR
    A["Document"] --> B["Split into chunks"]
    B --> C["Overlap edges"]
    C --> D["Attach source ref"]
    D --> E["Embed chunk"]
    E --> F["Store in index"]
```

## 2. 工程案例

size=3、overlap=1 时，a b c d e 切成 [a b c] 与 [c d e]，末尾不得无限重复。

## 3. 动手实验与契约

实现 chunk(doc_id,text,size,overlap)，返回 (doc_id,start,end,text) 列表，词索引 end 不含，拒绝不合法窗口。

先写正常、边界、失败测试，再实现练习；通过后比较参考答案。 [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 21-chunking --exercise
```

## 4. 进阶研究作业

实现 Markdown 结构切分，在相同 token 预算下评估召回；比较中文 tokenizer。

## 5. 验收与阅读

交付：测试通过、一个新增反例、一份设计决策记录（假设、复杂度、失败模式、生产缺口及验证指标）。阅读一手资料并记录版本。

- https://developers.google.com/machine-learning/crash-course/embeddings
