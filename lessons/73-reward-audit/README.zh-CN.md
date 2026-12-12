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
