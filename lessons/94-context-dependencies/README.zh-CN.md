# 依赖感知的上下文打包

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../08-context-engineering/README.zh-CN.md)

**L3 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学或工程契约

上下文片段可能依赖定义或证据。选择高价值片段却遗漏依赖会产生悬空引用。候选视为传递前置闭包，仅计算新加入 token 成本。单位边际成本价值贪心是启发式非精确背包；依赖需事先授权。

![Dependency-aware context packing](../../docs/diagrams/mermaid/94-context-dependencies-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Candidate snippets"] -->
    B["Transitive closure"] -->
    C["Marginal token cost"] -->
    D["Closed context"]
```
</details>

## 2. 手算或故障案例

A 成本 4 依赖 B 成本 3，预算 6 无法含 A；B 可独立放入。

## 3. 动手实验

pack 输入 ID→(成本,效用) 与依赖；在整数预算按正边际效用/成本贪心选依赖闭合集合，拒绝未知依赖。

阅读[测试](test_lab.py)，独立实现[练习](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 94-context-dependencies --exercise
python scripts/check.py 94-context-dependencies
```

## 4. 消融与研究作业

比较仅相关性打包与依赖闭包打包，在等 token 预算测缺定义率与成功率。

比较前固定数据/负载、种子、版本、评价协议与预算。记录全部失败与不确定性，不将离线模拟器冒充生产或真实模型结果。

## 5. 验收

通过测试，推导核心公式或不变量，补一个原创边界反例，说明时间/空间复杂度及生产局限。

## 6. 延伸阅读

- https://docs.python.org/3/library/graphlib.html
