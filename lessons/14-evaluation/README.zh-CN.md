# Evaluation 与回归测试

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/14-evaluation/notebook.ipynb)

[English](README.md) · [课程主页](../../README.zh-CN.md)

## 1. 原理与基础知识

评估应把任务目标转换为可复现的检查。准确率为正确数除以总数，异常也进入分母。按类别拆分可暴露总体均值掩盖的弱点。开发集与独立测试集必须分离。

图：评估用固定任务跑系统并打分，按类别报告分数——绝不只看一个总平均分。

![Evaluation 与回归测试 — 图表](../../docs/diagrams/mermaid/14-evaluation.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Golden tasks"] --> B["Run system"]
    B --> C["Collect outputs"]
    C --> D["Judge scores"]
    D --> E["Scores by category"]
    E --> F["Regression report"]
    F --> G["Pass or fail gate"]
```
</details>

## 2. 工程案例与运行机制

分类器在 billing 上表现好但 shipping 较差，总体准确率无法反映该风险。空集合不报告虚假的 100%。

图：异常算作错误，各标签的统计进 by_label，准确率是 correct/total，空集为 None；多数类基线会掩盖稀有意图上的失败。

![evaluate：按标签计数与准确率 — 图表](../../docs/diagrams/mermaid/14-evaluation-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["evaluate predict, cases"] --> B["For each input, expected_label"]
    B --> C["predict raises?"]
    C -->|"yes"| D["Counts as incorrect"]
    C -->|"no"| E["Match expected?"]
    E -->|"yes"| F["correct plus 1"]
    E -->|"no"| D
    F --> G["Per-label totals in by_label"]
    D --> G
    G --> H["accuracy = correct over total"]
    H --> I["Empty set: accuracy None"]
    J["Majority-class baseline"] --> K["Hides failure on rare intents"]
```
</details>

## 3. 动手实验

实现 evaluate(predict,cases)，返回 total、correct、accuracy、by_label；预测异常记为错误，空集合 accuracy=None。

先阅读 [exercise.py](exercise.py) 与 [test_lab.py](test_lab.py)，写下输入、输出、不变量和错误路径，再实现练习。不要先复制答案。

```bash
python scripts/check.py 14-evaluation --exercise
```

完成后对照 [solution.py](solution.py)，解释每个分支存在的原因。

## 4. 进阶作业

加入配对 bootstrap、置信区间、关键安全用例和状态验证；区分 pass@k 与 pass^k。

## 5. 验收与面试

- 给出正常、边界、失败各一个例子并新增测试。
- 解释这个实现的时间与空间复杂度、适用范围与生产缺口。
- 写一份简短设计决策记录：方案、替代方案、代价、监控指标。

图：任务成功、工具正确、安全、延迟和成本是五个独立数字；LLM 评判有用但有偏见，需用人来校准，报告要带分母和失败分类。

![五项指标分开测 — 图表](../../docs/diagrams/mermaid/14-evaluation-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["One eval run"] --> B["Task success"]
    A --> C["Tool correctness"]
    A --> D["Safety"]
    A --> E["Latency"]
    A --> F["Cost"]
    G["LLM judge"] --> H["Useful but biased"]
    H --> I["Calibrate against humans"]
    J["Report"] --> K["Denominator and failure categories"]
    K --> L["Never a single aggregate alone"]
```
</details>

## 6. 延伸学习


- [OpenAI building agents](https://developers.openai.com/tracks/building-agents)
- [Agent evaluation example: SWE-bench](https://www.swebench.com/)
- [Python unittest](https://docs.python.org/3/library/unittest.html)

## 运行

两种运行方式：在仓库根目录用 `python scripts/check.py 14-evaluation` 本地运行，或点击顶部的 **Open in Colab** 徽章直接在浏览器里运行交互式笔记本，无需配置。笔记本展示 30 次重复试验的评测分数直方图，以及按标签分组的 A/B 配对对比。
