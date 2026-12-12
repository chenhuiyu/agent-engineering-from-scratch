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
