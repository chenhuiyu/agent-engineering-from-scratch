# DPO 成对偏好损失

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../49-ppo-objective/README.zh-CN.md)

**L5 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学

DPO 将选中与拒绝序列的 log 概率差与冻结参考模型比较。margin m=(logπ_c−logπ_r)−(logπref_c−logπref_r)，损失 softplus(−βm)。使用 max(x,0)+log1p(exp(−abs(x))) 稳定计算，策略/参考的序列 tokenization 与 mask 必须一致。

![Direct preference optimization loss](../../docs/diagrams/mermaid/50-dpo-loss-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Chosen vs rejected"] -->
    B["Reference correction"] -->
    C["β scaled margin"] -->
    D["Stable softplus"]
```
</details>

## 2. 手算案例

策略和参考 margin 相同时损失 log(2)，大正 margin 的损失趋近零。

## 3. 动手实验

实现有限标量 log 概率与正 beta 的 DPO loss。

先阅读[测试](test_lab.py)，独立完成[练习代码](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 50-dpo-loss --exercise
python scripts/check.py 50-dpo-loss
```

## 4. 消融与进阶研究

比较不等长偏好对的序列总和与长度归一化 margin，说明目标差异而非声称两者等价。

固定种子、输入及预算，先定义基线和成功指标；记录失败样本与所有版本。明确教学组件与真实生产系统或完整论文复现的差别。

## 5. 验收

通过测试、补充一个边界反例、提交手算推导及可复现实验报告。解释时间/空间复杂度、假设与生产缺口。

## 6. 一手阅读

- https://arxiv.org/abs/2305.18290

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

DPO 用选/拒回答相对参考策略学习。Logit 比策略相对参考的 log-ratio 差，逻辑损失鼓励提高 chosen margin。β 定尺度并反映假设下 KL 正则目标；偏好质量和长度混杂仍关键。

### 先预测，再看答案

**问题：** 策略 chosen/rejected logp −2,−3；参考−2.5,−3.5；β=.1，margin/loss？

<details><summary>完整参考解析</summary>

策略差1参考差1，相对 margin0，Loss log2≈.6931。两策略 logp 同增不改该配对差。稳定 Softplus 防极负 logit 溢出。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def dpo_loss(chosen,rejected,ref_chosen,ref_rejected,beta):
    import math
    if not all(math.isfinite(x) for x in (chosen,rejected,ref_chosen,ref_rejected,beta)) or beta<=0:
        raise ValueError("invalid parameters")
    x=-beta*((chosen-rejected)-(ref_chosen-ref_rejected))
    return max(x,0)+math.log1p(math.exp(-abs(x)))
```

</details>

```bash
python scripts/check.py 50-dpo-loss
python scripts/check.py 50-dpo-loss --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

有限差分验 softplus(−βΔ) 梯度、β/极端 logit。构长度平衡偏好对，比无参考差与 DPO margin，留出报偏好准确/长度/KL。单标量 Loss 不推对齐或训练质量。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
