<!-- landing-page -->
# Self-consistency 与答案聚合

[English](README.md) · [课程主页](../../README.md) · [前置知识](../18-sampling/README.zh-CN.md)

> **读完整章节：[TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)**——完整的教材式讲解，包括故事引入、定义、worked example、逐行代码讲解、失败模式、推导，以及带完整解答的习题 Q1–Q5。

**L5 · 90–180 分钟 · Python 3.11+ 标准库**

## 你会学到什么

- 如何用归一化后的相对多数投票聚合几个采样答案。
- 为什么支持度要除以全部样本，包括拒答。
- 多数什么时候有帮助、什么时候有害，以及相关性为什么吃掉收益。
- 平局如何被确定性地打破，支持度为什么必须和胜出者一起走。
- 归一化器能合并什么、不能合并什么，以及它为什么就是选票。

## 需要准备什么

- Python 3.11 或更新版本，只用标准库。
- 不需要 GPU、API key、账号和联网。
- 一个终端和一个文本编辑器。
- 大约 90–180 分钟，含习题。

## 这节课的位置

- 前置：[第 18 课，数值稳定性与采样](../18-sampling/README.zh-CN.md)，采样第一次出现的地方；以及[第 62 课，pass@k](../62-pass-at-k/README.zh-CN.md)，它度量池里有什么。
- 后续：[第 76 课，best-of-N](../76-best-of-n/README.zh-CN.md)，它用验证器给候选打分，而不是对它们投票。
- 在教材主线里，这是采样与选择三章的第二章：第 62 课度量池子，本章对池子投票（75），第 76 课用验证器从池子里挑。

## 学完的标准

- 全部实验测试通过（见下）。
- 你能手数四个样本的投票，并解释支持度为什么是 0.5。
- 你能从二项式尾巴算出 p = 0.6、n = 5 时多数答对的概率。
- 你能解释 n = 4 时的平局为什么说明样本数应该取奇数。
- 你能说清全票通过什么时候是证据，什么时候只是一致。

## 跑实验

1. 先读 [test_lab.py](test_lab.py)：每个测试都点名了它保护的契约。
2. 在 [exercise.py](exercise.py) 里实现 `vote(answers)`。
3. 用你的实现跑测试：

```bash
python scripts/check.py 75-self-consistency --exercise
```

4. 和参考实现对比：

```bash
python scripts/check.py 75-self-consistency
```

第二条命令用 [solution.py](solution.py) 跑同一套测试。

## 实验之后

- 读 [DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md)，它是本章的进阶 companion。
- 继续[第 76 课，best-of-N](../76-best-of-n/README.zh-CN.md)。

## 文件

- [TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)——完整章节，从这里开始。
- [exercise.py](exercise.py)——实验：实现相对多数投票。
- [solution.py](solution.py)——参考实现。
- [test_lab.py](test_lab.py)——你的实现必须通过的测试。
- [DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md)——进阶阅读：投票、相关性、答案归一化和分层实验。
