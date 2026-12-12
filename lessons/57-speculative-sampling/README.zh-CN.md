# 推测采样的分布修正

<!-- landing-page -->

[English](README.md) · [上一课](../56-prefix-cache/README.zh-CN.md) · [课程主页](../../README.zh-CN.md) · [下一课](../58-continuous-batching/README.zh-CN.md)

**难度：** L5（进阶） · **建议时间：** 90–180 分钟 · **前置：** [第 18 课（采样）](../18-sampling/README.zh-CN.md) · **环境：** Python 3.11+ 标准库

## 读完整教材

先读这里：**[完整教材（中文）](TEXTBOOK.zh-CN.md)**——书式长篇：从一个过于积极的草稿讲起，把两个分布拆成接受、拒绝、残差三个量，完整手算一个例子，证明接受质量加残差严格等于目标，再测四个草稿的接受率，逐行讲代码，最后问草稿从一个 token 扩到一个块时，接受率能买到什么。结尾是五个误解，以及带完整解答的 Q1–Q5 习题。([English textbook](TEXTBOOK.md))

学完这一课，你能讲清草稿错了为什么不影响目标分布、自己实现修正，并判断推测采样什么时候真的有用——标准见下面的“验收”。

![三个步骤：从 q 抽样，以 min(1, p/q) 的概率接受，拒绝时从残差采样](../../docs/diagrams/textbook/57-concept.zh-CN.svg)
*图：修正流程——从草稿 q 抽样，以 min(1, p/q) 的概率接受，拒绝时从残差采样。*

## 动手实验

在 [exercise.py](exercise.py) 里实现 `correction(p, q)`：返回未归一化的接受质量和残差，非法分布抛 `ValueError`。先读 [test_lab.py](test_lab.py)，独立实现契约，再对照 [solution.py](solution.py)。这是单 token 解析实验，不实现多 token 草稿验证或真实加速。

```bash
# 在仓库根目录运行——先跑参考检查
python scripts/check.py 57-speculative-sampling
# 再用验收测试检查你自己的实现
python scripts/check.py 57-speculative-sampling --exercise
```

完成后对照 [solution.py](solution.py)，解释每个分支存在的原因。

**进阶作业：** 从修正后的混合分布采样，与目标频率及置信区间比较，测草稿散度增加时的接受率。扩到两步条件树，枚举序列 oracle。

再跑 [research.py](research.py) 里的实验：固定种子、输入及预算，先定义基线和成功指标再比较，记录失败样本与所有版本。

## 验收

- [ ] 能讲清接受质量加残差为什么严格等于目标。
- [ ] `correction(p, q)` 通过所给测试。
- [ ] 补充一个自己想的边界反例，并提交手算推导及可复现实验报告。
- [ ] 能解释时间/空间复杂度、假设与生产缺口。

## 链接

- **教材：** [中文](TEXTBOOK.zh-CN.md) · [English](TEXTBOOK.md)
- **实验：** [练习](exercise.py) · [参考实现](solution.py) · [测试](test_lab.py) · [研究代码](research.py)
- **更多：** [进阶研读](DEEP_DIVE.zh-CN.md) · [研究笔记本](research.ipynb)
- **延伸学习：** [推测解码论文](https://arxiv.org/abs/2211.17192)
