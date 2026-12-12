<!-- landing-page -->
# 价值迭代：先规划，再行动

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../47-discounted-returns/README.zh-CN.md)

**L5 · 90–180 分钟 · Python 3.11+ 标准库**

> **从这里开始：** 完整章节在 [TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)（[English](TEXTBOOK.md)）。本页只是着陆页：学什么、实验怎么跑、怎样算学完。

## 学什么

- 模型已知时，如何算出有限 MDP 里每个状态的最优价值。
- 为什么折扣因子同时决定价值的大小和收敛所需的扫描次数。
- 如何读残差，并知道什么时候停止扫描。
- 什么时候用模型做规划是对的，什么时候它会悄悄失效。

## 学完标准

- 能为新的折扣因子手算自环价值。
- 能解释为什么每次扫描都把误差乘以折扣因子。
- 能说出基于残差的停止规则，以及忽略它会发生什么。
- `python scripts/check.py 70-value-iteration --exercise` 通过。

## 实验怎么跑

```bash
python scripts/check.py 70-value-iteration --exercise
python scripts/check.py 70-value-iteration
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
- [DEEP_DIVE.md](DEEP_DIVE.md) · [DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md)——收缩证明、基于残差的停止规则、扫描次数实验。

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

学完本课，读[第 71 课](../71-q-learning/README.zh-CN.md)：同样的 Bellman 思想，改从采样到的转移中学习，而不是用已知模型。

