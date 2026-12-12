# 在线 Softmax 与稳定 Attention 推导

[English](DEEP_DIVE.md) · [主讲义](README.zh-CN.md) · [课程首页](../../README.zh-CN.md)

**进阶研读 · 建议 2–4 小时**

## 1. 第一性原理与复杂度

块维护 m=max、l=Σexp(s−m)、u=Σexp(s−m)v；合并 m'=max(mA,mB)，l'=e^(mA−m')lA+e^(mB−m')lB，u 同理，输出 u/l。由公因子提出推导，精确算术可结合，无需完整分数矩阵。GPU 速度依内存流量、分块及硬件。

## 2. 手算与反例

A 分数 1000 值2，B 999 值4；m=1000,l=1+e^-1,u=2+4e^-1，输出约 2.538，直接 exp(1000) 溢出。全 Mask 行需显式策略。

## 3. 分层实验与研究

实现块合并，随机及极值比较串行、反序、树合并与稳定全 Softmax；报块大小误差、峰中间元素和 Mask。可选 GPU 固定 dtype/shape/warmup 同步实测，不从 CPU 操作推硬件速度。

先完成原始 [练习](exercise.py)，使用 `python scripts/check.py 54-online-attention --exercise` 验收；再独立完成本节扩展，比较 [参考实现](solution.py)。记录数据、版本、种子、基线、变量及逐样例结果。

## 4. 设计评审与验收

先不看代码推导上述机制及例子，解释哪个假设被反例破坏；提交至少一个新增失败测试、扩展实现与实验结果。写明何时不使用本机制、时间空间成本、生产缺口与故障恢复方案。模拟结果不代表生产实测。

<!-- editorial-v1:start -->
## 参考解答与研究验收

**自测题：** 分数[1000,999]、标量值[2,4]，算稳定输出，朴素 exp 为何失败？

<details><summary>参考答案</summary>

权比例[1,e^-1]，归一[.7311,.2689]，输出≈2.53788；exp1000 超常浮点范围。向量值 u 为向量，各分量同缩放。

</details>

**扩展研究参考方案**

固定随机 shape 极分比稳定 Dense、流式、分块；测空/全 Mask 策略及维度。按 dtype 验串逆树容差。GPU IO/延迟需真实 Kernel 同步 Profile，非 CPU 循环推断。

先核验[原始参考实现](solution.py)与[测试](test_lab.py)，再独立实现扩展。记录基线、控制变量、种子、失败样本和实际结果。参考方案不是已运行的扩展实验；不要用教学数值冒充测量。
<!-- editorial-v1:end -->
