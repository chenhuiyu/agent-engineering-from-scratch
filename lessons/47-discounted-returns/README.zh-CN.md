<!-- landing-page -->
# 折扣回报与终态掩码

[English](README.md) · [课程主页](../../README.zh-CN.md) · [前置知识](../18-sampling/README.zh-CN.md)

> **读完整教材：[TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)** —— 完整的教材正文，包括引入故事、概念定义、手算例子、代码逐行讲解、失效模式、数学推导，以及带完整解答的习题 Q1–Q5。

**L5 · 90–180 分钟 · Python 3.11+ 标准库**

## 学什么

- 一个数怎么给整个未来打分：折扣回报。
- 终态掩码：一集在哪里结束，下一集从哪里开始。
- 自举值：采样被时间上限截断时怎么办。
- 倒序扫描：回报为什么要倒着算。
- 折扣因子作为时间范围旋钮：一个决定按多远的未来来评判。

## 需要什么

- Python 3.11 或更新，只用标准库。
- 不需要 GPU、API key、账号和联网。
- 一个终端和一个文本编辑器。
- 约 90–180 分钟，含练习。

## 本课的位置

- 基于：[第 18 课，采样](../18-sampling/README.zh-CN.md)。
- 通向：[第 48 课，广义优势估计](../48-gae/README.zh-CN.md)，它把这些回报变成优势。
- 在教材的弧线里，这是 RL 训练数学三章里的第一章：回报（47）、优势（48），然后是 PPO 目标（49）和 DPO 损失（50）。

## 学完标准

- 实验测试全部通过（见下）。
- 不看表，能手算本章的 worked 例子。
- 能用自己的话说清真正的终态和时间上限截断的区别，以及两者对回报分别做了什么。
- 能说出朴素后缀求和与倒序扫描的开销区别，以及为什么应该实现后者。

## 跑实验

1. 先读 [test_lab.py](test_lab.py)：每个测试都写明了它保护的是哪条契约。
2. 在 [exercise.py](exercise.py) 里实现 `returns(rewards, done, gamma, bootstrap=0)`。
3. 用你的实现跑测试：

```bash
python scripts/check.py 47-discounted-returns --exercise
```

4. 和参考实现对照：

```bash
python scripts/check.py 47-discounted-returns
```

第二条命令用 [solution.py](solution.py) 跑同一套测试。

## 实验之后

- 读 [DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md)，这是本章的进阶研读。
- 继续[第 48 课，广义优势估计](../48-gae/README.zh-CN.md)。

## 文件

- [TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md) —— 完整教材正文，从这里开始。
- [exercise.py](exercise.py) —— 实验：实现回报函数。
- [solution.py](solution.py) —— 参考实现。
- [test_lab.py](test_lab.py) —— 你的实现必须通过的测试。
- [DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md) —— 进阶研读：终态语义与截断偏差的分层实验。

## 主要阅读

- https://www.andrew.cmu.edu/course/10-703/textbook/BartoSutton.pdf
