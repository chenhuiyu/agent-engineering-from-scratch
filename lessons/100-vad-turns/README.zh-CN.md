<!-- landing-page -->
# 用户什么时候讲完？带迟滞的语音轮次

[English](README.md) · [课程主页](../../README.zh-CN.md)

**阅读完整章节：[TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)**

教材章节是本课的完整内容：故事、定义、算过的例子、失败模式、数学和带完整解答的习题 Q1–Q5。本页只是着陆页，所有教学都在教材里。先读教材章节，用本页跑实验。

**级别：** L5 · **建议用时：** 含练习 90–180 分钟 · **前置知识：** 第 98 课和第 99 课，尤其是流式延迟（第 98 课）和时间对齐（第 99 课）

## 学完本课，你会

- 说清帧、起始和结束阈值、迟滞、片段是什么，以及它们怎么配合。
- 说清为什么一帧安静永远结束不了一个轮次，一帧语音永远开始不了一个轮次。
- 说清轮次起点为什么回溯，终点为什么排除尾部静音。
- 说清四个状态——IDLE、ARMING、ACTIVE、CLOSING——和它们的不变量怎样让检测器可以测试。
- 说清起始和端点延迟怎样把阈值换算成毫秒，每帧要付出什么。
- 说清端点延迟为什么加到模型的首 token 延迟上，哪一半是模型修不掉的。
- 说清什么时候用固定阈值、ASR 证据、对话状态做端点判断。
- 不用任何音频测试轮次检测器：约定只靠代码就能检查。

## 完成标准

- [ ] 我能解释起始、结束、迟滞和片段，并徒手跟一串帧。
- [ ] 我能跟 120 毫秒和 240 毫秒停顿的例子讲清为什么一个合并、一个切开。
- [ ] 我的练习通过了提供的测试。
- [ ] 我加了边界情况并尝试了拓展作业。
- [ ] 我能说清生产部署还缺什么。

## 跑实验

1. 先读 [exercise.py](exercise.py) 和 [test_lab.py](test_lab.py)，运行之前先预测每个测试的结果。
2. 在 [exercise.py](exercise.py) 里实现 `segments(frames, onset, offset)`：返回半开 `(start, end)` 语音区间，排除确认结束用的尾部静音。
3. 用下面带 `--exercise` 的命令对自己的实现跑验收测试。
4. 给测试至少加两个否定或边界情况。
5. 先自己尝试，再对照参考实现。

```bash
# 在仓库根目录：对参考实现跑验收测试
python scripts/check.py 100-vad-turns

# 对 exercise.py 里自己的实现跑同样的测试
python scripts/check.py 100-vad-turns --exercise
```

第一条命令对参考实现跑测试，第二条对你自己的实现跑同样的测试，两条都要通过。

测试失败时先读失败信息：它指明了哪条约定被打破。

拓展作业：给问答游戏和听写应用在 20 毫秒帧上选阈值，算每个的端点延迟，并为差别辩护。参考设计在教材第 12 节 Q4。

## 链接

- 完整教材：[TEXTBOOK.md](TEXTBOOK.md) · [完整教材](TEXTBOOK.zh-CN.md)
- 动手实验：[exercise.py](exercise.py)
- 参考实现：[solution.py](solution.py)
- 验收测试：[test_lab.py](test_lab.py)
- 进阶研读：[DEEP_DIVE.md](DEEP_DIVE.md) · [进阶研读](DEEP_DIVE.zh-CN.md)
- 课程 capstone：[capstone](../../capstone/README.zh-CN.md)
