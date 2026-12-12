<!-- landing-page -->
# 追踪、指标与调试

[English](README.md) · [课程主页](../../README.zh-CN.md)

**先读完整教材：[TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)**

教材是本课完整的讲授：故事引入、定义、手算例子、失败模式、数学推导和带完整解答的练习 Q1–Q5。本页只是着陆页，教学内容全在教材里。先读教材，再用本页跑实验。

**级别：** 进阶 · **建议用时：** 含练习 3–5 小时 · **前置知识：** 第 6 课和第 14 课，尤其是 Agent 循环与评估

## 本课学什么

- 日志、指标、轨迹、Span、百分位数分别是什么，以及它们之间怎么配合。
- 怎么对一组 Span 做摘要——计数、错误数、最近名次 p95——以及每个数字能说什么、不能说什么。
- 怎么读延迟分布：典型情况看 p50，尾部看 p95；很小样本上的 p95 只是最大值。
- Span 时长之和为什么是工作量而不是延迟，关键路径如何决定顾客的感受。
- 百分位数为什么不可加：永远不要跨主机平均 p95，也不要跨 Span 相加 p95。
- 轨迹采样如何让它碰到的每一个比率都有偏，以及要记录什么才能修正它。
- 敏感提示词和工具参数为什么默认永远不记录，脱敏在实践里是什么意思。
- 墙钟时间和单调时钟各自回答什么问题，为什么经过的时间要用后者来度量。
- 本课不讲什么：分布式追踪后端、Span 收集、生产采样——教材把这些列为下一步。
- 怎么在没有任何追踪系统的情况下测试摘要函数：计数契约只用样例就能检验。

## 学完标准

- [ ] 我能讲清关键思想和它们的 trade-off。
- [ ] 我能手算最近名次百分位数。
- [ ] 我的练习通过了给定的测试。
- [ ] 我加了边界例子，并尝试了进阶作业。
- [ ] 我能说清部署到生产还缺什么。

## 跑实验

1. 读 [exercise.py](exercise.py) 和 [test_lab.py](test_lab.py)，运行之前预测每个测试结果。
2. 在 [exercise.py](exercise.py) 里实现 `summarize(spans)`：返回计数、错误数和以毫秒计的 p95，用最近名次 `ceil(0.95 * n)`；空集的 p95 返回 `None`；无效时长抛出 `ValueError`。
3. 用下面的 `--exercise` 命令，对自己的实现跑验收测试。
4. 给测试至少加两个否定或边界例子。
5. 完成实验后再对照参考实现比较你的做法。

```bash
# 从仓库根目录运行：用参考实现跑验收测试
python scripts/check.py 15-observability

# 用 exercise.py 里自己的实现跑同样的测试
python scripts/check.py 15-observability --exercise
```

第一条命令用参考实现跑测试，第二条用你的实现跑同样的测试。两条都必须通过。

测试失败时先读失败信息：它会点名是哪条契约断了。

进阶作业：给 Agent 循环加上结构化轨迹，区分端到端延迟和并行 Span 之和，并对标识符脱敏。
参考设计在教材第 12 节 Q4。

## 链接

- 完整教材：[TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md) · [Full textbook](TEXTBOOK.md)
- 动手实验：[exercise.py](exercise.py)
- 参考实现：[solution.py](solution.py)
- 验收测试：[test_lab.py](test_lab.py)
- 进阶研读：[DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md) · [Deep dive](DEEP_DIVE.md)
