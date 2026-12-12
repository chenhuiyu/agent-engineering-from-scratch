<!-- landing-page -->
# 有限语言约束解码

[English](README.md) · [正文](TEXTBOOK.zh-CN.md) · [进阶研读](DEEP_DIVE.zh-CN.md) · [课程首页](../../README.zh-CN.md)

**L2 · 90–180 分钟 · Python 3.11+ 标准库**

**从这里开始：** 完整的书式章节是 [TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)。它对一个很小的语言手算了一遍，推导了掩码，最后给出五道带完整解答的练习。本页只是着陆页：学什么、实验怎么跑、文件在哪里。

## 学什么

- 对任意前缀，判断哪些 token 还能通向一个合法输出。
- 掩码和重归一化怎么把模型的分布变成只采样合法续写的分布。
- 序列结束 token 是什么意思，什么时候允许停下。
- 怎么处理死胡同：一个没有任何合法输出能扩展的前缀。
- 为什么采样前掩码和事后修复输出是不一样的。
- 掩码的成本怎么随语言大小扩展，trie 会改变什么。

## 学完能做到

- 对一个很小的有限语言手算允许的下一个 token 集合，包括允许停下的情况和什么都不允许的情况。
- 用一句话解释为什么掩码必须在采样之前应用。
- 实现允许下一个 token 的函数和它的守卫子句，让它们通过实验测试。
- 说清楚允许集合为空时运行时应该做什么，以及永远不能悄悄做什么。
- 从扩展规律上比较朴素扫描和 trie 查询。
- 说出约束解码保证的一件事和它不保证的一件事。
- 算出一个小语言的续写个数，说出它对这门语言说明了什么。
- 手算重归一化，检查概率加起来仍然等于一。

## 怎么读正文

第一遍：正文 1–4 节，然后做 `exercise.py` 里的实验。读完这一遍，你会有一个能跑的允许下一个 token 的函数，也会对它哪里会出错有一个具体的感觉。

第二遍：5–9 节，然后读进阶研读。6、8 两节的数学，是代码长成这样的原因。

## 实验怎么跑

先在 [exercise.py](exercise.py) 里动手，再对照 [solution.py](solution.py) 检查。测试在 [test_lab.py](test_lab.py) 里。

```bash
python scripts/check.py 64-constrained-decoding --exercise
python scripts/check.py 64-constrained-decoding
```

第一条命令用 `exercise.py` 里的实现跑测试，第二条用 `solution.py` 里的参考实现跑测试。两条都应该通过。

## 文件

- [TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md) — 完整章节：算过的例子、推导、带解答的练习。
- [exercise.py](exercise.py) — 实验：实现允许下一个 token 的函数。
- [solution.py](solution.py) — 参考实现。
- [test_lab.py](test_lab.py) — 你的实现必须通过的测试。
- [DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md) — 进阶阅读：前缀合法性、语法和语义检查。

## 前置知识

第 1–4 课，尤其是大模型基础（第 4 课）。不需要 GPU、API 密钥和外部包：实验只用 Python 标准库。

## 下一步

做完实验，读[进阶研读](DEEP_DIVE.zh-CN.md)。第 65 课从挑选 token 转向挑选 token 本身：字节对编码是怎么学出词表、让掩码以后去约束的。

## 主要读物

- https://arxiv.org/abs/2312.07104
