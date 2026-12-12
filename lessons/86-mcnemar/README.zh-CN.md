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

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

配对二元仅不一致区分边际成功。边际相同零假设、独立对时新独成功在不一致中 Binomial(n,.5)。McNemar 精确双尾；显著与实际重要不同。

### 先预测，再看答案

**问题：** N100、旧独2、新独8，差与精确双侧 p？

<details><summary>完整参考解析</summary>

差 .06，不一致10，p=2*(1+10+45)/1024≈.1094。零不一致 p1 非等价；聚类需组感知。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def mcnemar(old,new):
    import math
    if not old or len(old)!=len(new) or any(type(x) is not bool for x in [*old,*new]):raise ValueError("invalid paired outcomes")
    b=sum(x and not y for x,y in zip(old,new));c=sum(y and not x for x,y in zip(old,new));n=b+c
    if n>10000:raise ValueError("teaching limit")
    if not n:return b,c,1.
    tail=sum(math.comb(n,i) for i in range(min(b,c)+1))
    return b,c,min(1.,(2*tail)/(2**n))
```

</details>

```bash
python scripts/check.py 86-mcnemar
python scripts/check.py 86-mcnemar --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

小表穷举二项尾验实现；同边际差不同不一致模拟报效应区间。加用户簇比朴素/簇不确定，预定最小有用效应。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
