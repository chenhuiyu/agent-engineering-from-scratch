# Origin 校验与连接时执行

[English](DEEP_DIVE.md) · [主讲义](README.zh-CN.md) · [课程首页](../../README.zh-CN.md)

**进阶研读 · 建议 2–4 小时**

## 1. 第一性原理与复杂度

Origin 为 Scheme、规范主机及端口。先解析拒凭证歧义，再精确白名单。URL 校验仅一层，DNS 可指禁地址，重定向改变目的，再解析可变；可信代理连接时执行解析目的及重定向复验，仅受控本地测。

## 2. 手算与反例

允许 api.example.com 不含 api.example.com.evil.test，带凭证 URL 可让可见前缀误导；重定向另一 Origin 需新授权不可复用。

## 3. 分层实验与研究

纯解析样例含 scheme/port/凭证、编码分隔、畸形主机、重定向；分别模拟 DNS/连接策略用合成地址，比仅语法与端到端拒绝；不网络请求或真实内部探测。

先完成原始 [练习](exercise.py)，使用 `python scripts/check.py 95-egress-policy --exercise` 验收；再独立完成本节扩展，比较 [参考实现](solution.py)。记录数据、版本、种子、基线、变量及逐样例结果。

## 4. 设计评审与验收

先不看代码推导上述机制及例子，解释哪个假设被反例破坏；提交至少一个新增失败测试、扩展实现与实验结果。写明何时不使用本机制、时间空间成本、生产缺口与故障恢复方案。模拟结果不代表生产实测。

<!-- editorial-v1:start -->
## 参考解答与研究验收

**自测题：** 允许 https://api.example.com，https://api.example.com.evil.test 可？重定向另 Origin？

<details><summary>参考答案</summary>

均不自动允许。精确主机不同，重定向另授权；按契约拒凭证歧义，连接执行考虑解析目的。仅合成/本地样例。

</details>

**扩展研究参考方案**

纯解析样例 scheme/host/port 畸形重定向，模拟解析器/连接策略，比语法与连接执行；不真实内部探测，记代理及重定向复验。

先核验[原始参考实现](solution.py)与[测试](test_lab.py)，再独立实现扩展。记录基线、控制变量、种子、失败样本和实际结果。参考方案不是已运行的扩展实验；不要用教学数值冒充测量。
<!-- editorial-v1:end -->
