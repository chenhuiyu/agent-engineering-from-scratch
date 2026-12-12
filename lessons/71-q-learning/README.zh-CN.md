<!-- landing-page -->
# Q 学习：从经验中学习价值，而不是从地图中

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../70-value-iteration/README.zh-CN.md)

**L5 · 90–180 分钟 · Python 3.11+ 标准库**

> **从这里开始：** 完整章节在 [TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)（[English](TEXTBOOK.md)）。本页只是着陆页：学什么、实验怎么跑、怎样算学完。

## 学什么

- 一条采样到的转移如何更新一个动作价值。
- 为什么目标用最好的下一动作，而不是实际采取的那个。
- 终止转移时有什么变化，时限截断又不是什么。
- 为什么目标里的最大值会系统性高估，以及怎么修正它。

## 学完标准

- 能手算一次 Q 学习更新，终止和非终止都会。
- 能在同一条转移上解释 Q 学习与 SARSA 的区别。
- 能说出收敛条件，并指出你的实现违反了其中哪一条。
- `python scripts/check.py 71-q-learning --exercise` 通过。

## 实验怎么跑

```bash
python scripts/check.py 71-q-learning --exercise
python scripts/check.py 71-q-learning
```

- 先读 [test_lab.py](test_lab.py)：它是契约。
- 在 [exercise.py](exercise.py) 里实现更新。
- 把你的实现与 [solution.py](solution.py) 里的参考实现对照。
- 本课没有 `research.py`；手算数字都在 [TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md) 里。

## 文件

- [TEXTBOOK.md](TEXTBOOK.md) · [TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)——完整章节，双语。
- [exercise.py](exercise.py)——要实现的实验。
- [solution.py](solution.py)——参考实现。
- [test_lab.py](test_lab.py)——你的实现必须通过的测试。
- [DEEP_DIVE.md](DEEP_DIVE.md) · [DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md)——异策略目标、探索与修正高估的 Double Q 方法。

## 学习计划

- 第一遍：读 [TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md) 第 1–4 节，然后做实验。
- 第二遍：读第 5–9 节，再读 [DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md)。
- 自己试过实验之前，不要先看参考实现。
- 读的时候保持实验终端打开：每个手算数字都能用几行代码重新验证。

## 排错

- 如果 `--exercise` 第一次运行就失败，检查你是否在仓库根目录下运行。
- 如果测试以 `ValueError` 失败，读这条消息：它会说出是哪条守卫抓住了输入。
- 如果完整检查失败但 `--exercise` 通过，把你的实现与 [solution.py](solution.py) 逐行对照。
- 不要为了让测试通过而改 [solution.py](solution.py) 或 [test_lab.py](test_lab.py)。

## 延伸阅读

- https://www.andrew.cmu.edu/course/10-703/textbook/BartoSutton.pdf

## 下一步

学完本课，读[第 74 课](../74-ucb/README.zh-CN.md)：如何决定下一步尝试什么，好让 Q 学习需要的访问真正发生。

