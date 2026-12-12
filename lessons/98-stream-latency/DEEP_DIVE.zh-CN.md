# 延迟分布、吞吐与 SLO Goodput

[English](DEEP_DIVE.md) · [主讲义](README.zh-CN.md) · [课程首页](../../README.zh-CN.md)

**进阶研读 · 建议 2–4 小时**

## 1. 第一性原理与复杂度

TTFT 首输出时刻减请求起点，ITL 为相邻间隔非完成/token 数。按 token 与按请求聚合权重不同。吞吐为墙钟区间生成 token，Goodput 为满足显式 SLO 的成功请求/区间；尽可能独立埋点 prefill、排队、decode、传输。

## 2. 手算与反例

起0、token .5/.7/1，TTFT .5、间隔 .2/.3、均.25、端到端3/s；A2 token B100 token 时 token 加权偏 B，按请求均值是另一问题。

## 3. 分层实验与研究

生成混长度及排队尖峰时间轨迹，报 TTFT p50/p95、ITL 分布、吞吐、Goodput，超时空响应分开；同轨迹比批处理，真实引擎可选需固定硬件模型并发与同步。

先完成原始 [练习](exercise.py)，使用 `python scripts/check.py 98-stream-latency --exercise` 验收；再独立完成本节扩展，比较 [参考实现](solution.py)。记录数据、版本、种子、基线、变量及逐样例结果。

## 4. 设计评审与验收

先不看代码推导上述机制及例子，解释哪个假设被反例破坏；提交至少一个新增失败测试、扩展实现与实验结果。写明何时不使用本机制、时间空间成本、生产缺口与故障恢复方案。模拟结果不代表生产实测。

<!-- editorial-v1:start -->
## 参考解答与研究验收

**自测题：** 起0，token 时刻[.5,.7,1.0]秒，TTFT/平均 ITL？

<details><summary>参考答案</summary>

TTFT .5s，间隔.2/.3均.25s；端到端3/s非 ITL 倒数因含 TTFT。单 token 无 ITL 观测。

</details>

**扩展研究参考方案**

造混长度尖峰超时轨迹，报 TTFT p50/p95、token/请求 ITL、吞吐 Goodput 及排除空响应。同轨迹比调度；真引擎固定版本硬件并发同步测。

先核验[原始参考实现](solution.py)与[测试](test_lab.py)，再独立实现扩展。记录基线、控制变量、种子、失败样本和实际结果。参考方案不是已运行的扩展实验；不要用教学数值冒充测量。
<!-- editorial-v1:end -->
