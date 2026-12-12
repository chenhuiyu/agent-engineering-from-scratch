# 有限样本无偏 pass@k

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../46-grouped-eval-splits/README.zh-CN.md)

**L5 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学

n 个采样补全中 c 个正确时，HumanEval 估计为 1−C(n−c,k)/C(n,k)，假设补全可交换且独立生成、n≥k。用乘积计算无成功概率，避免巨大组合数。按题平均而非混合全部补全；相关样本或测试泄漏改变解释。

![Unbiased finite-sample pass@k](../../docs/diagrams/mermaid/62-pass-at-k-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Sample n completions"] -->
    B["Count c correct"] -->
    C["No-success probability"] -->
    D["One minus product"]
```
</details>

## 2. 手算案例

n=5,c=2,k=2 时结果 1−3/5×2/4=.7。

## 3. 动手实验

实现校验整数约束、使用稳定乘积的 pass@k。

先阅读[测试](test_lab.py)，独立完成[练习代码](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 62-pass-at-k --exercise
python scripts/check.py 62-pass-at-k
```

## 4. 消融与进阶研究

固定 n 与题集比较 pass@1、pass@5、token 成本；按题而非补全 bootstrap。

固定种子、输入及预算，先定义基线和成功指标；记录失败样本与所有版本。明确教学组件与真实生产系统或完整论文复现的差别。

## 5. 验收

通过测试、补充一个边界反例、提交手算推导及可复现实验报告。解释时间/空间复杂度、假设与生产缺口。

## 6. 一手阅读

- https://arxiv.org/abs/2107.03374

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

pass@k 估 k 样本至少一对概率。n样c成功，均匀子集估 1−C(n−c,k)/C(n,k)，k超失败数分子零。测候选可用性非验证器选择/部署成功。

### 先预测，再看答案

**问题：** n5,c2,k2，估计值？与随机选一个比。

<details><summary>完整参考解析</summary>

1−C(3,2)/C(5,2)=.7，随机一个 .4。Oracle best-of-two 非验证器保证 .7；有限样估计勿直接套独立近似。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def pass_at_k(n,c,k):
    if any(type(x) is not int for x in (n,c,k)) or not 0<=c<=n or not 1<=k<=n:
        raise ValueError("invalid sample counts")
    if n-c<k:return 1.
    import math
    # log1p retains accuracy when c is small compared to n
    return -math.expm1(sum(math.log1p(-c/(n-i)) for i in range(k)))
```

</details>

```bash
python scripts/check.py 62-pass-at-k
python scripts/check.py 62-pass-at-k --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

小 n 枚举 k 子集验式，测 c0/cn/kn/k>n非法。固定池测真验证器，报 oracle、选择正确及生成预算。按任务不确定非所有回答独立题。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
