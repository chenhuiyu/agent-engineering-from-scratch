<!-- landing-page -->
# DPO 成对偏好损失

[English](README.md) · [课程主页](../../README.zh-CN.md) · [前置知识](../49-ppo-objective/README.zh-CN.md)

> **读完整教材：[TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)** —— 完整的教材正文，包括引入故事、概念定义、手算例子、代码逐行讲解、失效模式、数学推导，以及带完整解答的习题 Q1–Q5。

**L5 · 90–180 分钟 · Python 3.11+ 标准库**

## 学什么

- 偏好对：从“要这个，不要那个”里学习。
- Margin：策略喜欢被选回答的程度比参考多多少。
- 参考策略：阻止策略漂移的锚。
- Beta：设定每对数据推多狠的温度。
- 稳定 softplus：朴素形式为什么会溢出，稳定形式为什么不会。

## 需要什么

- Python 3.11 或更新，只用标准库。
- 不需要 GPU、API key、账号和联网。
- 一个终端和一个文本编辑器。
- 约 90–180 分钟，含练习。

## 本课的位置

- 基于：[第 49 课，PPO 目标](../49-ppo-objective/README.zh-CN.md)。
- 通向：[第 51 课，组相对优势](../51-grpo-advantages/README.zh-CN.md)，它把学到的价值基线换成一组采样答案。
- 在教材的弧线里，本章收束 RL 训练数学序列：回报（47）、优势（48）、PPO 目标（49）和 DPO 损失（50）。

## 学完标准

- 实验测试全部通过（见下）。
- 不看表，能手算本章的 worked 例子。
- 能用自己的话说清损失从哪里来，以及参考在其中起什么作用。
- 能说出损失接近零为什么不意味着模型对齐了，以及应该转而去度量什么。

## 跑实验

1. 先读 [test_lab.py](test_lab.py)：每个测试都写明了它保护的是哪条契约。
2. 在 [exercise.py](exercise.py) 里实现 `dpo_loss(chosen, rejected, ref_chosen, ref_rejected, beta)`。
3. 用你的实现跑测试：

```bash
python scripts/check.py 50-dpo-loss --exercise
```

4. 和参考实现对照：

```bash
python scripts/check.py 50-dpo-loss
```

第二条命令用 [solution.py](solution.py) 跑同一套测试。

## 实验之后

- 读 [DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md)，这是本章的进阶研读。
- 继续[第 51 课，组相对优势](../51-grpo-advantages/README.zh-CN.md)。

## 文件

- [TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md) —— 完整教材正文，从这里开始。
- [exercise.py](exercise.py) —— 实验：实现 DPO 损失。
- [solution.py](solution.py) —— 参考实现。
- [test_lab.py](test_lab.py) —— 你的实现必须通过的测试。
- [DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md) —— 进阶研读：用有限差分验证解析梯度、在长度平衡的数据对上扫 beta 的分层实验。

## 主要阅读

- https://arxiv.org/abs/2305.18290
