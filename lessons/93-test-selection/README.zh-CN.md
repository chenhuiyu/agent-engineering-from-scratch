# 基于覆盖率的回归测试选择

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../90-change-impact/README.zh-CN.md)

**L4 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学或工程契约

给定变更单元和历史覆盖集合，在成本预算下选覆盖变更的测试。单位秒边际覆盖最大贪心是实用近似。覆盖率不等于断言强度或无回归保证；发布仍应完整测试，未覆盖单元是显式风险。

![Regression test selection from coverage](../../docs/diagrams/mermaid/93-test-selection-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Changed units"] -->
    B["Historical coverage"] -->
    C["Budgeted selection"] -->
    D["Uncovered risk"]
```
</details>

## 2. 手算或故障案例

t1 覆盖 a,b 成本 2，t2 覆盖 c 成本 1，预算 3 覆盖 a,b,c。

## 3. 动手实验

select_tests 返回选中及未覆盖单元，平局确定性处理。

阅读[测试](test_lab.py)，独立实现[练习](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 93-test-selection --exercise
python scripts/check.py 93-test-selection
```

## 4. 消融与研究作业

注入固定种子代码故障，比较选中与完整测试检出率，记录陈旧覆盖风险。

比较前固定数据/负载、种子、版本、评价协议与预算。记录全部失败与不确定性，不将离线模拟器冒充生产或真实模型结果。

## 5. 验收

通过测试，推导核心公式或不变量，补一个原创边界反例，说明时间/空间复杂度及生产局限。

## 6. 延伸阅读

- https://coverage.readthedocs.io/
