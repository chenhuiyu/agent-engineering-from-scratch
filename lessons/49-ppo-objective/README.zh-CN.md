# PPO 裁剪代理目标

<!-- landing-page -->

[English](README.md) · [上一课](../48-gae/) · [课程主页](../../README.zh-CN.md) · [下一课](../50-dpo-loss/)

**难度：** 核心课 · **建议时间：** 90–180 分钟 · **前置：** 第 47–48 课，尤其是优势估计（第 48 课）

## 读完整教材

先读这里：**[完整教材（中文）](TEXTBOOK.zh-CN.md)**——书式长篇：从一次把好好的聊天机器人训坏的更新讲起，讲清本章立足的五个概念（策略、旧策略、优势、重要性比率、裁剪范围），一个情况一个情况地搭起裁剪目标，解释为什么 min 会随优势的符号翻转，再讲几何与数学、PPO 与 TRPO 及朴素策略梯度的对比，最后是带完整解答的习题。([English textbook](TEXTBOOK.md))

学完这一课，你能手算也能用代码算出裁剪目标，并准确说出哪种符号组合最容易让人栽跟头——标准见下面的“验收”。先提醒一句：裁剪不保证 KL 有界或单调改进。

第一遍读 1–4 节，然后做实验；第二遍读 5–9 节，再跑研究实验——6、8 两节的数学，是第 4 节代码长成这样的原因。

![从旧动作概率到裁剪替代目标的三步流程](../../docs/diagrams/textbook/49-concept.zh-CN.svg)
*图 49.1：旧策略与新策略的动作概率变成比率，比率遇到带符号的优势，得到裁剪替代目标——优势的符号决定裁剪的哪一端起作用。*

## 动手实验

在 [exercise.py](exercise.py) 里实现 `objective(ratio, advantage, epsilon)`，返回需要最大化的标量目标，并验证输入。先读 [test_lab.py](test_lab.py)，不要先复制参考实现，再对照 [solution.py](solution.py)。只需 Python 3.11+ 标准库。

```bash
# 在仓库根目录运行——先跑参考检查
python scripts/check.py 49-ppo-objective
# 再用验收测试检查你自己的实现
python scripts/check.py 49-ppo-objective --exercise
```

然后运行 [research.py](research.py) 里的研究实验：它画出正负优势下目标随比率变化的曲线并测斜率——看斜率，不只看值，斜率能看出裁剪在何处关掉了激励。固定种子、输入和预算，先定义基线和成功指标再比较；记录失败样本与所有版本。

目标函数是用来最大化的，而大多数优化器代码做的是最小化损失，损失就是目标的负数——忘了这个符号，就会把策略往完全相反的方向训。

**进阶作业：** 绘制 A = ±1 时目标随比率变化的曲线，解释价值损失、熵和 KL 监测为何是独立的训练组件。

## 验收

- [ ] 能讲清好动作裁剪在上端生效、坏动作裁剪在下端生效的原因。
- [ ] 练习通过提供的测试。
- [ ] 补充一个原创反例，提交手算推导及可复现实验报告。
- [ ] 能说清离生产部署还缺什么。

## 链接

- **教材：** [中文](TEXTBOOK.zh-CN.md) · [English](TEXTBOOK.md)
- **实验：** [练习](exercise.py) · [参考实现](solution.py) · [测试](test_lab.py) · [研究代码](research.py)
- **更多：** [进阶研读](DEEP_DIVE.zh-CN.md) · [研究笔记本](research.ipynb)
- **延伸学习：** [Proximal Policy Optimization Algorithms](https://arxiv.org/abs/1707.06347)
