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

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

评估是任务成功的可测契约。流畅回答仍可环境未变或越权。结果、证据、安全、成本、延迟分报；Trace 诊断非总是真值。比较前冻结测试及评价器。

### 先预测，再看答案

**问题：** A 成功8/10但一越权；B 成功7/10无越权。A 自动更好？

<details><summary>完整参考解析</summary>

否。硬安全门槛可淘汰 A 即使成功高。定义分母、严重程度及置信要求；十例不能证总体零风险。配对成功失败与安全违规分开。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def evaluate(predict,cases):
    total = correct = 0
    by_label = {}
    for x,y in cases:
        total += 1
        stat = by_label.setdefault(y,{"total":0,"correct":0}); stat["total"] += 1
        try: ok = predict(x) == y
        except Exception: ok = False
        if ok: correct += 1; stat["correct"] += 1
    return {"total":total,"correct":correct,"accuracy":correct/total if total else None,"by_label":by_label}
```

</details>

```bash
python scripts/check.py 14-evaluation
python scripts/check.py 14-evaluation --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

样例含预期环境终态、允许动作、必要证据。尽量确定评价器，必要时校准人工/模型。记录失败分类及分歧，同任务预算对比，观测前冻结发布门槛及回滚。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
