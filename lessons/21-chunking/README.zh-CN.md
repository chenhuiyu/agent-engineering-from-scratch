<!-- landing-page -->
# 分块、索引与来源

[English](README.md) · [课程主页](../../README.zh-CN.md)

**先读完整教材：[TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)**

教材是本课完整的讲授：故事引入、定义、手算例子、失败模式、数学推导和带完整解答的练习 Q1–Q5。本页只是着陆页，教学内容全在教材里。先读教材，再用本页跑实验。

**级别：** 核心 · **建议用时：** 3–5 小时（含练习） · **前置知识：** 第 9 课，尤其是 RAG 检索

## 本课学什么

- 分块、窗口、步长、重叠、来源分别是什么，以及它们之间怎么配合。
- 怎么把一篇文档切成带精确半开偏移的重叠窗口。
- 一篇文档产出多少分块，重叠在索引词数上花多少钱。
- 为什么横跨边界的事实检索不出来，重叠能救什么、救不了什么。
- 怎么靠测量、而不是凭偏好选窗口大小和重叠。
- 为什么词只是 token 的教学近似，换成目标 tokenizer 会有什么不同。
- 怎么不用任何模型测试分块器：计数契约只看代码就能核查。

## 学完标准

- [ ] 我能讲清关键思想和它们的权衡。
- [ ] 给定窗口和重叠，我能手算分块数和索引出现次数。
- [ ] 我的练习通过了提供的测试。
- [ ] 我加了边界情形，并尝试了进阶作业。
- [ ] 我能说清上生产还缺什么。

## 跑实验

在仓库根目录下操作，检查脚本才能找到本课。

1. 先读 [exercise.py](exercise.py) 和 [test_lab.py](test_lab.py)，跑之前预测每个测试的结果。
2. 在 [exercise.py](exercise.py) 里实现 `chunk(doc_id, text, size, overlap)`：返回 `(doc_id, start, end, text)` 元组的列表，用词偏移、终点开区间，按 `size - overlap` 滑动，窗口碰到文档末尾就停，空文档返回 `[]`，`overlap >= size` 时抛出 `ValueError`。
3. 用下面的 `--exercise` 命令对你的实现跑验收测试。
4. 给测试至少加两个反例或边界情形。
5. 自己先尝试，之后再对照参考实现。

```bash
# 在仓库根目录下：对参考实现跑验收测试
python scripts/check.py 21-chunking

# 对 exercise.py 里自己的实现跑同样的测试
python scripts/check.py 21-chunking --exercise
```

第一条命令对参考实现跑测试，第二条对你的实现跑同样的测试，两条都要通过。

测试失败时先读失败信息：它点名了哪条契约被破坏了。

进阶作业：实现结构感知的 Markdown 分块，在固定 token 预算下比较召回；做中文分词的基准测试。
参考设计在教材第 12 节 Q4。

## 链接

- 完整教材：[TEXTBOOK.md](TEXTBOOK.md) · [完整教材](TEXTBOOK.zh-CN.md)
- 动手实验：[exercise.py](exercise.py)
- 参考实现：[solution.py](solution.py)
- 验收测试：[test_lab.py](test_lab.py)
- 进阶研读：[DEEP_DIVE.md](DEEP_DIVE.md) · [进阶研读](DEEP_DIVE.zh-CN.md)
