# 跨流边界在线匹配

[English](DEEP_DIVE.md) · [主讲义](README.zh-CN.md) · [课程首页](../../README.zh-CN.md)

**进阶研读 · 建议 2–4 小时**

## 1. 第一性原理与复杂度

停止匹配增量处理，若后缀是任一模式前缀需缓冲待定。KMP 失配链接避免单模式重复扫描，Aho-Corasick 多模式。声明最早完成匹配及重叠语义，区分 Token ID 与 UTF-8 文本；合法 EOF 才刷新待定。

## 2. 手算与反例

Stop abc，chunks xxa/b/czz 仅输出 xx；逐 chunk 搜索漏。Stop abab 输入 abaX 无匹配最终输出 abaX。

## 3. 分层实验与研究

枚举短串切分，与全流最早匹配切片对比；测重叠、部分 EOF、Unicode 字节、取消；重复前缀负载测缓冲字符及最坏比较数。

先完成原始 [练习](exercise.py)，使用 `python scripts/check.py 69-stop-sequences --exercise` 验收；再独立完成本节扩展，比较 [参考实现](solution.py)。记录数据、版本、种子、基线、变量及逐样例结果。

## 4. 设计评审与验收

先不看代码推导上述机制及例子，解释哪个假设被反例破坏；提交至少一个新增失败测试、扩展实现与实验结果。写明何时不使用本机制、时间空间成本、生产缺口与故障恢复方案。模拟结果不代表生产实测。

<!-- editorial-v1:start -->
## 参考解答与研究验收

**自测题：** Stop="END"，块["abE","N","Dtail"]，用户看到？

<details><summary>参考答案</summary>

仅 ab；缓 E 再 EN 不发，完整 END 停且丢 tail。正常 EOF 无匹配 flush 安全后缀；异常断连按协议不完整态。

</details>

**扩展研究参考方案**

测每切分、多重叠 delimiter、UTF8 边界、空非法 Stop。全拼 Oracle 比增量，验无泄露缓冲有界。独立测取消/EOS；文字匹配非工具授权。

先核验[原始参考实现](solution.py)与[测试](test_lab.py)，再独立实现扩展。记录基线、控制变量、种子、失败样本和实际结果。参考方案不是已运行的扩展实验；不要用教学数值冒充测量。
<!-- editorial-v1:end -->
