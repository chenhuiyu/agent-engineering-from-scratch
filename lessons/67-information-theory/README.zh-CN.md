# 熵、交叉熵与 KL 散度

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../66-masked-nll/README.zh-CN.md)

**L1 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学或工程契约

离散 p,q 中 H(p)=−Σp log p，KL(p||q)=Σp log(p/q)。支持集兼容时 H(p,q)=H(p)+KL。p>0 且 q=0 的事件使 KL 无穷大，p=0 贡献零。KL 非对称且并非距离度量，自然对数单位为 nat。

![Entropy, cross-entropy and KL divergence](../../docs/diagrams/mermaid/67-information-theory-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Probability distributions"] -->
    B["Entropy terms"] -->
    C["Support check"] -->
    D["KL divergence"]
```
</details>

## 2. 手算或故障案例

p=[.5,.5] 时熵 log2；KL(p||p)=0；KL([1,0]||[0,1])=∞。

## 3. 动手实验

information(p,q) 返回熵与 KL；校验类别概率与支持集。

阅读[测试](test_lab.py)，独立实现[练习](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 67-information-theory --exercise
python scripts/check.py 67-information-theory
```

## 4. 消融与研究作业

绘制 temperature 扫描的熵，比较尖峰分布下两个方向的 KL。

比较前固定数据/负载、种子、版本、评价协议与预算。记录全部失败与不确定性，不将离线模拟器冒充生产或真实模型结果。

## 5. 验收

通过测试，推导核心公式或不变量，补一个原创边界反例，说明时间/空间复杂度及生产局限。

## 6. 延伸阅读

- https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.entropy.html

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

熵 H(P)=−Σp log p 衡不确定；交叉熵 H(P,Q)=−Σp log q 衡用 Q 编 P 成本；KL=交叉熵−熵≥0、非对称，P 正 Q 零则无穷；0log0 极限零。

### 先预测，再看答案

**问题：** P=[.5,.5]、Q=[.9,.1]，算自然单位熵与 KL。

<details><summary>完整参考解析</summary>

H=.6931；交叉熵=−.5ln(.09)≈1.2040；KL≈.5108，反向不同。q0 p正无穷，平滑改变分布才有限。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def information(p,q):
    import math
    if not p or len(p)!=len(q) or any(not math.isfinite(x) or x<0 for x in (*p,*q)) or not all(math.isclose(sum(v),1,abs_tol=1e-9) for v in (p,q)):
        raise ValueError("invalid distributions")
    entropy=-sum(x*math.log(x) for x in p if x>0)
    if any(x>0 and y==0 for x,y in zip(p,q)):return entropy,math.inf
    return entropy,sum(x*(math.log(x)-math.log(y)) for x,y in zip(p,q) if x>0)
```

</details>

```bash
python scripts/check.py 67-information-theory
python scripts/check.py 67-information-theory --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

随机归一验均匀熵最大及 KL 恒等，测零、非法和、底。固定 logits 画温度/熵。熵为不确定非正确，校准结果独立。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
