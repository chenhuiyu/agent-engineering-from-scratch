<!-- landing-page -->
# 流式停止序列检测

[English](README.md) · [正文](TEXTBOOK.zh-CN.md) · [进阶研读](DEEP_DIVE.zh-CN.md) · [课程首页](../../README.zh-CN.md)

**L1 · 90–180 分钟 · Python 3.11+ 标准库**

**从这里开始：** 完整的书式章节是 [TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)。它手算了一个跨过块边界的停用序列，证明了缓冲区上界，最后给出五道带完整解答的练习。本页只是着陆页：学什么、实验怎么跑、文件在哪里。

## 学什么

- 怎么在一串固定的停用序列处结束流式输出。
- 为什么停用序列会跨过块边界，以及为什么按块搜索会错过它。
- 缓冲区是怎么扣下那些还可能变成停用的 token 的。
- 流结束、没有停用的时候，部分匹配会怎么样。
- 为什么找到停用之后什么都不能再读。
- 匹配的成本怎么随流扩展，失效表会改变什么。

## 学完能做到

- 对一条很小的流一个 token 一个 token 地追踪缓冲区，给出输出和标志。
- 用一句话解释为什么还可能变成停用的 token 必须扣下来。
- 实现收集器和它的守卫子句，让它们通过实验测试。
- 说出缓冲区上界，以及它对内存和延迟意味着什么。
- 枚举一条短流的所有块切分，说明结果永远不变。
- 说出匹配器保证的一件事和它不保证的一件事。
- 解释流结束时刷出是做什么的，没有它会出什么问题。
- 说出最早匹配规则，以及一次更晚的匹配为什么会让停用文本漏出来。

## 怎么读正文

第一遍：正文 1–4 节，然后做 `exercise.py` 里的实验。读完这一遍，你会手算一个跨过块边界的停用序列，也会在代码里算出来。

第二遍：5–9 节，然后读进阶研读。6、8 两节的数学，是代码长成这样的原因。

## 实验怎么跑

先在 [exercise.py](exercise.py) 里动手，再对照 [solution.py](solution.py) 检查。测试在 [test_lab.py](test_lab.py) 里。

```bash
python scripts/check.py 69-stop-sequences --exercise
python scripts/check.py 69-stop-sequences
```

第一条命令用 `exercise.py` 里的实现跑测试，第二条用 `solution.py` 里的参考实现跑测试。两条都应该通过。

## 文件

- [TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md) — 完整章节：算过的例子、推导、带解答的练习。
- [exercise.py](exercise.py) — 实验：实现流式收集器。
- [solution.py](solution.py) — 参考实现。
- [test_lab.py](test_lab.py) — 你的实现必须通过的测试。
- [DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md) — 进阶阅读：跨流边界的在线匹配。

## 前置知识

第 1–4 课和第 19 课，尤其是流式处理（第 19 课）。不需要 GPU、API 密钥和外部包：实验只用 Python 标准库。

## 下一步

做完实验，读[进阶研读](DEEP_DIVE.zh-CN.md)。第 70 课从停下流转向看着流：怎么分辨一条活的流和一条卡住的流，以及 token 不再来的时候该怎么办。
