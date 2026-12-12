# 配对二元检验：精确 McNemar

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../33-paired-evals/README.zh-CN.md)

**L5 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学或工程契约

两个系统在相同任务上评估，McNemar 使用不一致计数 b=旧成功新失败、c=旧失败新成功。在边际成功相等且任务对独立时，b+c 不一致对的赢数服从 Binomial(n,.5)。双侧精确 p 值为较小尾概率的两倍，上限 1。不衡量效应量，也不处理相关任务簇。

![Paired binary testing: exact McNemar](../../docs/diagrams/mermaid/86-mcnemar-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Same task outcomes"] -->
    B["Discordant pairs"] -->
    C["Binomial exact tail"] -->
    D["p-value"]
```
</details>

## 2. 手算或故障案例

b=0、c=4 时双侧 p=.125；无不一致时 p=1。

## 3. 动手实验

mcnemar 输入等长非空 bool 列表，返回 b,c,p；教学精确整数计算最多 10000 个不一致对。

阅读[测试](test_lab.py)，独立实现[练习](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 86-mcnemar --exercise
python scripts/check.py 86-mcnemar
```

## 4. 消融与研究作业

比较边际成功率相同但不一致对不同的配对/非配对检验，报告配对变化及区间。

比较前固定数据/负载、种子、版本、评价协议与预算。记录全部失败与不确定性，不将离线模拟器冒充生产或真实模型结果。

## 5. 验收

通过测试，推导核心公式或不变量，补一个原创边界反例，说明时间/空间复杂度及生产局限。

## 6. 延伸阅读

- https://www.statsmodels.org/stable/generated/statsmodels.stats.contingency_tables.mcnemar.html
