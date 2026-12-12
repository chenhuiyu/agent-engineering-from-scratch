# Self-Consistency 与答案聚合

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../18-sampling/README.zh-CN.md)

**L5 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学或工程契约

Self-Consistency 采样多条推理路径并聚合归一化最终答案。投票可降低部分独立错误，但相关错误可能主导；评估前固定答案归一化。报告总覆盖率时不能静默丢弃拒答。

![Self-consistency and answer aggregation](../../docs/diagrams/mermaid/75-self-consistency-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Sample answers"] -->
    B["Normalize"] -->
    C["Count votes"] -->
    D["Report coverage"]
```
</details>

## 2. 手算或故障案例

['2',' 2 ','3',None] 得胜者 '2'，支持 2/4，一次拒答。

## 3. 动手实验

vote 对非空字符串 strip/casefold，返回赢家或 None、总样本支持率及拒答数；平局字典序。

阅读[测试](test_lab.py)，独立实现[练习](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 75-self-consistency --exercise
python scripts/check.py 75-self-consistency
```

## 4. 消融与研究作业

固定候选数比较独立与共享错误采样，纳入拒答与输出 token 成本。

比较前固定数据/负载、种子、版本、评价协议与预算。记录全部失败与不确定性，不将离线模拟器冒充生产或真实模型结果。

## 5. 验收

通过测试，推导核心公式或不变量，补一个原创边界反例，说明时间/空间复杂度及生产局限。

## 6. 延伸阅读

- https://arxiv.org/abs/2203.11171
