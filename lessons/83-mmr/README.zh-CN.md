# MMR 最大边际相关性与上下文多样性

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../23-hybrid/README.zh-CN.md)

**L3 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学或工程契约

MMR 贪心选 λrel(d)−(1−λ)max_{s∈S}sim(d,s)，在有限上下文预算权衡相关性与冗余。相似度与相关性应尺度可比，贪心 MMR 不保证全局最优。首个选择冗余为零。

![Maximal marginal relevance for context diversity](../../docs/diagrams/mermaid/83-mmr-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Relevance scores"] -->
    B["Selected context"] -->
    C["Redundancy penalty"] -->
    D["Greedy next document"]
```
</details>

## 2. 手算或故障案例

A 相关性 1、B .9、C .7；sim(A,B)=1、sim(A,C)=0、λ=.5，A 后选 C。

## 3. 动手实验

mmr 使用 frozenset ID 对相似度映射，缺失默认 0；返回不重复 ID。

阅读[测试](test_lab.py)，独立实现[练习](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 83-mmr --exercise
python scripts/check.py 83-mmr
```

## 4. 消融与研究作业

扫描 λ 测检索召回与重复内容比例；不使用最终测试 qrels 调参。

比较前固定数据/负载、种子、版本、评价协议与预算。记录全部失败与不确定性，不将离线模拟器冒充生产或真实模型结果。

## 5. 验收

通过测试，推导核心公式或不变量，补一个原创边界反例，说明时间/空间复杂度及生产局限。

## 6. 延伸阅读

- https://aclanthology.org/W98-0205/

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

MMR 平衡查询相关与相对已选新颖，逐步最大 λrel−(1−λ) max相似。贪心非全局最优，首选明策且尺度可比。

### 先预测，再看答案

**问题：** A/B/C相关 .95/.9/.7，sim(A,B)=.98、sim(A,C)=.1，A 后 λ.5选？

<details><summary>完整参考解析</summary>

B=−.04、C=.30，选 C。多样可去高相关重复，也可 λ 低选无关离群；先硬相关资格/权限。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def mmr(relevance,similarity,k,lam):
    import math
    if type(k) is not int or k<0 or not 0<=lam<=1 or any(not math.isfinite(v) or not 0<=v<=1 for v in [*relevance.values(),*similarity.values()]):
        raise ValueError("invalid input")
    remaining=set(relevance);chosen=[]
    while remaining and len(chosen)<k:
        def score(d):
            red=max((similarity.get(frozenset((d,s)),0) for s in chosen),default=0)
            return lam*relevance[d]-(1-lam)*red
        d=min(remaining,key=lambda x:(-score(x),x))
        chosen.append(d);remaining.remove(d)
    return chosen
```

</details>

```bash
python scripts/check.py 83-mmr
python scripts/check.py 83-mmr --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

维护余候选最大相似缓存比朴素重算；冗余证据扫 λ，同预算报事实覆盖/相关/重复 token/延迟；含平局负相似首选政策。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
