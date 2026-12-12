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

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

Self-consistency 采多个推理回答聚合规范最终答案，常多数投票。正确稳定出现时利用分歧，但相关错及归一错误减益；增加生成，不验证证据。

### 先预测，再看答案

**问题：** 五独立二元答正确 p=.6，多数正确概率？

<details><summary>完整参考解析</summary>

Σ j3..5 二项=.68256。若完全相关错，多数仍.6。多类时相对多数不同二元绝对多数。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def vote(answers):
    from collections import Counter
    answers=list(answers)
    if not answers:raise ValueError("no samples")
    counts=Counter()
    abstain=0
    for a in answers:
        if a is None or isinstance(a,str) and not a.strip():abstain+=1
        elif isinstance(a,str):counts[a.strip().casefold()]+=1
        else:raise ValueError("invalid answer")
    if not counts:return None,0.,abstain
    winner=min(counts,key=lambda a:(-counts[a],a))
    return winner,counts[winner]/len(answers),abstain
```

</details>

```bash
python scripts/check.py 75-self-consistency
python scripts/check.py 75-self-consistency --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

冻结候选及答案规范，比首选/相对多数/验证/Oracle 等样。潜错扫样本相关，报准确平局 token 不确定。不要求暴露私推理，评价最终答案及证据。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
