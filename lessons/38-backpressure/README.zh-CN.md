<!-- landing-page -->
# 有界队列与背压

[English](README.md) · [课程主页](../../README.zh-CN.md)

**先读完整教材：[TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)**

教材是本课完整的讲授：故事引入、定义、手算例子、失败模式、数学推导和带完整解答的练习 Q1–Q5。本页只是着陆页，教学内容全在教材里。先读教材，再用本页跑实验。

**级别：** L4 · **建议用时：** 60–120 分钟（含练习） · **前置知识：** 第 6 课（Agent 循环）、第 31 课（速率限制）、第 32 课（预算）

## 本课学什么

- 队列、容量、worker、背压、在途工作分别是什么，以及它们之间怎么配合。
- 怎么手算一条有界流水线：它限制什么、拿着什么、返回什么。
- 利特尔法则是怎么回事，队列什么时候稳定、什么时候无界增长。
- 阻塞、拒绝、丢弃三种队列为什么各适合不同的生产者。
- Worker 失败、无效上界、生产者被取消，各自怎么击破流水线。
- 为什么在途上界是 worker 数加容量，不是单独的容量。
- 流水线在内存上要花多少钱，以及为什么它的结果无界。
- 有界队列什么时候是正确的设计，消息中间件或线程池什么时候更合适。
- 生产在教学流水线之上还要加什么：截止时间、取消、公平性和持久化。
- 本课不讲什么：消息中间件、持久化、调度——教材把这些列为下一步。

## 学完标准

- [ ] 我能讲清关键思想和它们的 trade-off。
- [ ] 我能手算一条流水线，并算出它的上界。
- [ ] 我的练习通过了给定的测试。
- [ ] 我加了边界例子，并尝试了进阶作业。
- [ ] 我能说清部署到生产还缺什么。

## 跑实验

1. 读 [exercise.py](exercise.py) 和 [test_lab.py](test_lab.py)，运行之前预测每个测试结果。
2. 在 [exercise.py](exercise.py) 里实现 `async process(items, fn, workers=3, capacity=2)`：用有界队列，按输入顺序返回结果，向上传播失败，取消剩下的工作。
3. 用下面的 `--exercise` 命令，对自己的实现跑验收测试。
4. 给测试至少加两个否定或边界例子。
5. 完成实验后再对照参考实现比较你的做法。

```bash
# 从仓库根目录运行：用参考实现跑验收测试
python scripts/check.py 38-backpressure

# 用 exercise.py 里自己的实现跑同样的测试
python scripts/check.py 38-backpressure --exercise
```

第一条命令用参考实现跑测试，第二条用你的实现跑同样的测试。两条都必须通过。

测试失败时先读失败信息：它会点名是哪条契约断了。

进阶作业：给每个工作加一个截止时间，让排队的工作过了截止时间就被丢弃而不是处理，并让取消能到达排队的工作。参考设计在教材第 12 节 Q4。

## 链接

- 完整教材：[TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md) · [Full textbook](TEXTBOOK.md)
- 动手实验：[exercise.py](exercise.py)
- 参考实现：[solution.py](solution.py)
- 验收测试：[test_lab.py](test_lab.py)
- 进阶研读：[DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md) · [Advanced reading](DEEP_DIVE.md)
