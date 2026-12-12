<!-- landing-page -->
# 受保护的编辑

[English](README.md) · [课程主页](../../README.md) · [前置知识](../60-file-windows/README.zh-CN.md)

> **读完整章节：[TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)**——完整的教材式讲解，包括故事引入、定义、worked example、逐行代码讲解、失败模式、推导，以及带完整解答的习题 Q1–Q5。

**L4 · 90–180 分钟 · Python 3.11+ 标准库**

## 你会学到什么

- 如何在编辑之前用 SHA-256 内容摘要证明文件没有变。
- 为什么要替换的片段必须恰好出现一次，歧义和缺失是什么意思。
- 为什么哈希必须覆盖整个文件，而不只是被改的那一行。
- 雪崩效应怎样把摘要变成证明，碰撞概率有多小。
- 冲突很少见时乐观并发的成本是多少，什么时候锁成为更好的设计。
- 教学守卫的终点在哪里：原子发布和检查-写入竞态。

## 需要准备什么

- Python 3.11 或更新版本，只用标准库。
- 不需要 GPU、API key、账号和联网。
- 一个终端和一个文本编辑器。
- 大约 90–180 分钟，含习题。

## 这节课的位置

- 前置：[第 59 课，AST 索引](../59-ast-index/README.zh-CN.md)，它找到定义；以及[第 60 课，文件窗口](../60-file-windows/README.zh-CN.md)，它读精确的行。
- 后续：[第 62 课，pass@k](../62-pass-at-k/README.zh-CN.md)，它从编辑代码转向度量模型。
- 在教材主线里，这是“代码即上下文”三章的第三章：第 59 课找定义，第 60 课读有界窗口，本章在保护下做编辑（61）。

## 学完的标准

- 全部实验测试通过（见下）。
- 你能按顺序追踪三道检查，并解释为什么哈希排在第一。
- 你能算出一百万个版本的碰撞概率，并说明它为什么可以忽略。
- 你能解释为什么只对行做哈希会漏掉协作者的改动，以及什么能堵住检查-写入竞态。
- 你能说清受保护的编辑、盲目替换和三路合并各自什么时候是正确的工具。

## 跑实验

1. 先读 [test_lab.py](test_lab.py)：每个测试都点名了它保护的契约。
2. 在 [exercise.py](exercise.py) 里实现 `edit(text, expected_sha, old, new)`。
3. 用你的实现跑测试：

```bash
python scripts/check.py 61-guarded-edits --exercise
```

4. 和参考实现对比：

```bash
python scripts/check.py 61-guarded-edits
```

第二条命令用 [solution.py](solution.py) 跑同一套测试。

## 实验之后

- 读 [DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md)，它是本章的进阶 companion。
- 继续[第 62 课，pass@k](../62-pass-at-k/README.zh-CN.md)。

## 文件

- [TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)——完整章节，从这里开始。
- [exercise.py](exercise.py)——实验：实现受保护的编辑。
- [solution.py](solution.py)——参考实现。
- [test_lab.py](test_lab.py)——你的实现必须通过的测试。
- [DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md)——进阶阅读：原子发布、三路合并和一个双编辑者模拟实验。
