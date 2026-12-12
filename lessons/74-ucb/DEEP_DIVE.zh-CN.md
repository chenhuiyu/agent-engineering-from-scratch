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

<!-- editorial-v1:start -->
## 参考解答与研究验收

**自测题：** 总100，A均.8,n90；B均.6,n10，bonus sqrt(2ln100/n)。谁大？

<details><summary>参考答案</summary>

A≈1.120、B≈1.560，选 B 尽管均低。Bonus 奖不确定，观察后重算；非平稳需窗口/衰减。

</details>

**扩展研究参考方案**

模拟已知率 Bernoulli，等 pulls 多种子比随机/ε/UCB，报累 Regret、奖、臂数；测未访和变率。漂移负载不无条件套平稳保证。

先核验[原始参考实现](solution.py)与[测试](test_lab.py)，再独立实现扩展。记录基线、控制变量、种子、失败样本和实际结果。参考方案不是已运行的扩展实验；不要用教学数值冒充测量。
<!-- editorial-v1:end -->
