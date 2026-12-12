<!-- landing-page -->
# 信息论：熵、交叉熵与 KL 散度的方向

[English](README.md) · [前置课](../66-masked-nll/README.zh-CN.md) · [课程首页](../../README.zh-CN.md) · [下一课](../68-cosine-geometry/README.zh-CN.md)

**级别：** 核心 · **建议用时：** 90–180 分钟 · **前置知识：** 第 49 课和第 66 课，尤其是 PPO 目标函数（第 49 课）和掩码 NLL（第 66 课）

## 阅读完整章节

从这里开始：**[完整教材：信息论——熵、交叉熵与 KL 散度的方向](TEXTBOOK.zh-CN.md)**——完整的书式章节。从两个天气预报员出发，一个有信心、一个对冲，定义本章立足的五个概念（分布、熵、交叉熵、KL 散度、支撑集），手算熵和两个方向的 KL，证明 KL 永远不为负，走通温度和轨迹的链式法则，最后是练习与完整解答。（[English textbook](TEXTBOOK.md)）

学完这一课，你能手算也能用代码算出熵和 KL 散度，并准确说出 KL 为什么不对称——见下面的“完成标准”。先提醒一句：KL 有方向，用错分布的代价取决于你用的是哪个方向。

第一遍读 1–4 节，然后做实验；第二遍读 5–9 节，然后读进阶研读——6、8 两节的数学，是第 4 节代码长成这样的原因。

## 你会学到什么

- 熵、交叉熵和 KL 散度怎么组成一个家族。
- KL 散度为什么有方向，每个方向惩罚什么。
- KL 为什么永远不为负，等号在哪里成立。
- 温度对分布的作用，从熵曲线上怎么读出来。
- 链式法则怎么把 KL 散度从单步扩展到整条轨迹。
- 从有限样本估计的分布，为什么报告时要写上样本量。
- nat 和 bit 之间怎么换算，又怎么避免把两者搞混。

## 章节地图

1–4 节从一对分布出发搭建测量；5–6 节讲失败模式和 KL 不为负的证明；7–9 节讲温度、链式法则和从样本估计的成本；10–13 节比较各种比较分布的办法、列出误解、做练习详解、总结。

本章自成一体：每个数都是先手算，再对照代码检查。

## 动手实验

在 [exercise.py](exercise.py) 里实现 `information(p, q)`，返回熵和 KL 散度，并做输入验证。先读 [test_lab.py](test_lab.py)，不抄参考实现，自己实现契约，再对照 [solution.py](solution.py)。只用 Python 3.11+ 标准库。

```bash
# 在仓库根目录运行参考检查
python scripts/check.py 67-information-theory
# 用验收测试检查你的实现
python scripts/check.py 67-information-theory --exercise
```

真实概率为正的地方模型概率为零，KL 散度就是无穷大——而这个无穷大是正确的答案，以值的形式返回，不是错误。

**延伸：** 在固定 Logits 上扫描温度并解释熵曲线，再按第 8 节用直接穷举算两步链式法则 KL，检查两条路是否一致。

## 完成标准

- [ ] 我能解释同一对分布的正向 KL 和反向 KL 为什么是不同的数。
- [ ] 我的实验通过了提供的测试。
- [ ] 我加了一个原创反例，以及一份手推导加可复现实验报告。
- [ ] 我能说出部署到生产还缺什么。
- [ ] 我能用一条对数不等式证明 KL 不为负。

## 链接

- **教材：** [中文](TEXTBOOK.zh-CN.md) · [English](TEXTBOOK.md)
- **实验：** [练习](exercise.py) · [参考实现](solution.py) · [测试](test_lab.py)
- **更多：** [进阶研读](DEEP_DIVE.zh-CN.md)
- **延伸阅读：** [Elements of Information Theory（Cover & Thomas）](https://www.wiley.com/en-us/Elements+of+Information+Theory%2C+2nd+Edition-p-9780471241959)
- **延伸阅读：** [A Mathematical Theory of Communication（Shannon, 1948）](https://people.math.harvard.edu/~ctm/home/text/others/shannon/entropy/entropy.pdf)
