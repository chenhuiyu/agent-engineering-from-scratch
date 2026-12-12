# Agent Loop 与终止条件

<!-- landing-page -->
[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/06-agent-loop/notebook.ipynb)

[English](README.md) · [课程主页](../../README.zh-CN.md)

**难度：** 核心课 · **建议时间：** 60–120 分钟 · **前置：** 前面的课，尤其是上一课的实验

**基础阅读：** [扩展笔记](../../docs/foundations/03-llm.md)

## 读完整教材

先读这里：**[完整教材（中文）](TEXTBOOK.zh-CN.md)**——书式长篇：从一次订单查询讲起，讲清状态、策略与终止，推导卡死检测、状态机、可靠性数学与记忆成本，最后是带完整解答的习题。([English textbook](TEXTBOOK.md))

学完这一课，你能讲清循环、自己实现它、并判断它什么时候该停——标准见下面的“验收”。

![Agent 循环](../../docs/diagrams/agent-loop.svg)
*图：Agent 循环——每次迭代消耗预算，以明确的停止条件结束。*

## 动手实验

在 [exercise.py](exercise.py) 里实现 `run(model, tool, max_steps=5)`。model 接收历史，返回 `{final: string}` 或 `{tool: name, args: dict}`；返回 `(answer, events)`，非法动作或超步数抛 `RuntimeError`。先阅读 [exercise.py](exercise.py) 与 [test_lab.py](test_lab.py)，写下输入、输出、不变量和错误路径，再实现练习，不要先复制答案。

```bash
# 在仓库根目录运行——先跑参考检查
python scripts/check.py 06-agent-loop
# 再用验收测试检查你自己的实现
python scripts/check.py 06-agent-loop --exercise
```

也可以点顶部的 **Open in Colab** 徽章，直接在浏览器里运行交互式笔记本，无需配置。笔记本画出智能体循环的步骤时间线，以及每步的 token 预算消耗。

完成后对照 [solution.py](solution.py)，解释每个分支存在的原因。

**进阶作业：** 区分合法轮询与死循环；加入总时间、token、费用和最大工具调用预算；对工具失败设计恢复策略。

## 验收

- 给出正常、边界、失败各一个例子并新增测试。
- 解释这个实现的时间与空间复杂度、适用范围与生产缺口。
- 写一份简短设计决策记录：方案、替代方案、代价、监控指标。

## 链接

- **教材：** [中文](TEXTBOOK.zh-CN.md) · [English](TEXTBOOK.md)
- **实验：** [练习](exercise.py) · [参考实现](solution.py) · [测试](test_lab.py) · [研究代码](research.py)
- **更多：** [进阶研读](DEEP_DIVE.zh-CN.md) · [核心笔记本](notebook.ipynb) · [研究笔记本](research.ipynb) · [基础阅读](../../docs/foundations/03-llm.md)
- **延伸学习：** [Building effective agents](https://www.anthropic.com/research/building-effective-agents) · [ReAct paper](https://arxiv.org/abs/2210.03629) · [A practical guide](https://openai.com/business/guides-and-resources/a-practical-guide-to-building-ai-agents/)
