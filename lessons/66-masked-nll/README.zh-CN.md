<!-- landing-page -->
# 掩码序列负对数似然

[English](README.md) · [前置课](../65-bpe/README.zh-CN.md) · [课程首页](../../README.zh-CN.md) · [下一课](../67-information-theory/README.zh-CN.md)

**级别：** 核心 · **建议用时：** 90–180 分钟 · **前置知识：** 第 18 课和第 65 课，尤其是采样（第 18 课）和分词（第 65 课）

## 阅读完整章节

从这里开始：**[完整教材：掩码负对数似然——只为你真正教的 Token 付费](TEXTBOOK.zh-CN.md)**——完整的书式章节。从一个在不该生成的提示词上训练的聊天机器人出发，定义本章立足的五个概念（Logits、Softmax、负对数似然、掩码、归约），手算掩码平均损失，逐行搭建 max-shift 的 logsumexp，推导梯度，比较 Token 均值和序列均值两种归约，最后是练习与完整解答。（[English textbook](TEXTBOOK.md)）

学完这一课，你能手算也能用代码算出掩码平均损失，并准确说出均值数了哪些位置——见下面的“完成标准”。先提醒一句：掩码决定模型学什么，不决定模型看什么。

第一遍读 1–4 节，然后做实验；第二遍读 5–9 节，然后读进阶研读——6、8 两节的数学，是第 4 节代码长成这样的原因。

## 你会学到什么

- 掩码平均损失数了哪些位置，又忽略了哪些位置。
- max-shift 的 logsumexp 为什么精确，而朴素公式为什么会溢出。
- 梯度长什么样，在被掩的位置它流向哪里。
- Token 均值和序列均值对长回答、短回答的加权有什么不同。
- 为什么没有任何有监督位置的 Batch 必须报错，而不是返回零。
- 全词表下损失的成本是多少，又该怎么应对。
- 怎么读一个训练损失，并问它是哪种均值。

## 章节地图

1–4 节从一个 Batch 出发搭建损失；5–6 节讲失败模式和梯度；7–9 节讲归约、logsumexp 的数学和全词表的成本；10–13 节比较归约、列出误解、做练习详解、总结。

本章自成一体：每个数都是先手算，再对照代码检查。

## 动手实验

在 [exercise.py](exercise.py) 里实现 `nll(logits, labels, mask)`，只对有监督位置返回平均损失，并做输入验证。先读 [test_lab.py](test_lab.py)，不抄参考实现，自己实现契约，再对照 [solution.py](solution.py)。只用 Python 3.11+ 标准库。

```bash
# 在仓库根目录运行参考检查
python scripts/check.py 66-masked-nll
# 用验收测试检查你的实现
python scripts/check.py 66-masked-nll --exercise
```

被掩的行在任何验证之前就被跳过，所以掩码标签 -100 从不会被检查——而一个没有任何有监督位置的 Batch 必须报错，而不是返回 0。

**延伸：** 加一个长度不一致的测试，再比较长度不等的回答上 Token 均值和序列均值的差别，说明你的数据需要哪一种。

## 完成标准

- [ ] 我能解释分母为什么是有监督个数，而不是 Batch 长度。
- [ ] 我的实验通过了提供的测试。
- [ ] 我加了一个原创反例，以及一份手推导加可复现实验报告。
- [ ] 我能说出部署到生产还缺什么。
- [ ] 我能在跑代码之前手算一个三行 Batch。

## 链接

- **教材：** [中文](TEXTBOOK.zh-CN.md) · [English](TEXTBOOK.md)
- **实验：** [练习](exercise.py) · [参考实现](solution.py) · [测试](test_lab.py)
- **更多：** [进阶研读](DEEP_DIVE.zh-CN.md)
- **延伸阅读：** [CrossEntropyLoss（PyTorch 文档）](https://docs.pytorch.org/docs/stable/generated/torch.nn.CrossEntropyLoss.html)
- **延伸阅读：** [Attention Is All You Need](https://arxiv.org/abs/1706.03762)
