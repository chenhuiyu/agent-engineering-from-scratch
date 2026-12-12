<!-- landing-page -->
# 独立验证器驱动 Best-of-N

[English](README.md) · [课程主页](../../README.md) · [前置知识](../75-self-consistency/README.zh-CN.md)

> **读完整章节：[TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)**——完整的教材式讲解，包括故事引入、定义、worked example、逐行代码讲解、失败模式、推导，以及带完整解答的习题 Q1–Q5。

**L5 · 90–180 分钟 · Python 3.11+ 标准库**

## 你会学到什么

- 如何在硬预算下，从候选流里选出验证器分数最高的那个。
- 为什么预算限制了选择器能看到的东西，预算之外的分数为什么永远不被检查。
- oracle 上限是什么，它和选择器之间的差距如何定义验证器 regret，什么时候问题出在池子。
- 为什么带噪声分数的最大值随 N 增长，哪怕真实质量并没有增长。
- 如何诚实地报告选择：选中准确率、oracle、regret 和成本。

## 需要准备什么

- Python 3.11 或更新版本，只用标准库。
- 不需要 GPU、API key、账号和联网。
- 一个终端和一个文本编辑器。
- 大约 90–180 分钟，含习题。

## 这节课的位置

- 前置：[第 62 课，pass@k](../62-pass-at-k/README.zh-CN.md)，它度量 oracle 上限；以及[第 75 课，self-consistency](../75-self-consistency/README.zh-CN.md)，它投票而不是打分。
- 后续：[第 77 课，A\* 图搜索](../77-a-star/README.zh-CN.md)，选择在那里变成图里的一条路径。
- 在教材主线里，这是采样与选择三章的第三章：第 62 课度量池子，第 75 课对池子投票，本章用验证器从池子里挑（76）。

## 学完的标准

- 全部实验测试通过（见下）。
- 你能追踪两个候选在预算为 1 和 2 时的选择，并解释答案为什么不一样。
- 你能算出 p = 0.3、N = 4 时 oracle 的成功率和首选验证器的 regret。
- 你能解释预算之外的 NaN 为什么永远不报错。
- 你能说清上升的选中分数什么时候有意义，什么时候只说明 N 变大了。

## 跑实验

1. 先读 [test_lab.py](test_lab.py)：每个测试都点名了它保护的契约。
2. 在 [exercise.py](exercise.py) 里实现 `select(candidates, budget)`。
3. 用你的实现跑测试：

```bash
python scripts/check.py 76-best-of-n --exercise
```

4. 和参考实现对比：

```bash
python scripts/check.py 76-best-of-n
```

第二条命令用 [solution.py](solution.py) 跑同一套测试。

## 实验之后

- 读 [DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md)，它是本章的进阶 companion。
- 继续[第 77 课，A\* 图搜索](../77-a-star/README.zh-CN.md)。

## 文件

- [TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)——完整章节，从这里开始。
- [exercise.py](exercise.py)——实验：实现带预算的选择器。
- [solution.py](solution.py)——参考实现。
- [test_lab.py](test_lab.py)——你的实现必须通过的测试。
- [DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md)——进阶阅读：次序统计量、验证器选择偏差和分层实验。
