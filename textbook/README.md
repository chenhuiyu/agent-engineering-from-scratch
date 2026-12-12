# Textbook edition: from intuition to research

[中文](README.zh-CN.md) · [Course home](../README.md)

Never programmed? Start with [zero-experience onboarding](START.md). Each chapter has two passes: intuition, worked example and code first; then mathematics, counterexamples, research and production design. The existing 100 core and deep-dive lessons remain. This batch covers twelve textbook chapters, not 100 completed long-form chapters.

| Lesson | Textbook | Notebook |
|---|---|---|
| 02 | [Pagination: why the next page is not always page 2](../lessons/02-http-pagination/TEXTBOOK.md) | [Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/02-http-pagination/research.ipynb) |
| 05 | [Tool calling: a suggestion is not permission](../lessons/05-tool-calling/TEXTBOOK.md) | [Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/05-tool-calling/research.ipynb) |
| 06 | [Build an agent before learning an agent framework](../lessons/06-agent-loop/TEXTBOOK.md) | [Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/06-agent-loop/research.ipynb) |
| 08 | [Context windows as a packing problem](../lessons/08-context-engineering/TEXTBOOK.md) | [Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/08-context-engineering/research.ipynb) |
| 09 | [RAG: find evidence before asking the model to answer](../lessons/09-rag-retrieval/TEXTBOOK.md) | [Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/09-rag-retrieval/research.ipynb) |
| 10 | [Memory: remember the right fact, not every fact](../lessons/10-memory/TEXTBOOK.md) | [Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/10-memory/research.ipynb) |
| 13 | [Harness engineering: what happens if the agent crashes halfway?](../lessons/13-harness/TEXTBOOK.md) | [Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/13-harness/research.ipynb) |
| 33 | [How to tell whether an agent actually improved](../lessons/33-paired-evals/TEXTBOOK.md) | [Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/33-paired-evals/research.ipynb) |
| 49 | [PPO: why clipping depends on whether an action was good](../lessons/49-ppo-objective/TEXTBOOK.md) | [Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/49-ppo-objective/research.ipynb) |
| 51 | [GRPO: learn from the relative quality of answers](../lessons/51-grpo-advantages/TEXTBOOK.md) | [Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/51-grpo-advantages/research.ipynb) |
| 54 | [Online attention: calculate a weighted average without overflow](../lessons/54-online-attention/TEXTBOOK.md) | [Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/54-online-attention/research.ipynb) |
| 57 | [Speculative decoding: why a draft can be wrong without biasing the target](../lessons/57-speculative-sampling/TEXTBOOK.md) | [Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/57-speculative-sampling/research.ipynb) |

```bash
python -m unittest textbook.test_zero -v
python -m textbook.run_research
```

Measured output JSON is benchmarks/results/textbook.json. All experiments are synthetic teaching studies; optional plots use matplotlib, while core code needs only the standard library.
