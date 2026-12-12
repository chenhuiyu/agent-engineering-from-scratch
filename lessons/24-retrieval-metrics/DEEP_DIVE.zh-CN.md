# 指标推导与聚合

[English](DEEP_DIVE.md) · [主讲义](README.zh-CN.md) · [课程首页](../../README.zh-CN.md)

**进阶研读 · 建议 2–4 小时**

## 1. 第一性原理与复杂度

Recall@k 为唯一命中/相关数，RR 为首相关位置倒数，nDCG 为折扣收益/理想 DCG。声明二元/分级 Gain 和空 qrels 策略。Macro 等权查询，Micro Recall 按相关项数加权。未标注文档谨慎解释。

## 2. 手算与反例

R={A,B}、排名 [X,A,C,B]、k=3：Recall=.5、RR=.5、nDCG≈.387。

## 3. 分层实验与研究

实现重复、分级、短排名及无相关项测试；比较 Macro/Micro、配对排序差，按查询 Bootstrap 和标注覆盖；检索分不等于答案准确率。

先完成原始 [练习](exercise.py)，使用 `python scripts/check.py 24-retrieval-metrics --exercise` 验收；再独立完成本节扩展，比较 [参考实现](solution.py)。记录数据、版本、种子、基线、变量及逐样例结果。

## 4. 设计评审与验收

先不看代码推导上述机制及例子，解释哪个假设被反例破坏；提交至少一个新增失败测试、扩展实现与实验结果。写明何时不使用本机制、时间空间成本、生产缺口与故障恢复方案。模拟结果不代表生产实测。

<!-- editorial-v1:start -->
## 参考解答与研究验收

**自测题：** 相关 {A,C}，返回 [X,A,B]，k3。算 Recall、Precision、RR。

<details><summary>参考答案</summary>

一命中 Recall=1/2、Precision=1/3、RR=1/2。二元 nDCG=0.6309/1.6309≈.3869。首命中高不能证明多跳全证据。

</details>

**扩展研究参考方案**

逐查询算再 Macro；定义空 qrels 并排名前去重。测分级相关、k0、平局无相关及重复 ID。回答准确独立，同查询配对不确定。

先核验[原始参考实现](solution.py)与[测试](test_lab.py)，再独立实现扩展。记录基线、控制变量、种子、失败样本和实际结果。参考方案不是已运行的扩展实验；不要用教学数值冒充测量。
<!-- editorial-v1:end -->
