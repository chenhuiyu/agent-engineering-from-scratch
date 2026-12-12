<!-- landing-page -->
# 广义优势估计 GAE

[English](README.md) · [课程主页](../../README.zh-CN.md) · [前置知识](../47-discounted-returns/README.zh-CN.md)

> **读完整教材：[TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)** —— 完整的教材正文，包括引入故事、概念定义、手算例子、代码逐行讲解、失效模式、数学推导，以及带完整解答的习题 Q1–Q5。

**L5 · 90–180 分钟 · Python 3.11+ 标准库**

## 学什么

- TD 残差：某一步的意外，以及它怎么评判一个动作。
- 优势：意外的加权和，以及它是拿来干什么的。
- Lambda：在信任价值函数和信任采样未来之间的旋钮。
- 终态掩码：为什么下一集的价值绝不能漏进来。
- 望远镜恒等式：优势怎么连回折扣回报。

## 需要什么

- Python 3.11 或更新，只用标准库。
- 不需要 GPU、API key、账号和联网。
- 一个终端和一个文本编辑器。
- 约 90–180 分钟，含练习。

## 本课的位置

- 基于：[第 47 课，折扣回报](../47-discounted-returns/README.zh-CN.md)。
- 通向：[第 49 课，PPO 目标](../49-ppo-objective/README.zh-CN.md)，它把这些优势变成策略更新。
- 在教材的弧线里，这是 RL 训练数学三章里的第二章：回报（47）、优势（48），然后是 PPO 目标（49）和 DPO 损失（50）。

## 学完标准

- 实验测试全部通过（见下）。
- 不看表，能手算本章的 worked 例子。
- 能用自己的话说清 lambda 从 0 变到 1 时发生了什么变化，以及付出了什么代价。
- 能说出 values 列表为什么比 rewards 列表长一个，以及忘了终态掩码会出什么问题。

## 跑实验

1. 先读 [test_lab.py](test_lab.py)：每个测试都写明了它保护的是哪条契约。
2. 在 [exercise.py](exercise.py) 里实现 `gae(rewards, values, done, gamma, lam)`。
3. 用你的实现跑测试：

```bash
python scripts/check.py 48-gae --exercise
```

4. 和参考实现对照：

```bash
python scripts/check.py 48-gae
```

第二条命令用 [solution.py](solution.py) 跑同一套测试。

## 实验之后

- 读 [DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md)，这是本章的进阶研读。
- 继续[第 49 课，PPO 目标](../49-ppo-objective/README.zh-CN.md)。

## 文件

- [TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md) —— 完整教材正文，从这里开始。
- [exercise.py](exercise.py) —— 实验：实现 GAE。
- [solution.py](solution.py) —— 参考实现。
- [test_lab.py](test_lab.py) —— 你的实现必须通过的测试。
- [DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md) —— 进阶研读：偏差–方差取舍，以及对带噪声的价值估计器扫 lambda 的分层实验。

## 主要阅读

- https://arxiv.org/abs/1506.02438
