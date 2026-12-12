# 奖励投机与代理指标审计

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../45-calibration-abstention/README.zh-CN.md)

**L5 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学或工程契约

奖励是目标结果的代理。候选可能提升格式奖励同时损害任务正确性。分别报告优化奖励与独立验证结果，并统计高奖励失败。诊断切片不证明发现全部奖励投机。

![Reward hacking and proxy auditing](../../docs/diagrams/mermaid/73-reward-audit-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Proxy reward"] -->
    B["Independent correctness"] -->
    C["High reward slice"] -->
    D["Failure audit"]
```
</details>

## 2. 手算或故障案例

两个格式满分答案中一个错误，平均奖励 1、正确率 .5、高奖励失败比例 .5。

## 3. 动手实验

audit(rows,threshold) 返回平均奖励、正确率及高奖励样本条件失败率（无样本返回 None）。

阅读[测试](test_lab.py)，独立实现[练习](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 73-reward-audit --exercise
python scripts/check.py 73-reward-audit
```

## 4. 消融与研究作业

构造格式投机输出和留出正确性检查器，测训练步数上的代理与实际结果曲线。

比较前固定数据/负载、种子、版本、评价协议与预算。记录全部失败与不确定性，不将离线模拟器冒充生产或真实模型结果。

## 5. 验收

通过测试，推导核心公式或不变量，补一个原创边界反例，说明时间/空间复杂度及生产局限。

## 6. 延伸阅读

- https://arxiv.org/abs/2501.12948

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

Reward 是目标代理，优化可利用冗长/格式捷径不提高正确。独立终态标签审计，查奖质分歧；奖励模型继承数据偏差，优化一验证器非泛质量。

### 先预测，再看答案

**问题：** A奖10却错、B奖6却对，按奖 Best-of-N 选 A，优化改善什么？

<details><summary>完整参考解析</summary>

只代理分非真正确。联合量奖/独立成功，分层长度格式及高奖错；同捷径训练验证器可共享错误。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def audit(rows,threshold):
    import math
    rows=list(rows)
    if not rows or not math.isfinite(threshold) or any(type(c) is not bool or not math.isfinite(r) for r,c in rows):
        raise ValueError("invalid audit")
    high=[c for r,c in rows if r>=threshold]
    return {"reward":sum(r for r,_ in rows)/len(rows),"accuracy":sum(c for _,c in rows)/len(rows),"high_reward_failure":sum(not c for c in high)/len(high) if high else None}
```

</details>

```bash
python scripts/check.py 73-reward-audit
python scripts/check.py 73-reward-audit --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

合成成对回答独立改内容长度，比奖排序真标签，加无害格式捷径。报奖质相关、高奖错、选择 Regret，冻结独立验证/留出。改标注约束非只增奖。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
