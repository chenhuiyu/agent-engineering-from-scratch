# 在线 Softmax 与分块 Attention

<!-- landing-page -->

[English](README.md) · [上一课](../53-beam-search/README.zh-CN.md) · [课程主页](../../README.zh-CN.md) · [下一课](../55-kv-memory/README.zh-CN.md)

**难度：** L5（进阶） · **建议时间：** 90–180 分钟 · **前置：** 第 1–5 课、[第 18 课（采样）](../18-sampling/README.zh-CN.md)与基础线性代数 · **环境：** Python 3.11+ 标准库

**基础阅读：** [扩展笔记](../../docs/foundations/03-llm.md)

## 读完整教材

先读这里：**[完整教材（中文）](TEXTBOOK.zh-CN.md)**——书式长篇：从一个会爆炸的加权平均讲起，说明减去最大值为什么什么都不改变，完整手算一个例子，再讲在线递推（修复，而不是重算）和真实 GPU 注意力核赖以建立的分块合并。最后是块大小实验、所有可能出错的地方、GPU 为什么在乎内存墙、五个误解，以及带完整解答的 Q1–Q5 习题。([English textbook](TEXTBOOK.md))

学完这一课，你能讲清朴素 softmax 为什么溢出、自己实现一个不物化分数矩阵的流式注意力，并判断 CPU 递推在什么时候不再能替代真实 GPU 核——标准见下面的“验收”。

![Online softmax and tiled attention](../../docs/diagrams/mermaid/54-online-attention-1.svg)
*图：在线更新流程——新分数与值到来 → 更新运行最大值 → 重缩放历史和 → 返回分子 / z。*

## 动手实验

在 [exercise.py](exercise.py) 里实现 `attention(pairs)`：逐个消费（分数，向量），返回加权平均，全程不物化概率向量。空输入、非有限值、维度不一致时抛 `ValueError`。先读 [test_lab.py](test_lab.py)，独立实现契约，再对照 [solution.py](solution.py)。本实验是 CPU 递推而非 CUDA FlashAttention Kernel。

```bash
# 在仓库根目录运行——先跑参考检查
python scripts/check.py 54-online-attention
# 再用验收测试检查你自己的实现
python scripts/check.py 54-online-attention --exercise
```

完成后对照 [solution.py](solution.py)，解释每个分支存在的原因。实验全程只用标准库——不需要 GPU。明确教学组件与真实生产系统或完整论文复现的差别。

**进阶作业：** 实现两个独立累积块的合并操作，验证浮点误差下的结合律，并解释 GPU IO 与 FLOPs 的区别。

再跑 [research.py](research.py) 里的实验：固定种子、输入及预算，先定义基线和成功指标再比较，记录失败样本与所有版本。

## 验收

- [ ] 能讲清减最大值为什么保住权重、重缩放为什么能修复旧状态。
- [ ] `attention(pairs)` 通过所给测试。
- [ ] 补充一个自己想的边界反例，并提交手算推导及可复现实验报告。
- [ ] 能解释时间/空间复杂度、假设与生产缺口。

## 链接

- **教材：** [中文](TEXTBOOK.zh-CN.md) · [English](TEXTBOOK.md)
- **实验：** [练习](exercise.py) · [参考实现](solution.py) · [测试](test_lab.py) · [研究代码](research.py)
- **更多：** [进阶研读](DEEP_DIVE.zh-CN.md) · [研究笔记本](research.ipynb) · [基础阅读](../../docs/foundations/03-llm.md)
- **延伸学习：** [FlashAttention 论文](https://arxiv.org/abs/2205.14135)
