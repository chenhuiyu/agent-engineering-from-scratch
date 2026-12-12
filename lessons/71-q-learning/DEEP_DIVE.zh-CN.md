# Off-policy TD 目标与探索

[English](DEEP_DIVE.md) · [主讲义](README.zh-CN.md) · [课程首页](../../README.zh-CN.md)

**进阶研读 · 建议 2–4 小时**

## 1. 第一性原理与复杂度

Q-learning Q←Q+α[r+γ max Q'−Q]；SARSA 用行为策略采样下一动作。Off-policy 目标异于探索行为。表格平稳 MDP 收敛需访问充分与合适步长，噪声最大值可高估（Double Q 动机）。真终止零延续，截断可 bootstrap。

## 2. 手算与反例

Q=2、r=1、γ=.9、next max4、α=.5 得目标4.6、新3.3；终止目标1、新1.5；探索下一 Q=0 时 SARSA 目标1。

## 3. 分层实验与研究

随机小网格同探索/种子训练 Q/SARSA，报奖励、访问、相对最优 Q 误差、模拟不安全路径率；噪声零均值动作加 Double Q 检查 max 偏差。

先完成原始 [练习](exercise.py)，使用 `python scripts/check.py 71-q-learning --exercise` 验收；再独立完成本节扩展，比较 [参考实现](solution.py)。记录数据、版本、种子、基线、变量及逐样例结果。

## 4. 设计评审与验收

先不看代码推导上述机制及例子，解释哪个假设被反例破坏；提交至少一个新增失败测试、扩展实现与实验结果。写明何时不使用本机制、时间空间成本、生产缺口与故障恢复方案。模拟结果不代表生产实测。
