# 配对评估与 Bootstrap 置信区间

<!-- landing-page -->

[English](README.md) · [课程主页](../../README.zh-CN.md)

**级别：** L5 · **建议时间：** 60–120 分钟 · **前置：** 第 06 课（Agent 循环）与第 13 课（Harness 工程）

## 读完整教材

先读这里：**[完整教材（中文）：如何判断 Agent 是否真的变好了](TEXTBOOK.zh-CN.md)**——书式长篇：从一次把准确率从 80 提到 82 的提示词改动讲起，讲清配对评估、Delta、不一致对、Bootstrap、置信区间与簇，手工完整算一个例子，再从零搭一个 Bootstrap——然后讲怎么读区间、配对为什么有效、什么会破坏配对比较、二值配对数据的精确检验，以及先冻结再测量，最后是五个常见误解与带完整解答的习题。([English textbook](TEXTBOOK.md))

**阅读方法：** 第一遍读第 1–4 节，然后做实验；第二遍读第 5–9 节，再跑研究实验、每次只改一个变量。

学完这一课，你能在相同任务上比较两个版本、给差异加上一个诚实的区间、并说清证据不足以发布的时候——标准见下面的“验收”。

![配对评估与 Bootstrap 置信区间](../../docs/diagrams/textbook/33-concept.zh-CN.svg)
*图：冻结题目集，两个版本跑同一批题，按题配对结果，再对配对重采样。每一步都在防一种不同的自欺欺人。*

## 动手实验

在 [exercise.py](exercise.py) 里实现 bootstrap(base, candidate, draws=1000, seed=0)，返回均值差与 2.5/97.5 百分位区间，用固定种子的 RNG 与 nearest-rank 分位数；输入为空、长度不一致、值不是 0/1、或 draws 小于 1 时抛 ValueError。

先阅读 [exercise.py](exercise.py) 与 [test_lab.py](test_lab.py)，写下输入、输出、不变量和错误路径，再实现练习，不要先复制答案。

先写正常、边界、失败测试，再实现练习；通过后比较参考答案。

```bash
# 在仓库根目录运行——先跑参考检查
python scripts/check.py 33-paired-evals
# 再用验收测试检查你自己的实现
python scripts/check.py 33-paired-evals --exercise
```

也可以直接用 `python -m unittest discover -s lessons/33-paired-evals -p 'test_lab.py' -v` 跑测试。

完成后对照 [solution.py](solution.py)，解释每个分支存在的原因。

再跑 [research.py](research.py) 里的研究实验：100 个任务、5 胜 3 负（Delta 0.02），配对区间是 [-0.03, 0.08]——正好是独立抽样区间 [-0.09, 0.13] 宽度的一半——两个区间都包含 0。

**进阶作业：** 与二元配对的 exact McNemar 检验比较，按任务族分层并预先定义发布门槛。

## 验收

- 给出正常、边界、失败各一个例子并新增测试。
- 解释这个实现的时间与空间复杂度、适用范围与生产缺口。
- 写一份简短设计决策记录：方案、替代方案、代价、监控指标。

## 链接

- **教材：** [中文](TEXTBOOK.zh-CN.md) · [English](TEXTBOOK.md)
- **实验：** [练习](exercise.py) · [参考实现](solution.py) · [测试](test_lab.py) · [研究代码](research.py)
- **更多：** [进阶研读](DEEP_DIVE.zh-CN.md) · [研究笔记本](research.ipynb)
- **延伸学习：** [OpenAI agent evals 指南](https://developers.openai.com/api/docs/guides/agent-evals)
