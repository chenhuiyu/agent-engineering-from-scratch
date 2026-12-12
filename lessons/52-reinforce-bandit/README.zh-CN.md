<!-- landing-page -->
# REINFORCE 与老虎机：从一次采样动作中学习

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../47-discounted-returns/README.zh-CN.md)

> **读完整章节：[TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)**——完整的教材式讲解，包括故事、定义、手算训练轨迹、逐行代码讲解、失败模式、推导，以及带完整解答的练习题 Q1–Q5。

**L5 · 90–150 分钟 · Python 3.11+ 标准库**

## 你会学到什么

- 一次采样动作如何教会策略：得分函数梯度估计量。
- 为什么期望更新有一个精确的闭式解，以及为什么单次采样本身几乎没用。
- 基线的作用：它改变更新的方差，不改变均值。
- 哪个常数基线能把这个奖励的方差完全清零——以及它为什么会随着策略移动而不再最优。
- 为什么依赖于采样动作的基线是一种偏差，而不是基线。

## 需要准备什么

- Python 3.11 或更新版本，只用标准库。
- 不需要 GPU、API 密钥、账号，也不需要联网。
- 一个终端和一个文本编辑器。
- 大约 90–150 分钟，包括练习题。

## 本课的位置

- 前置：[第 47 课折扣回报](../47-discounted-returns/README.zh-CN.md)，回报在那里第一次成为策略要最大化的东西。
- 后续：[第 53 课束搜索](../53-beam-search/README.zh-CN.md)，采样在那里让位于序列上的规划。
- 在教材主线里，这是“从奖励中学习策略”的第一章：本课讲估计量（52），下一课讲模型可用时替代采样的搜索（53）。

## 完成标准

- 所有实验测试通过（见下文）。
- 不跑代码，能从种子出发手算 `train` 的三步。
- 能证明常数基线不改变期望更新，并找出在某个冻结概率处让方差为零的基线。
- 能说清基线什么时候有帮助，什么时候只是在挪动噪声。

## 跑实验

1. 先读 [test_lab.py](test_lab.py)：每个测试都点名了它所保护的契约。
2. 在 [exercise.py](exercise.py) 里实现 `train(seed, steps, lr, baseline=0)`。
3. 用你的实现跑测试：

```bash
python scripts/check.py 52-reinforce-bandit --exercise
```

4. 和参考实现对照：

```bash
python scripts/check.py 52-reinforce-bandit
```

第二条命令用同一套测试跑 [solution.py](solution.py)。

## 实验之后

- 读 [DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md)，它是本章的进阶 companion。
- 继续[第 53 课束搜索](../53-beam-search/README.zh-CN.md)。

## 文件

- [TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)——完整章节，从这里开始。
- [exercise.py](exercise.py)——实验：实现 REINFORCE 更新。
- [solution.py](solution.py)——参考实现。
- [test_lab.py](test_lab.py)——你的实现必须通过的测试。
- [DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md)——进阶阅读：精确方差公式、依赖于动作的基线陷阱和分层研究实验。
