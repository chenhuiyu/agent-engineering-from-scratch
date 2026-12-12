<!-- landing-page -->
# 数值稳定性与采样

[English](README.md) · [课程主页](../../README.zh-CN.md)

**先读完整教材：[TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)**

教材是本课完整的讲授：故事引入、定义、手算例子、失败模式、数学推导和带完整解答的练习 Q1–Q5。本页只是着陆页，教学内容全在教材里。先读教材，再用本页跑实验。

**级别：** 核心 · **建议用时：** 3–5 小时（含练习） · **前置知识：** 第 4–5 课，尤其是模型输出与工具调用

## 本课学什么

- logit、softmax 分布、温度和熵分别是什么，以及它们之间怎么配合。
- 怎么在取指数之前减去最大值，算出数值稳定的 softmax。
- 温度怎样通过除 logit 之间的差距来重塑分布，且不给它们重新排序。
- 怎样用熵度量分布的分散程度，以及熵能说明什么、不能说明什么。
- 贪心解码、温度采样、top-k 和 nucleus（top-p）采样有什么区别，各自适合什么时候。
- 为什么错误 token 上的尖锐分布仍然是错的，以及为什么温度是一种策略、不是一种度量。
- 实验里的关卡怎样拒绝空 logit、非有限值和不为正的温度。
- 生产在教学分布之上还要加什么：带种子的采样、top-p，以及留出的生成评估。
- 本课不讲什么：从分布里抽取 token——教材把这列为下一步。
- 怎么在没有任何模型的情况下测试分布：溢出的例子只用数字就能检验。

## 学完标准

- [ ] 我能讲清关键思想和它们的 trade-off。
- [ ] 我能手算稳定的 softmax 和熵。
- [ ] 我的练习通过了给定的测试。
- [ ] 我加了边界例子，并尝试了进阶作业。
- [ ] 我能说清部署到生产还缺什么。

## 跑实验

1. 读 [exercise.py](exercise.py) 和 [test_lab.py](test_lab.py)，运行之前预测每个测试结果。
2. 在 [exercise.py](exercise.py) 里实现 `distribution(logits, temperature=1)`：它返回归一化的概率，取指数之前减去最大值，非法的输入报 `ValueError`。
3. 用下面的 `--exercise` 命令，对自己的实现跑验收测试。
4. 给测试至少加两个否定或边界例子。
5. 完成实验后再对照参考实现比较你的做法。

```bash
# 从仓库根目录运行：用参考实现跑验收测试
python scripts/check.py 18-sampling

# 用 exercise.py 里自己的实现跑同样的测试
python scripts/check.py 18-sampling --exercise
```

第一条命令用参考实现跑测试，第二条用你的实现跑同样的测试。两条都必须通过。

测试失败时先读失败信息：它会点名是哪条契约断了。

进阶作业：用排好序的概率和确定性的带种子抽取实现 top-p 采样，并把经验频率跟解析分布对照。
参考设计在教材第 12 节 Q4–Q5。

## 链接

- 完整教材：[TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md) · [Full textbook](TEXTBOOK.md)
- 动手实验：[exercise.py](exercise.py)
- 参考实现：[solution.py](solution.py)
- 验收测试：[test_lab.py](test_lab.py)
- 进阶研读：[DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md) · [Deep dive](DEEP_DIVE.md)
