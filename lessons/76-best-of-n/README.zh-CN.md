# 独立验证器驱动 Best-of-N

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../75-self-consistency/README.zh-CN.md)

**L5 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学或工程契约

Best-of-N 生成候选后选验证器分数最大者；Oracle 选择仅为上界而非可部署方法。验证器偏差可能随 N 放大错误。使用显式预算，Oracle 标签仅用于离线报告选择 Regret。

![Best-of-N with an independent verifier](../../docs/diagrams/mermaid/76-best-of-n-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Candidate stream"] -->
    B["Budget"] -->
    C["Verifier scores"] -->
    D["Select best"]
```
</details>

## 2. 手算或故障案例

候选 [(A,.9),(B,.8)]、预算 1 选 A；平局取首个。

## 3. 动手实验

select 仅考虑前 budget 项，每项为 (答案,分数)；返回选中项，无候选返回 None。

阅读[测试](test_lab.py)，独立实现[练习](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 76-best-of-n --exercise
python scripts/check.py 76-best-of-n
```

## 4. 消融与研究作业

噪声验证器扫描 N，绘制 Oracle 与实际准确率和计算成本；测试前冻结验证器。

比较前固定数据/负载、种子、版本、评价协议与预算。记录全部失败与不确定性，不将离线模拟器冒充生产或真实模型结果。

## 5. 验收

通过测试，推导核心公式或不变量，补一个原创边界反例，说明时间/空间复杂度及生产局限。

## 6. 延伸阅读

- https://arxiv.org/abs/2203.02155

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

Best-of-N 生成多个候选按验证器选。Oracle pass@N 衡正确候选存在；噪声验证器可选错。N 增可放大选择偏差，极端噪声高分；比较验证器固定候选。

### 先预测，再看答案

**问题：** 独立候选正确.3,N4，Oracle 成功？验证器总首选？

<details><summary>完整参考解析</summary>

Oracle=.7599；首选=.3，差.4599非学习验证器自动可回收。相关回答破独立公式。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def select(candidates,budget):
    import math,itertools
    if type(budget) is not int or budget<1:raise ValueError("invalid budget")
    best=None
    for a,s in itertools.islice(candidates,budget):
        if not math.isfinite(s):raise ValueError("invalid score")
        if best is None or s>best[1]:best=(a,s)
    return best
```

</details>

```bash
python scripts/check.py 76-best-of-n
python scripts/check.py 76-best-of-n --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

模拟标签与分=质量+噪声，扫 N/噪声，等生成比首/随机/最佳/多数/Oracle。报选择准确、Regret、token 和评分开销；Dev 冻验证器，审计高分错。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
