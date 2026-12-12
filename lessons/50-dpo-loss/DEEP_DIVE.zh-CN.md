# 偏好 Logit 与参考锚定

[English](DEEP_DIVE.md) · [主讲义](README.zh-CN.md) · [课程首页](../../README.zh-CN.md)

**进阶研读 · 建议 2–4 小时**

## 1. 第一性原理与复杂度

DPO margin 为策略选/拒 log 概率差减参考差；loss=−logσ(βm)=softplus(−βm)，对 m 导数 −βσ(−βm)，强调低 margin。依赖偏好模型及固定参考，不需在线奖励采样却不保证事实正确。

## 2. 手算与反例

策略/参考 margin 相同 m=0，loss=log2、导数 −β/2；大正 margin 饱和，大负用稳定 softplus 防溢出。

## 3. 分层实验与研究

有限差分验梯度与极端值；合成偏好训练双动作策略，扫描 β/噪声标签，测留出偏好准确、参考 KL、长度偏差；序列求和与长度归一是不同目标。

先完成原始 [练习](exercise.py)，使用 `python scripts/check.py 50-dpo-loss --exercise` 验收；再独立完成本节扩展，比较 [参考实现](solution.py)。记录数据、版本、种子、基线、变量及逐样例结果。

## 4. 设计评审与验收

先不看代码推导上述机制及例子，解释哪个假设被反例破坏；提交至少一个新增失败测试、扩展实现与实验结果。写明何时不使用本机制、时间空间成本、生产缺口与故障恢复方案。模拟结果不代表生产实测。

<!-- editorial-v1:start -->
## 参考解答与研究验收

**自测题：** 策略 chosen/rejected logp −2,−3；参考−2.5,−3.5；β=.1，margin/loss？

<details><summary>参考答案</summary>

策略差1参考差1，相对 margin0，Loss log2≈.6931。两策略 logp 同增不改该配对差。稳定 Softplus 防极负 logit 溢出。

</details>

**扩展研究参考方案**

有限差分验 softplus(−βΔ) 梯度、β/极端 logit。构长度平衡偏好对，比无参考差与 DPO margin，留出报偏好准确/长度/KL。单标量 Loss 不推对齐或训练质量。

先核验[原始参考实现](solution.py)与[测试](test_lab.py)，再独立实现扩展。记录基线、控制变量、种子、失败样本和实际结果。参考方案不是已运行的扩展实验；不要用教学数值冒充测量。
<!-- editorial-v1:end -->
