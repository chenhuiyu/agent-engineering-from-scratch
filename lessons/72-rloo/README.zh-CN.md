<!-- landing-page -->
# RLOO：把自己的奖励排除在外的基线

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../51-grpo-advantages/README.zh-CN.md)

> **读完整章节：[TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)**——完整的教材式讲解，包括故事、定义、手算优势、逐行代码讲解、失败模式、推导，以及带完整解答的练习题 Q1–Q5。

**L5 · 90–150 分钟 · Python 3.11+ 标准库**

## 你会学到什么

- 留一基线如何把每个样本和它所在组里的其他样本比较。
- 为什么 RLOO 优势是中心化奖励乘以一个由组大小决定的因子——更大，不是更小。
- 为什么包含均值中心化把梯度缩小了一个由组大小决定的固定比例，以及测量结果如何证明这一点。
- 为什么 RLOO 在组为四时降低方差、在组为二时让方差翻倍。
- 为什么相关的回答会让估计量坍缩到恰好为零。

## 需要准备什么

- Python 3.11 或更新版本，只用标准库。
- 不需要 GPU、API 密钥、账号，也不需要联网。
- 一个终端和一个文本编辑器。
- 大约 90–150 分钟，包括练习题。

## 本课的位置

- 前置：[第 51 课 GRPO 优势](../51-grpo-advantages/README.zh-CN.md)，组优势在那里第一次出现；以及[第 52 课 REINFORCE](../52-reinforce-bandit/README.zh-CN.md)，得分函数估计量在那里推导出来。
- 后续：[第 73 课奖励审计](../73-reward-audit/README.zh-CN.md)，比较在那里遇到被比较的奖励。
- 在教材主线里，这是讲组基线的一章：第 52 课的估计量从一次采样中学习，第 72 课的基线比较一组样本。

## 完成标准

- 所有实验测试通过（见下文）。
- 不跑代码，能手算奖励 0、1、2 的 RLOO 优势。
- 能从定义出发推导缩放因子和包含均值的偏差比例。
- 能说清 RLOO 什么时候有帮助，什么时候比不用基线付出更多方差。

## 跑实验

1. 先读 [test_lab.py](test_lab.py)：每个测试都点名了它所保护的契约。
2. 在 [exercise.py](exercise.py) 里实现 `rloo(rewards)`。
3. 用你的实现跑测试：

```bash
python scripts/check.py 72-rloo --exercise
```

4. 和参考实现对照：

```bash
python scripts/check.py 72-rloo
```

第二条命令用同一套测试跑 [solution.py](solution.py)。

## 实验之后

- 读 [DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md)，它是本章的进阶 companion。
- 继续[第 73 课奖励审计](../73-reward-audit/README.zh-CN.md)。

## 文件

- [TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)——完整章节，从这里开始。
- [exercise.py](exercise.py)——实验：实现留一基线。
- [solution.py](solution.py)——参考实现。
- [test_lab.py](test_lab.py)——你的实现必须通过的测试。
- [DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md)——进阶阅读：依赖代数、相关组失败和分层研究实验。
