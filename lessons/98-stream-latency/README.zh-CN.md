<!-- landing-page -->
# 第一个 token 就是一个承诺：流式延迟

[English](README.md) · [课程主页](../../README.zh-CN.md)

**阅读完整章节：[TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)**

教材章节是本课的完整内容：故事、定义、算过的例子、失败模式、数学和带完整解答的习题 Q1–Q5。本页只是着陆页，所有教学都在教材里。先读教材章节，用本页跑实验。

**级别：** L5 · **建议用时：** 含练习 90–180 分钟 · **前置知识：** 第 19 课和第 58 课，尤其是流式传输（第 19 课）和连续批处理（第 58 课）

## 学完本课，你会

- 说清首 token 延迟、token 间隔和吞吐量各自度量什么，以及为什么它们是三个不同的数字。
- 说清三个数字由一个恒等式连在一起，以及哪个杠杆动哪个数字。
- 说清平均间隔为什么可能和真实间隔哪一个都对不上，以及应该改报什么。
- 说清按 token 平均和按请求平均回答不同的问题，以及为什么必须说清算的是哪一个。
- 说清批处理怎样把总耗时恒等式的两项往相反方向拉。
- 分清启动慢、流中卡顿和队列过载。
- 说清这个度量做不到什么：百分位、goodput 和时钟校准在它之外。
- 不用任何服务器测试延迟度量：约定只靠代码就能检查。

## 完成标准

- [ ] 我能解释 TTFT、平均间隔和吞吐量，并徒手算出一条 trace 的三个数。
- [ ] 我能从定义推导本章的关键恒等式。
- [ ] 我能跟突发例子讲清平均间隔为什么误导。
- [ ] 我的练习通过了提供的测试。
- [ ] 我加了边界情况并尝试了拓展作业。
- [ ] 我能说清生产部署还缺什么。

## 跑实验

1. 先读 [exercise.py](exercise.py) 和 [test_lab.py](test_lab.py)，运行之前先预测每个测试的结果。
2. 在 [exercise.py](exercise.py) 里实现 `latency(start, times)`：返回 `(first_latency, mean_gap, throughput)`，未定义的量返回 `None`。
3. 用下面带 `--exercise` 的命令对自己的实现跑验收测试。
4. 给测试至少加两个否定或边界情况。
5. 先自己尝试，再对照参考实现。

```bash
# 在仓库根目录：对参考实现跑验收测试
python scripts/check.py 98-stream-latency

# 对 exercise.py 里自己的实现跑同样的测试
python scripts/check.py 98-stream-latency --exercise
```

第一条命令对参考实现跑测试，第二条对你自己的实现跑同样的测试，两条都要通过。

测试失败时先读失败信息：它指明了哪条约定被打破。

拓展作业：自己跑十次收集 TTFT，用 nearest-rank 方法算 p50 和 p95，对照自选的 TTFT SLO 报告 goodput。参考设计在教材第 12 节 Q4。

## 链接

- 完整教材：[TEXTBOOK.md](TEXTBOOK.md) · [完整教材](TEXTBOOK.zh-CN.md)
- 动手实验：[exercise.py](exercise.py)
- 参考实现：[solution.py](solution.py)
- 验收测试：[test_lab.py](test_lab.py)
- 进阶研读：[DEEP_DIVE.md](DEEP_DIVE.md) · [进阶研读](DEEP_DIVE.zh-CN.md)
