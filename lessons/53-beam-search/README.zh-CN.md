<!-- landing-page -->
# 束搜索：保留几个好的前缀，而不是一个

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../07-workflows-planning/README.zh-CN.md)

> **读完整章节：[TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)**——完整的教材式讲解，包括故事、定义、手算搜索过程、逐行代码讲解、失败模式、推导，以及带完整解答的练习题 Q1–Q5。

**L5 · 90–150 分钟 · Python 3.11+ 标准库**

## 你会学到什么

- 束搜索如何保留几个部分假设，而不是一个，以及为什么这能救下好的完整序列。
- 为什么贪心在实验用的树上输掉最优解——4 对 13——以及它在哪个深度输掉。
- 排序键的作用：分数降序，路径升序作为平局处理。
- 为什么对数概率把序列乘积变成可加求和，以及为什么长度归一化会改变排序。
- 为什么没有任何宽度能保证最优解，以及如何通过测量设定宽度。

## 需要准备什么

- Python 3.11 或更新版本，只用标准库。
- 不需要 GPU、API 密钥、账号，也不需要联网。
- 一个终端和一个文本编辑器。
- 大约 90–150 分钟，包括练习题。

## 本课的位置

- 前置：[第 07 课工作流与规划](../07-workflows-planning/README.zh-CN.md)，搜索在那里第一次成为规划的手段。
- 后续：[第 54 课在线注意力](../54-online-attention/README.zh-CN.md)，搜索在那里遇到给序列打分的模型。
- 在教材主线里，这是采样让位于规划的一章：第 52 课的估计量从采样中学习，第 53 课的束在序列上搜索。

## 完成标准

- 所有实验测试通过（见下文）。
- 能在实验用的树上手算宽度 1 和宽度 2，并说出贪心在哪个深度输掉。
- 能把概率例子换算到对数空间，并展示排序保持不变。
- 能说清更宽的束什么时候有帮助，什么时候只是更贵。

## 跑实验

1. 先读 [test_lab.py](test_lab.py)：每个测试都点名了它所保护的契约。
2. 在 [exercise.py](exercise.py) 里实现 `search(tree, start, width, depth)`。
3. 用你的实现跑测试：

```bash
python scripts/check.py 53-beam-search --exercise
```

4. 和参考实现对照：

```bash
python scripts/check.py 53-beam-search
```

第二条命令用同一套测试跑 [solution.py](solution.py)。

## 实验之后

- 读 [DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md)，它是本章的进阶 companion。
- 继续[第 54 课在线注意力](../54-online-attention/README.zh-CN.md)。

## 文件

- [TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)——完整章节，从这里开始。
- [exercise.py](exercise.py)——实验：实现束搜索。
- [solution.py](solution.py)——参考实现。
- [test_lab.py](test_lab.py)——你的实现必须通过的测试。
- [DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md)——进阶阅读：可采纳界、长度归一化和分层研究实验。
