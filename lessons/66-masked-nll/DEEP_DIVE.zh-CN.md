# 交叉熵归约、Mask 与梯度

[English](DEEP_DIVE.md) · [主讲义](README.zh-CN.md) · [课程首页](../../README.zh-CN.md)

**进阶研读 · 建议 2–4 小时**

## 1. 第一性原理与复杂度

logits z、目标 y，NLL=logsumexp(z)−z_y，梯度 softmax_j−1[j=y]。Mask 同时排除分子分母；因果训练标签移一，回答 Mask 可不计 Prompt loss 仍条件化。Token 均值与序列均值权长回答不同。

## 2. 手算与反例

活跃损失 [1,3]、Padding 99，均值2非103/3。长度1 loss1、长度3 各3，Token 均2.5，序列均2。

## 3. 分层实验与研究

手推梯度有限差分验极值；不等长比较 Token/序列均值，验证 Padding 梯度零、全 Mask 策略；玩具 Batch 加因果移位与回答 Mask，报有效监督 token 数。

先完成原始 [练习](exercise.py)，使用 `python scripts/check.py 66-masked-nll --exercise` 验收；再独立完成本节扩展，比较 [参考实现](solution.py)。记录数据、版本、种子、基线、变量及逐样例结果。

## 4. 设计评审与验收

先不看代码推导上述机制及例子，解释哪个假设被反例破坏；提交至少一个新增失败测试、扩展实现与实验结果。写明何时不使用本机制、时间空间成本、生产缺口与故障恢复方案。模拟结果不代表生产实测。
