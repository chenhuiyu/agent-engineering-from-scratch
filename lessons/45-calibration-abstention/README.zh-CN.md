# 置信度校准与选择性预测

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../36-model-routing/README.zh-CN.md)

**L5 · 90–150 分钟 · Python 标准库**

## 1. 原理与工程价值

置信度不等于正确率。对二元正确性标签 y 与预测概率 p，Brier Score=mean((p-y)^2)。允许拒答的 Agent 中，覆盖率为接受数/N，选择性风险为错误数/接受数。阈值提高通常降低覆盖率，但置信度排序失真时不保证经验风险下降。应在验证集选阈值，在独立测试集评估；不要反复用测试集调参。置信度也可来自独立验证器，而非模型自报概率。

图：Brier 衡量校准；阈值决定覆盖率与选择性风险——在验证集上拟合，在留出集上只评估一次。

![Brier 分数、覆盖率与选择性风险](../../docs/diagrams/mermaid/45-calibration-abstention-1.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Rows: (p, correct)"] --> B["Brier = mean((p - y)^2)"]
    B --> C["Calibration quality"]
    A --> D["Threshold tau"]
    D --> E["Coverage = accepted / N"]
    E --> F["Selective risk = errors / accepted"]
    F --> G["Fit threshold on validation"]
    G --> H["Evaluate once on held-out"]
```
</details>

## 2. 具体案例

分数 [.9,.8,.6,.2]，标签 [1,0,1,0]，阈值 .8 时覆盖率 .5、风险 .5；阈值 .95 时覆盖率 0，风险未定义，不能报告为 0。

图：阈值 0.8 时覆盖率 0.5、风险 0.5；阈值 0.95 时无一接受，风险未定义——不是零。

![工程案例：阈值 0.8 对比 0.95](../../docs/diagrams/mermaid/45-calibration-abstention-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Scores .9, .8, .6, .2"] --> B["Labels 1, 0, 1, 0"]
    B --> C["Threshold 0.8: accept .9, .8"]
    C --> D["Coverage 0.5, risk 0.5"]
    B --> E["Threshold 0.95: accept none"]
    E --> F["Coverage 0, risk undefined, not zero"]
    F --> G["Empty accepted set: risk is None"]
```
</details>

## 3. 动手实验

实现 metrics(rows, threshold)，每项为 (p, correct: bool)，返回 (Brier 分数, 覆盖率, 选择性风险)。无接受样本时风险为 None，拒绝非法概率、阈值和空数据。

先阅读[测试](test_lab.py)，独立完成[练习代码](exercise.py)，再查看[参考实现](solution.py)。

```bash
python scripts/check.py 45-calibration-abstention --exercise
python scripts/check.py 45-calibration-abstention
```

## 4. 故障驱动进阶作业

绘制风险-覆盖率曲线，在最低覆盖率约束下选择验证集阈值。报告分组指标、置信区间及模型或 Prompt 更新后的校准漂移。

图：只有置信度能正确排序时，提高阈值才会降低风险；在测试集上调阈值会过拟合。

![阈值更高、风险不变：置信度排序失灵时](../../docs/diagrams/mermaid/45-calibration-abstention-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Raise threshold"] --> B["Coverage falls"]
    B --> C["Risk falls only if confidence ranks well"]
    C --> D["Poorly ranked confidence: risk stays high"]
    E["Tune threshold on test set"] --> F["Overfit threshold, optimistic risk"]
    F --> G["Fit on validation, test once"]
    D --> G
```
</details>

## 5. 验收标准

提交通过的测试、至少一个原创反例、实验或故障轨迹，以及一份简短设计评审，说明假设、取舍和局限。区分代码已验证的性质与尚未具备的生产保证。

## 6. 一手参考资料

- https://scikit-learn.org/stable/modules/calibration.html

阅读官方资料并对比生产契约与教学实现，记录版本或访问日期。

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

校准指预测概率 p 的组观测成功近 p（相关分布下）。置信和排序质量不同，可排序好却过度自信。拒答用覆盖换风险，验证选阈值监控漂移。

### 先预测，再看答案

**问题：** 四置信 [.9,.8,.6,.4]、结果[1,0,1,0]，阈 .8。覆盖和接受风险？

<details><summary>完整参考解析</summary>

接前2覆盖.5风险.5。高置信非保证。全拒覆盖0、条件风险未定义，非自动有用安全；用成本和硬升级规则。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def metrics(rows, threshold):
    import math
    rows=list(rows)
    if not rows or not math.isfinite(threshold) or not 0 <= threshold <= 1:
        raise ValueError("invalid data or threshold")
    squared, accepted, errors = 0.0,0,0
    for p,y in rows:
        if type(y) is not bool or not math.isfinite(p) or not 0 <= p <= 1:
            raise ValueError("invalid observation")
        squared += (p-int(y))**2
        if p >= threshold:
            accepted += 1
            errors += int(not y)
    return squared/len(rows), accepted/len(rows), errors/accepted if accepted else None
```

</details>

```bash
python scripts/check.py 45-calibration-abstention
python scripts/check.py 45-calibration-abstention --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

验证扫阈画风险覆盖/校准，留出比原始与再校准。报分层区间、全接/全拒基线及硬安全。校准具体正确事件非泛自信。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
