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
