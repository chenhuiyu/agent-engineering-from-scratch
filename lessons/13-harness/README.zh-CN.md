# Harness、事务与幂等

<!-- landing-page -->
[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/13-harness/notebook.ipynb)

[English](README.md) · [课程主页](../../README.zh-CN.md)

**难度：** 进阶课 · **建议时间：** 60–120 分钟 · **前置：** 前面的课，尤其是上一课的实验

**基础阅读：** [扩展笔记](../../docs/foundations/05-production.md)

## 读完整教材

先读这里：**[完整教材（中文）：脚手架工程：Agent 中途崩溃会怎样？](TEXTBOOK.zh-CN.md)**——书式长篇：从一笔可能付了两次的钱讲起，讲清脚手架、检查点、幂等键、回执与发件箱，完整走一遍操作流程，在 SQLite 里搭一个幂等 apply，再用崩溃实验说明一把键如何导致两种结果——然后讲含糊窗口的数学、发件箱模式、所有可能出错的地方、五个常见误解，最后是带完整解答的习题。([English textbook](TEXTBOOK.md))

**阅读建议：** 第一遍读第 1–4 节，然后做实验；第二遍读第 5–8 节，再跑研究实验、每次只改一个变量。

学完这一课，你能让重试安全、搭一个带检查点的操作、并说清崩溃后哪些结果是未知的——标准见下面的“验收”。

![Harness、事务与幂等](../../docs/diagrams/textbook/13-concept.zh-CN.svg)
*图：本地检查点证明不了外部效果发生过。意图在调用之前持久化，回执在确认之前存储。*

## 动手实验

在 [exercise.py](exercise.py) 里实现 apply(db, op_id, delta)，在 SQLite 事务内记录操作并更新积分：operations(id PRIMARY KEY, delta)、balance(id PRIMARY KEY, points)；返回当前积分，同一 op_id 同一 delta 不重复执行，不同 delta 抛 ValueError。

先阅读 [exercise.py](exercise.py) 与 [test_lab.py](test_lab.py)，写下输入、输出、不变量和错误路径，再实现练习，不要先复制答案。

```bash
# 在仓库根目录运行——先跑参考检查
python scripts/check.py 13-harness
# 再用验收测试检查你自己的实现
python scripts/check.py 13-harness --exercise
```

完成后对照 [solution.py](solution.py)，解释每个分支存在的原因。

也可以点顶部的 **Open in Colab** 徽章，直接在浏览器里运行交互式笔记本，无需配置。笔记本画出每步的重试次数，以及一次模拟崩溃前后的检查点/恢复时间线。

再跑 [research.py](research.py) 里的研究实验：它在三个崩溃点上崩溃一个假服务，再用相同或新的 key 重试——相同 key 在全部六种情况里都只执行一次；效果发生后、确认前崩溃再用新 key 重试，会执行两次。

**进阶作业：** 分析崩溃点；实现 outbox 及下游去重，区分本地事务与外部副作用。

## 验收

- 给出正常、边界、失败各一个例子并新增测试。
- 解释这个实现的时间与空间复杂度、适用范围与生产缺口。
- 写一份简短设计决策记录：方案、替代方案、代价、监控指标。

## 链接

- **教材：** [中文](TEXTBOOK.zh-CN.md) · [English](TEXTBOOK.md)
- **实验：** [练习](exercise.py) · [参考实现](solution.py) · [测试](test_lab.py) · [研究代码](research.py)
- **更多：** [进阶研读](DEEP_DIVE.zh-CN.md) · [核心笔记本](notebook.ipynb) · [研究笔记本](research.ipynb) · [基础阅读](../../docs/foundations/05-production.md)
- **延伸学习：** [SQLite transactions](https://docs.python.org/3/library/sqlite3.html) · [AWS idempotent APIs](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/) · [OpenAI Agents SDK](https://openai.github.io/openai-agents-python/)
