# 深入浅出教材版

[English](README.md) · [课程首页](../README.zh-CN.md)

第一次学编程？从[零基础入口](START.zh-CN.md)开始。每章有两遍读法：先直觉、手算与逐段代码，再数学、反例、研究实验和生产设计。原有 100 门基础课及进阶研读保持不变。本批教材版覆盖以下 12 章，并非全部 100 章长文已完成。

| 课程 | 教材 | Notebook |
|---|---|---|
| 02 | [分页：为什么下一页不一定是第 2 页](../lessons/02-http-pagination/TEXTBOOK.zh-CN.md) | [Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/02-http-pagination/research.ipynb) |
| 05 | [工具调用：模型提出建议，不代表拥有权限](../lessons/05-tool-calling/TEXTBOOK.zh-CN.md) | [Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/05-tool-calling/research.ipynb) |
| 06 | [先造一个 Agent，再学 Agent 框架](../lessons/06-agent-loop/TEXTBOOK.zh-CN.md) | [Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/06-agent-loop/research.ipynb) |
| 08 | [上下文窗口：把有限空间分给有用信息](../lessons/08-context-engineering/TEXTBOOK.zh-CN.md) | [Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/08-context-engineering/research.ipynb) |
| 09 | [RAG：让模型回答之前先找到证据](../lessons/09-rag-retrieval/TEXTBOOK.zh-CN.md) | [Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/09-rag-retrieval/research.ipynb) |
| 10 | [记忆：记住正确的事实，而不是所有事实](../lessons/10-memory/TEXTBOOK.zh-CN.md) | [Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/10-memory/research.ipynb) |
| 13 | [Harness 工程：Agent 执行一半崩溃怎么办？](../lessons/13-harness/TEXTBOOK.zh-CN.md) | [Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/13-harness/research.ipynb) |
| 33 | [怎么知道 Agent 真的变好了](../lessons/33-paired-evals/TEXTBOOK.zh-CN.md) | [Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/33-paired-evals/research.ipynb) |
| 49 | [PPO：为什么裁剪取决于动作是好是坏](../lessons/49-ppo-objective/TEXTBOOK.zh-CN.md) | [Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/49-ppo-objective/research.ipynb) |
| 51 | [GRPO：从一组答案的相对好坏学习](../lessons/51-grpo-advantages/TEXTBOOK.zh-CN.md) | [Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/51-grpo-advantages/research.ipynb) |
| 54 | [在线 Attention：不溢出的加权平均](../lessons/54-online-attention/TEXTBOOK.zh-CN.md) | [Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/54-online-attention/research.ipynb) |
| 57 | [推测解码：草稿可以不准，为什么仍能保持目标分布](../lessons/57-speculative-sampling/TEXTBOOK.zh-CN.md) | [Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/57-speculative-sampling/research.ipynb) |

```bash
python -m unittest textbook.test_zero -v
python -m textbook.run_research
```

实测输出 JSON 位于 benchmarks/results/textbook.json。全部为合成教学实验；可选绘图需 matplotlib，核心代码只需标准库。
