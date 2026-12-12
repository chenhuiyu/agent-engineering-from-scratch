# 在线 Softmax 与分块 Attention

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../18-sampling/README.zh-CN.md)

**L5 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学

对单 query 分数 s_i 与向量 v_i，维护最大值 m、归一化量 z 和分子 u。新最大值 m' 到来时以 exp(m−m') 重缩放历史状态再加 exp(s−m')。u/z 在浮点误差范围等价精确 Softmax Attention，无需物化概率向量。本实验是 CPU 递推而非 CUDA FlashAttention Kernel。

![Online softmax and tiled attention](../../docs/diagrams/mermaid/54-online-attention-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["New score and value"] -->
    B["Update running max"] -->
    C["Rescale old sums"] -->
    D["Return numerator / z"]
```
</details>

## 2. 手算案例

分数 [1000,1000] 对应值 [2,4] 得 3 且不溢出；新增 1001 必须重缩放历史项。

## 3. 动手实验

实现流式 Attention，拒绝空输入、非有限值、维度不一致。

先阅读[测试](test_lab.py)，独立完成[练习代码](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 54-online-attention --exercise
python scripts/check.py 54-online-attention
```

## 4. 消融与进阶研究

实现两个独立累积块的合并，验证浮点误差下结合律，解释 GPU IO 与 FLOPs 区别。

固定种子、输入及预算，先定义基线和成功指标；记录失败样本与所有版本。明确教学组件与真实生产系统或完整论文复现的差别。

## 5. 验收

通过测试、补充一个边界反例、提交手算推导及可复现实验报告。解释时间/空间复杂度、假设与生产缺口。

## 6. 一手阅读

- https://arxiv.org/abs/2205.14135

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

Attention 是归一加权和；大 logits 直接指数溢出，减共同最大值保比率。在线维护(m,z,u)，新最大到来缩旧和再加新贡献。块合并实数结合但浮点不逐位相同。

### 先预测，再看答案

**问题：** 分数[1000,999]、标量值[2,4]，算稳定输出，朴素 exp 为何失败？

<details><summary>完整参考解析</summary>

权比例[1,e^-1]，归一[.7311,.2689]，输出≈2.53788；exp1000 超常浮点范围。向量值 u 为向量，各分量同缩放。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def attention(pairs):
    import math
    m=float("-inf");z=0.;u=None
    for s,v in pairs:
        v=list(v)
        if not math.isfinite(s) or not v or not all(math.isfinite(x) for x in v):
            raise ValueError("invalid score or value")
        if u is None:u=[0.]*len(v)
        if len(v)!=len(u):raise ValueError("dimension mismatch")
        nxt=max(m,s)
        a=math.exp(m-nxt);b=math.exp(s-nxt)
        z=a*z+b
        u=[a*x+b*y for x,y in zip(u,v)]
        m=nxt
    if u is None:raise ValueError("empty input")
    return [x/z for x in u]
```

</details>

```bash
python scripts/check.py 54-online-attention
python scripts/check.py 54-online-attention --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

固定随机 shape 极分比稳定 Dense、流式、分块；测空/全 Mask 策略及维度。按 dtype 验串逆树容差。GPU IO/延迟需真实 Kernel 同步 Profile，非 CPU 循环推断。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
