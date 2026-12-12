<!-- landing-page -->
# UCB：探索你不确定的东西

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../52-reinforce-bandit/README.zh-CN.md)

**L5 · 90–180 分钟 · Python 3.11+ 标准库**

> **从这里开始：** 完整章节在 [TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)（[English](TEXTBOOK.md)）。本页只是着陆页：学什么、实验怎么跑、怎样算学完。

## 学什么

- 如何给每个选项打分：平均值加一个不确定性奖励。
- 为什么平均值更低的选项仍然可能是正确的选择。
- 为什么奖励随证据积累而缩小，以及为什么探索永不停止。
- 对数遗憾保证什么时候成立，什么时候垮掉。

## 学完标准

- 能为一组新的计数手算 UCB 指数。
- 能解释为什么没试过的选项永远先试。
- 能说出最好选项在中途变化时会坏掉什么。
- `python scripts/check.py 74-ucb --exercise` 通过。

## 实验怎么跑

```bash
python scripts/check.py 74-ucb --exercise
python scripts/check.py 74-ucb
```

- 先读 [test_lab.py](test_lab.py)：它是契约。
- 在 [exercise.py](exercise.py) 里实现选择。
- 把你的实现与 [solution.py](solution.py) 里的参考实现对照。
- 本课没有 `research.py`；手算数字都在 [TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md) 里。

## 文件

- [TEXTBOOK.md](TEXTBOOK.md) · [TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)——完整章节，双语。
- [exercise.py](exercise.py)——要实现的实验。
- [solution.py](solution.py)——参考实现。
- [test_lab.py](test_lab.py)——你的实现必须通过的测试。
- [DEEP_DIVE.md](DEEP_DIVE.md) · [DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md)——遗憾论证、滑动窗口变体、与 epsilon-贪心带种子的比较。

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

学完本课，回到[第 71 课](../71-q-learning/README.zh-CN.md)：UCB 是提供 Q 学习所需访问量的探索规则。

