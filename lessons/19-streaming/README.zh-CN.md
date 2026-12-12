<!-- landing-page -->
# 流式响应与事件组装

[English](README.md) · [课程主页](../../README.zh-CN.md)

**先读完整教材：[TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)**

教材是本课完整的讲授：故事引入、定义、手算例子、失败模式、数学推导和带完整解答的练习 Q1–Q5。本页只是着陆页，教学内容全在教材里。先读教材，再用本页跑实验。

**级别：** 核心 · **建议用时：** 3–5 小时（含练习） · **前置知识：** 第 2 课和第 4 课，尤其是网络分帧与模型输出

## 本课学什么

- 分块、帧、事件、缓冲区、终态标记和 SSE 分别是什么，以及它们之间怎么配合。
- 怎么把拆散的字节缓存起来、等一行完整的行到了，再拼成流式响应。
- 为什么传输分块不是逻辑事件，以及结果为什么不能取决于分块在哪里切开。
- 为什么只有明确的 done 信号才说明响应结束了，而关闭的连接不能。
- 行限制怎样约束缓冲区，以及超长的行、终态之后的事件和缺少 done 信号时会发生什么。
- 为什么不完整的工具参数绝不能执行，以及按 call ID 累积是什么意思。
- 流式传输怎样改变首 token 时间，又不一定改变总时间。
- 生产在教学组装器之上还要加什么：工具调用累积、SSE 分帧、取消和背压。
- 本课不讲什么：执行工具或渲染不完整的文本——教材把这些列为下一步。
- 怎么在没有任何网络的情况下测试组装器：在每种切分下重放同样的字节，只用字节就能检验。

## 学完标准

- [ ] 我能讲清关键思想和它们的 trade-off。
- [ ] 我能手算追踪一条切开的字节流。
- [ ] 我的练习通过了给定的测试。
- [ ] 我加了边界例子，并尝试了进阶作业。
- [ ] 我能说清部署到生产还缺什么。

## 跑实验

1. 读 [exercise.py](exercise.py) 和 [test_lab.py](test_lab.py)，运行之前预测每个测试结果。
2. 在 [exercise.py](exercise.py) 里实现 `assemble(chunks, max_line=4096)`：它拼接 NDJSON 事件 `{"delta": string}` 和 `{"done": true}`，返回拼好的文本，非法的或不完整的流报 `ValueError`。
3. 用下面的 `--exercise` 命令，对自己的实现跑验收测试。
4. 给测试至少加两个否定或边界例子。
5. 完成实验后再对照参考实现比较你的做法。

```bash
# 从仓库根目录运行：用参考实现跑验收测试
python scripts/check.py 19-streaming

# 用 exercise.py 里自己的实现跑同样的测试
python scripts/check.py 19-streaming --exercise
```

第一条命令用参考实现跑测试，第二条用你的实现跑同样的测试。两条都必须通过。

测试失败时先读失败信息：它会点名是哪条契约断了。

进阶作业：加一个按 call ID 累积的工具调用参数累积器，并对照官方规范，比较 SSE 分帧和实验的 NDJSON 协议。
参考设计在教材第 12 节 Q4–Q5。

## 链接

- 完整教材：[TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md) · [Full textbook](TEXTBOOK.md)
- 动手实验：[exercise.py](exercise.py)
- 参考实现：[solution.py](solution.py)
- 验收测试：[test_lab.py](test_lab.py)
- 进阶研读：[DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md) · [Deep dive](DEEP_DIVE.md)
