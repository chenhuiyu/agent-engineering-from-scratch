# GRPO 组相对优势

<!-- landing-page -->

[English](README.md) · [上一课](../50-dpo-loss/README.zh-CN.md) · [课程主页](../../README.zh-CN.md) · [下一课](../52-reinforce-bandit/README.zh-CN.md)

**难度：** L5 · **建议时间：** 90–180 分钟 · **前置：** 第 48–49 课，尤其是优势估计（第 48 课）与 PPO 目标（第 49 课）

## 读完整教材

先读这里：**[完整教材（中文）](TEXTBOOK.zh-CN.md)**——书式长篇：从同一道题的四次尝试讲起，说明一组答案如何成为自己的基线、不再需要单独的 critic，一步一步讲清归一化，跑研究实验看一组多久什么都教不了策略，再讲失效模式、为什么要除以离散程度、更大组的代价、GRPO 与 PPO、RLOO 的对比、五个常见误解，最后是带完整解答的习题 Q1–Q5。([English textbook](TEXTBOOK.md))

学完这一课，你能讲清组相对优势、自己实现它、并判断一组答案什么时候教不了策略——标准见下面的“验收”。

## 学什么

- 组就是自己的基线：平均奖励是期望，离散程度是尺度，不需要单独的 critic。
- 零信号组：答案全都一样好时，策略什么都学不到。
- 归一化的代价：除以离散程度、组大小的成本，以及 GRPO 与 PPO、RLOO 的对比。

![对同一个提示采样多个回答，算出组的均值和标准差，再把每个奖励归一化成相对优势](../../docs/diagrams/textbook/51-concept.zh-CN.svg)
*图：提供基线的是组，不是一个单独的价值模型——每个答案都和自己的同伴比较。*

## 动手实验

在 [exercise.py](exercise.py) 里实现 `advantages(rewards, eps=1e-8)`，针对非空有限奖励组。先阅读[测试](test_lab.py)，写下输入、输出、不变量和错误路径，再独立完成[练习代码](exercise.py)，不要先复制答案。本实验仅计算优势，不包含完整 GRPO 的裁剪目标、token mask 和参考 KL。

```bash
# 在仓库根目录运行——先跑参考检查
python scripts/check.py 51-grpo-advantages
# 再用验收测试检查你自己的实现
python scripts/check.py 51-grpo-advantages --exercise
```

完成后对照[参考实现](solution.py)，解释每个分支存在的原因。再运行 [research.py](research.py) 里的研究实验：它扫组大小与成功概率，度量一组多久完全没有信号。

**进阶作业：** 比较总体/样本标准差、组大小 2/8/32 和全零奖励组，区分 Prompt 级与 token 级加权。固定种子、输入及预算，先定义基线和成功指标；记录失败样本与所有版本。

## 验收

- [ ] 能讲清关键思想及其取舍。
- [ ] 自己的实现通过全部测试。
- [ ] 补充了边界反例，并尝试了进阶作业。
- [ ] 能手算推导本章例子，并写出可复现的实验报告。
- [ ] 能说清离生产部署还缺什么。

## 链接

- **教材：** [中文](TEXTBOOK.zh-CN.md) · [English](TEXTBOOK.md)
- **实验：** [练习](exercise.py) · [参考实现](solution.py) · [测试](test_lab.py) · [研究代码](research.py)
- **更多：** [进阶研读](DEEP_DIVE.zh-CN.md) · [研究笔记本](research.ipynb)
- **延伸学习：** [GRPO 论文](https://arxiv.org/abs/2402.03300)
