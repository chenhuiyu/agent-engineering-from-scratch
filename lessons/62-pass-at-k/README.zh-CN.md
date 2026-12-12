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
