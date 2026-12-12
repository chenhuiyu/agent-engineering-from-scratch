# 不确定性下乐观探索与 Regret

[English](DEEP_DIVE.md) · [主讲义](README.zh-CN.md) · [课程首页](../../README.zh-CN.md)

**进阶研读 · 建议 2–4 小时**

## 1. 第一性原理与复杂度

有界平稳 Bandit 的 UCB1 均值+sqrt(2 ln t/n_i)，平衡利用及置信奖励，未访问初始化。iid 有界固定 Gap 下对数 Regret，不代表非平稳 Agent。累计计数与滑窗适应/方差取舍。

## 2. 手算与反例

t=100，A 均值 .6,n90 bonus≈.320，index .920；B .5,n10 bonus≈.960,index1.460，虽均低选 B；Index 非概率。

## 3. 分层实验与研究

种子 Bernoulli 比较随机、ε-greedy、UCB；报相对 Oracle 均值累计伪 Regret、访问及种子区间；中途交换最优臂对比滑窗，不外推平稳定理。

先完成原始 [练习](exercise.py)，使用 `python scripts/check.py 74-ucb --exercise` 验收；再独立完成本节扩展，比较 [参考实现](solution.py)。记录数据、版本、种子、基线、变量及逐样例结果。

## 4. 设计评审与验收

先不看代码推导上述机制及例子，解释哪个假设被反例破坏；提交至少一个新增失败测试、扩展实现与实验结果。写明何时不使用本机制、时间空间成本、生产缺口与故障恢复方案。模拟结果不代表生产实测。
