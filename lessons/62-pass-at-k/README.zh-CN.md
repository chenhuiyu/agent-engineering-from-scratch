<!-- landing-page -->
# 无偏有限样本 pass@k

[English](README.md) · [课程主页](../../README.md) · [前置知识](../46-grouped-eval-splits/README.zh-CN.md)

> **读完整章节：[TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)**——完整的教材式讲解，包括故事引入、定义、worked example、逐行代码讲解、失败模式、推导，以及带完整解答的习题 Q1–Q5。

**L5 · 90–180 分钟 · Python 3.11+ 标准库**

## 你会学到什么

- 如何从一个固定的样本池估计 k 次尝试里至少一次答对的概率。
- 为什么有放回的 naive 公式会低估，以及差距什么时候最大。
- 为什么这个估计量对全新抽取是无偏的，可交换性假设了什么。
- 估计值如何随 k 增长，为什么收益递减，什么时候它按算术等于 1.0。
- 如何诚实地报告 pass@k：池子大小、答对个数、k 和聚合方式。

## 需要准备什么

- Python 3.11 或更新版本，只用标准库。
- 不需要 GPU、API key、账号和联网。
- 一个终端和一个文本编辑器。
- 大约 90–180 分钟，含习题。

## 这节课的位置

- 前置：[第 46 课，分组评估切分](../46-grouped-eval-splits/README.zh-CN.md)，它让评估本身保持诚实。
- 后续：[第 63 课，MaxSim](../63-maxsim/README.zh-CN.md)，它让候选互相打分。
- 在教材主线里，这是采样与选择三章的第一章：本章度量堆里有什么（62），第 75 课对堆里做投票，第 76 课用验证器从堆里挑。

## 学完的标准

- 全部实验测试通过（见下）。
- 你能手数五样本池子的十对样本，并解释为什么其中三对全错。
- 你能不用二项式系数、用乘积形式算 pass@k。
- 你能解释 naive 公式为什么低估、差距什么时候最大。
- 你能说清 pass@k 为 1.0 时，什么时候说明模型好，什么时候只说明数数。

## 跑实验

1. 先读 [test_lab.py](test_lab.py)：每个测试都点名了它保护的契约。
2. 在 [exercise.py](exercise.py) 里实现 `pass_at_k(n, c, k)`。
3. 用你的实现跑测试：

```bash
python scripts/check.py 62-pass-at-k --exercise
```

4. 和参考实现对比：

```bash
python scripts/check.py 62-pass-at-k
```

第二条命令用 [solution.py](solution.py) 跑同一套测试。

## 实验之后

- 读 [DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md)，它是本章的进阶 companion。
- 继续[第 63 课，MaxSim](../63-maxsim/README.zh-CN.md)。

## 文件

- [TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)——完整章节，从这里开始。
- [exercise.py](exercise.py)——实验：实现 pass@k 估计量。
- [solution.py](solution.py)——参考实现。
- [test_lab.py](test_lab.py)——你的实现必须通过的测试。
- [DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md)——进阶阅读：组合数学、估计量、相关性和分层实验。
