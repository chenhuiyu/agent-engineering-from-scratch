<!-- landing-page -->
# AST 符号索引

[English](README.md) · [课程主页](../../README.md) · [前置知识](../05-tool-calling/README.zh-CN.md)

> **读完整章节：[TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)**——完整的教材式讲解，包括故事引入、定义、worked example、逐行代码讲解、失败模式、推导，以及带完整解答的习题 Q1–Q5。

**L3 · 90–180 分钟 · Python 3.11+ 标准库**

## 你会学到什么

- 如何把一个 Python 文件解析成抽象语法树，而不执行其中的任何一行。
- 如何带一个作用域栈遍历这棵树，记录带行跨度的限定名。
- 为什么限定名能把 `A.f` 和 `B.f` 分开，而裸名字做不到。
- 如何用精确率、召回率和 $F_1$ 分数度量一个检索机制。
- 为什么按跨度读的成本和定义成正比，而整文件读的成本和文件成正比。
- 索引什么时候过期，以及用什么把它绑定到构建时的文件版本上。

## 需要准备什么

- Python 3.11 或更新版本，只用标准库。
- 不需要 GPU、API key、账号和联网。
- 一个终端和一个文本编辑器。
- 大约 90–180 分钟，含习题。

## 这节课的位置

- 前置：[第 05 课，工具调用](../05-tool-calling/README.zh-CN.md)，它给了 agent 第一批工具；以及[第 09 课，RAG 检索](../09-rag-retrieval/README.zh-CN.md)，它问 agent 怎样找到正确的上下文。
- 后续：[第 60 课，文件窗口](../60-file-windows/README.zh-CN.md)，它把索引返回的跨度变成一次有界的文件读取。
- 在教材主线里，这是“代码即上下文”三章的第一章：本章找定义（59），第 60 课读有界窗口，第 61 课在保护下做编辑。

## 学完的标准

- 全部实验测试通过（见下）。
- 你能手工追踪一个嵌套异步定义的作用域栈，并解释弹栈为什么重要。
- 你能对同一个文件分别算出正则表达式和索引的精确率、召回率和 $F_1$。
- 你能解释为什么过期的索引比没有索引更糟，以及用什么把索引绑定到构建时的文件版本上。
- 你能说清 AST 索引什么时候是正确的工具、什么时候是盲的——动态定义、生成的代码、运行时补丁。

## 跑实验

1. 先读 [test_lab.py](test_lab.py)：每个测试都点名了它保护的契约。
2. 在 [exercise.py](exercise.py) 里实现 `symbols(source)`。
3. 用你的实现跑测试：

```bash
python scripts/check.py 59-ast-index --exercise
```

4. 和参考实现对比：

```bash
python scripts/check.py 59-ast-index
```

第二条命令用 [solution.py](solution.py) 跑同一套测试。

## 实验之后

- 读 [DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md)，它是本章的进阶 companion。
- 继续[第 60 课，文件窗口](../60-file-windows/README.zh-CN.md)。

## 文件

- [TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)——完整章节，从这里开始。
- [exercise.py](exercise.py)——实验：实现 AST 符号索引。
- [solution.py](solution.py)——参考实现。
- [test_lab.py](test_lab.py)——你的实现必须通过的测试。
- [DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md)——进阶阅读：仓库级索引、模块限定键和增量重建。
