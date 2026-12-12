<!-- landing-page -->
# 文件窗口

[English](README.md) · [课程主页](../../README.md) · [前置知识](../59-ast-index/README.zh-CN.md)

> **读完整章节：[TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)**——完整的教材式讲解，包括故事引入、定义、worked example、逐行代码讲解、失败模式、推导，以及带完整解答的习题 Q1–Q5。

**L3 · 90–180 分钟 · Python 3.11+ 标准库**

## 你会学到什么

- 如何从文件里读一个精确的行范围，并且一次读取最多返回多少行由上限决定。
- 为什么范围 $(10, 20)$ 包含 11 行，差一错误藏在哪里。
- 为什么一次有界读取必须返回截断标志，调用者忽略它时会发生什么。
- 如何把重叠的窗口合并成更少的不重复行。
- 如何翻页读一个长范围，而不把任何一行读两次。
- 为什么窗口的好坏取决于给它的范围，以及一次过期读取要花多少钱。

## 需要准备什么

- Python 3.11 或更新版本，只用标准库。
- 不需要 GPU、API key、账号和联网。
- 一个终端和一个文本编辑器。
- 大约 90–180 分钟，含习题。

## 这节课的位置

- 前置：[第 59 课，AST 索引](../59-ast-index/README.zh-CN.md)，它找到定义和它的行跨度。
- 后续：[第 61 课，受保护的编辑](../61-guarded-edits/README.zh-CN.md)，它把读取变成一次带版本守卫的编辑。
- 在教材主线里，这是“代码即上下文”三章的第二章：第 59 课找定义，本章读有界窗口（60），第 61 课在保护下做编辑。

## 学完的标准

- 全部实验测试通过（见下）。
- 你能不看表就算出一个范围和一个上限对应的返回行数和标志。
- 你能手工合并三个重叠窗口，并说出省了多少行。
- 你能解释为什么悄悄设上限比带标志更糟、为什么截断时抛异常没法用。
- 你能说清整文件读取什么时候正确、窗口什么时候正确，以及各自的成本。

## 跑实验

1. 先读 [test_lab.py](test_lab.py)：每个测试都点名了它保护的契约。
2. 在 [exercise.py](exercise.py) 里实现 `window(text, start, end, max_lines)`。
3. 用你的实现跑测试：

```bash
python scripts/check.py 60-file-windows --exercise
```

4. 和参考实现对比：

```bash
python scripts/check.py 60-file-windows
```

第二条命令用 [solution.py](solution.py) 跑同一套测试。

## 实验之后

- 读 [DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md)，它是本章的进阶 companion。
- 继续[第 61 课，受保护的编辑](../61-guarded-edits/README.zh-CN.md)。

## 文件

- [TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)——完整章节，从这里开始。
- [exercise.py](exercise.py)——实验：实现有界文件窗口。
- [solution.py](solution.py)——参考实现。
- [test_lab.py](test_lab.py)——你的实现必须通过的测试。
- [DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md)——进阶阅读：绑定版本的读取和窗口策略的比较。
