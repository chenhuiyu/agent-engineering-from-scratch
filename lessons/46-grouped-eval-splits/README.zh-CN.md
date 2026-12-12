<!-- landing-page -->
# 评估数据泄漏与分组留出

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../33-paired-evals/README.zh-CN.md)

> **读完整章节：[TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)**——完整的教材式讲解，包括故事、定义、worked example、逐行代码讲解、失败模式、推导，以及带完整解答的练习题 Q1–Q5。

**L5 · 90–150 分钟 · Python 3.11+ 标准库**

## 你会学到什么

- 为什么按行随机划分可能是一次彩排，而不是一次评估。
- 什么是组，以及为什么没有任何组可以横跨训练/测试边界。
- 哈希分配：一种确定性、顺序无关、新组到来时保持稳定的划分。
- 实现的划分能偏离要求的测试比例多远，以及什么时候该审计它。
- 连通分量：按连接行的每一种关系分组，而不只是其中一种。

## 需要准备什么

- Python 3.11 或更新版本，只用标准库。
- 不需要 GPU、API 密钥、账号，也不需要联网。
- 一个终端和一个文本编辑器。
- 大约 90–150 分钟，包括练习题。

## 本课的位置

- 前置：[第 33 课配对评估](../33-paired-evals/README.zh-CN.md)，以及[第 45 课校准](../45-calibration-abstention/README.zh-CN.md)，后者给划分所保护的数字打分。
- 后续：[第 47 课折扣回报](../47-discounted-returns/README.zh-CN.md)，在那里数据终于干净到可以学习了。
- 在教材主线里，这是“信任一个数字”两章中的第二章：给置信度打分（45），然后划分数据，让分数有意义（46）。

## 完成标准

- 所有实验测试通过（见下文）。
- 能手算划分一个分组数据集，并说出哪些组落在测试一边。
- 能用自己的话解释，为什么反转输入顺序什么都不改变。
- 能说清实现的测试比例什么时候是普通运气，什么时候值得审计。

## 跑实验

1. 先读 [test_lab.py](test_lab.py)：每个测试都点名了它所保护的契约。
2. 在 [exercise.py](exercise.py) 里实现 `split(rows, seed, test_fraction)`。
3. 用你的实现跑测试：

```bash
python scripts/check.py 46-grouped-eval-splits --exercise
```

4. 和参考实现对照：

```bash
python scripts/check.py 46-grouped-eval-splits
```

第二条命令用同一套测试跑 [solution.py](solution.py)。

## 实验之后

- 读 [DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md)，它是本章的进阶 companion。
- 继续[第 47 课折扣回报](../47-discounted-returns/README.zh-CN.md)。

## 文件

- [TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)——完整章节，从这里开始。
- [exercise.py](exercise.py)——实验：实现分组划分。
- [solution.py](solution.py)——参考实现。
- [test_lab.py](test_lab.py)——你的实现必须通过的测试。
- [DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md)——进阶阅读：泄露图、分量划分和分层研究实验。
