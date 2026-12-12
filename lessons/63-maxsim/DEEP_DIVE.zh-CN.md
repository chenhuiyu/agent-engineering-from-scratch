# 后交互与池化向量

[English](DEEP_DIVE.md) · [主讲义](README.zh-CN.md) · [课程首页](../../README.zh-CN.md)

**进阶研读 · 建议 2–4 小时**

## 1. 第一性原理与复杂度

MaxSim 为每个 query token 对文档 token 最大点积再求和，保 token 证据而非平均。长文有更多取最大机会；归一向量约束尺度。朴素 O(QDdim)，每文档 O(Ddim) 存储，需候选剪枝压缩。查询 sum/mean 改尺度。

## 2. 手算与反例

查询 [1,0]、[0,1]，文档含两精确向量 MaxSim=2，仅 [1,0] 得1；池化可能模糊两线索是否各存在。

## 3. 分层实验与研究

构造干扰丰富、缺/重复线索文档；归一 token 比较均值余弦/MaxSim；扫描候选数和压缩，报召回、nDCG、运算、存储；含负点积与重复查询 token。

先完成原始 [练习](exercise.py)，使用 `python scripts/check.py 63-maxsim --exercise` 验收；再独立完成本节扩展，比较 [参考实现](solution.py)。记录数据、版本、种子、基线、变量及逐样例结果。

## 4. 设计评审与验收

先不看代码推导上述机制及例子，解释哪个假设被反例破坏；提交至少一个新增失败测试、扩展实现与实验结果。写明何时不使用本机制、时间空间成本、生产缺口与故障恢复方案。模拟结果不代表生产实测。

<!-- editorial-v1:start -->
## 参考解答与研究验收

**自测题：** 相似矩阵行 query [[.9,.2],[.3,.8]]，MaxSim？删第二 doc token 呢？

<details><summary>参考答案</summary>

.9+.8=1.7；删后 .9+.3=1.2。和受 Query 长度影响，Padding Mask；m/n 个 d 维朴素 O(mnd)。

</details>

**扩展研究参考方案**

需不同局部事实查询，比 pooled cosine/MaxSim，固定向量候选。测空、padding、维度、平局；报相关指标索引延迟，Late Interaction 非逻辑蕴含证明。

先核验[原始参考实现](solution.py)与[测试](test_lab.py)，再独立实现扩展。记录基线、控制变量、种子、失败样本和实际结果。参考方案不是已运行的扩展实验；不要用教学数值冒充测量。
<!-- editorial-v1:end -->
