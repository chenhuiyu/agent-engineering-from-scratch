<!-- landing-page -->
# SLO 错误预算与 burn rate

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../15-observability/README.zh-CN.md)

> **读完整章节：[TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)**——完整的教材式讲解，包括故事、定义、worked example、逐行代码讲解、失败模式、推导，以及带完整解答的练习题 Q1–Q5。

**L4 · 90–180 分钟 · Python 3.11+ 标准库**

## 你会学到什么

- 为什么 SLO 是一个预算，不是一个阈值：每个窗口里允许确定数量的失败。
- burn rate 作为速度表：观测错误率除以允许错误率。
- 为什么单独的 burn rate 不是倒计时，持续时间和窗口如何把它变成损害。
- 多窗口告警：一个快窗口做检测，一个慢窗口做确认，再加一个最小请求数下限。
- 为什么可用性、正确性和延迟需要各自独立的预算和写下来的分母。

## 需要准备什么

- Python 3.11 或更新版本，只用标准库。
- 不需要 GPU、API 密钥、账号，也不需要联网。
- 一个终端和一个文本编辑器。
- 大约 90–180 分钟，包括练习题。

## 本课的位置

- 前置：[第 15 课可观测性](../15-observability/README.zh-CN.md)，以及[第 86 课 McNemar](../86-mcnemar/README.zh-CN.md)，在那里 p 值是问题，在这里 burn rate 才是。
- 后续：[第 88 课公平队列](../88-fair-queue/README.zh-CN.md)，在那里一个预算变成了多方共享的队列。
- 在教材主线里，本章讲对照预算观察一个系统：允许多少、还剩多少、烧得有多快。

## 完成标准

- 所有实验测试通过（见下文）。
- 能手算一个窗口的允许失败数、剩余预算和 burn rate。
- 能用自己的话解释，为什么零请求时的 burn rate 是未定义而不是零。
- 能说清一个 burn rate 什么时候值得寻呼，什么时候值得耸耸肩。

## 跑实验

1. 先读 [test_lab.py](test_lab.py)：每个测试都点名了它所保护的契约。
2. 在 [exercise.py](exercise.py) 里实现 `budget(total, failures, slo)`。
3. 用你的实现跑测试：

```bash
python scripts/check.py 87-error-budget --exercise
```

4. 和参考实现对照：

```bash
python scripts/check.py 87-error-budget
```

第二条命令用同一套测试跑 [solution.py](solution.py)。

## 实验之后

- 读 [DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md)，它是本章的进阶 companion。
- 继续[第 88 课公平队列](../88-fair-queue/README.zh-CN.md)。

## 文件

- [TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)——完整章节，从这里开始。
- [exercise.py](exercise.py)——实验：实现错误预算。
- [solution.py](solution.py)——参考实现。
- [test_lab.py](test_lab.py)——你的实现必须通过的测试。
- [DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md)——进阶阅读：多窗口告警、窗口设计和分层研究实验。
