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

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

回归选择平衡时间风险。历史覆盖是执行非断言质量；单位时间覆盖贪心可偏浅快测漏重要慢测。必选安全/发布套件优先。

### 先预测，再看答案

**问题：** 预算3s，Smoke1s覆A/B/C无断言，Focused3s覆A抓 Bug，抓错谁好？

<details><summary>完整参考解析</summary>

Focused；覆盖贪心偏 Smoke，Mutation 揭弱。风险关键先，覆盖启发分余预算非正确证明。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def select_tests(changed,tests,budget):
    import math
    if not math.isfinite(budget) or budget<0 or any(not math.isfinite(c) or c<=0 for c,_ in tests.values()):raise ValueError("invalid cost")
    missing=set(changed);pool=dict(tests);chosen=[]
    while missing:
        feasible=[name for name,(c,covered) in pool.items() if c<=budget and missing&covered]
        if not feasible:break
        name=min(feasible,key=lambda t:(-len(missing&pool[t][1])/pool[t][0],t))
        cost,covered=pool.pop(name);budget-=cost;missing-=covered;chosen.append(name)
    return chosen,missing
```

</details>

```bash
python scripts/check.py 93-test-selection
python scripts/check.py 93-test-selection --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

可信玩具库注入 Mutation，固定时比全/覆盖贪/风险加权。报变异杀死、假绿、耗时未覆；模拟陈旧覆盖，保必选/全发布。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
