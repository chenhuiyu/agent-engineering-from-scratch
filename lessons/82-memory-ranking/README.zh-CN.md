# 新鲜度、相关性与重要性记忆排序

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../81-memory-ttl/README.zh-CN.md)

**L3 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学或工程契约

简单记忆排序结合归一化相关性、重要性和指数时间衰减 exp(−ln2·age/half_life)，半衰期是新鲜度降至 .5 的年龄。权重体现策略而非通用相关性。授权与过期必须先过滤候选，本实验假设已通过。

![Recency, relevance and importance scoring](../../docs/diagrams/mermaid/82-memory-ranking-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Authorized candidates"] -->
    B["Time decay"] -->
    C["Weighted signals"] -->
    D["Rank memories"]
```
</details>

## 2. 手算或故障案例

相关性与重要性相同，年龄 0 在新鲜度权重大于零时胜过年龄等于半衰期的记忆。

## 3. 动手实验

rank：行=(ID,相关性,重要性,年龄)，按加权分降序及 ID 平局排序。

阅读[测试](test_lab.py)，独立实现[练习](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 82-memory-ranking --exercise
python scripts/check.py 82-memory-ranking
```

## 4. 消融与研究作业

在标注更正及偏好查询中逐项消融新鲜度、相关性和重要性，单独评价陈旧事实。

比较前固定数据/负载、种子、版本、评价协议与预算。记录全部失败与不确定性，不将离线模拟器冒充生产或真实模型结果。

## 5. 验收

通过测试，推导核心公式或不变量，补一个原创边界反例，说明时间/空间复杂度及生产局限。

## 6. 延伸阅读

- https://arxiv.org/abs/2304.03442

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

记忆排序可合相关重要新鲜；半衰 T 得 2^(−age/T)。加权前归一，尺度变等效权变。更正撤销资格应硬过滤非软罚。

### 先预测，再看答案

**问题：** 旧相关.9年龄10、新.7年龄0，T10、同重要，新何时胜？

<details><summary>完整参考解析</summary>

旧−新=.2w_r−.5w_t，新胜 w_t>.4w_r。撤销事实任何权不胜；历史问可查合格旧版。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def rank(rows,half_life,weights):
    import math
    if not math.isfinite(half_life) or half_life<=0 or len(weights)!=3 or any(not math.isfinite(w) or w<0 for w in weights) or sum(weights)<=0:
        raise ValueError("invalid ranking settings")
    scored=[]
    for i,r,importance,age in rows:
        if not all(math.isfinite(x) for x in (r,importance,age)) or not 0<=r<=1 or not 0<=importance<=1 or age<0:raise ValueError("invalid signals")
        score=weights[0]*r+weights[1]*importance+weights[2]*2**(-age/half_life)
        scored.append((-score,i))
    return [i for _,i in sorted(scored)]
```

</details>

```bash
python scripts/check.py 82-memory-ranking
python scripts/check.py 82-memory-ranking --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

标当前/历史/稳定偏好，Dev 调半衰权重、消融各信号；分报相关召回、陈旧检索、下游使用含未来时间、尺度变、硬范围。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
