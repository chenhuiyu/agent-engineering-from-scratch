# 推测采样的分布修正

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../18-sampling/README.zh-CN.md)

**L5 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学

目标 p 与草稿 q：x~q 后以 min(1,p(x)/q(x)) 接受；拒绝质量为 1−Σmin(p,q)。从归一化正残差 (p−q)+ 重采样。接受质量与残差质量之和严格等于 p。本单 token 解析实验不实现多 token 验证或真实加速。

![Speculative sampling distribution correction](../../docs/diagrams/mermaid/57-speculative-sampling-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Draft q and target p"] -->
    B["Accepted min(p,q)"] -->
    C["Residual positive mass"] -->
    D["Exact target p"]
```
</details>

## 2. 手算案例

p=[.8,.2],q=[.5,.5]：接受质量 [.5,.2]、拒绝 .3、残差 [.3,0]。

## 3. 动手实验

实现分布修正并返回未归一化接受质量和残差，拒绝非法分布。

先阅读[测试](test_lab.py)，独立完成[练习代码](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 57-speculative-sampling --exercise
python scripts/check.py 57-speculative-sampling
```

## 4. 消融与进阶研究

从修正混合分布采样，与目标频率及置信区间比较，测草稿散度增加时的接受率。

固定种子、输入及预算，先定义基线和成功指标；记录失败样本与所有版本。明确教学组件与真实生产系统或完整论文复现的差别。

## 5. 验收

通过测试、补充一个边界反例、提交手算推导及可复现实验报告。解释时间/空间复杂度、假设与生产缺口。

## 6. 一手阅读

- https://arxiv.org/abs/2211.17192

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

推测采样草稿 q 提议，目标 p 接受或修正。接受质量 min(p,q)，拒绝质量为正残差和。合法分布下归一残差抽样恢复目标分布。多 token 验证需条件前缀。

### 先预测，再看答案

**问题：** p=[.8,.2]、q=[.5,.5]，推接受、拒绝及最终质量。

<details><summary>完整参考解析</summary>

提0必接受、1接受.4；接受[.5,.2]、R=.3、残差[.3,0]、最终[.8,.2]。q(x)=0不提，R0不拒。接受率=1−TV非加速。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def correction(p,q):
    import math
    if not p or len(p)!=len(q) or any(not math.isfinite(x) or x<0 for x in (*p,*q)) or not all(math.isclose(sum(x),1,abs_tol=1e-9) for x in (p,q)):
        raise ValueError("invalid distributions")
    return [min(a,b) for a,b in zip(p,q)],[max(0,a-b) for a,b in zip(p,q)]
```

</details>

```bash
python scripts/check.py 57-speculative-sampling
python scripts/check.py 57-speculative-sampling --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

固定 p 扫 q，朴素和修正采样比经验频率、二项不确定与精确接受。扩两步条件树枚举序列 oracle。加速需草稿成本、目标验证、块长、bonus、批；真实引擎另测。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
