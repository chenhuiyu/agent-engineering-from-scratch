<!-- landing-page -->
# 在补丁点名的行上精确应用补丁

[English](README.md) · [课程主页](../../README.zh-CN.md)

**先读完整教材：[TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)**

教材是本课完整的讲授：故事引入、定义、手算例子、失败模式、数学推导和带完整解答的练习 Q1–Q5。本页只是着陆页，教学内容全在教材里。先读教材，再用本页跑实验。

**级别：** L4 · **建议用时：** 含练习 3–5 小时 · **前置知识：** 第 61 课，尤其是受保护的编辑（第 61 课）

## 本课学什么

- 行、hunk、跨度、陈旧 hunk 和基分别是什么，以及它们之间怎么配合。
- 怎么在应用任何东西之前对照原始文件验证每个 hunk。
- 为什么 hunk 按升序验证、按降序应用。
- 重叠游标怎么抓住声称同一行的 hunk。
- 不调整的升序应用对文件做了什么，移位怎么解释它。
- 怎么算一个 hunk 的移位和它下面一行的新下标。
- 验证的成本怎么随补丁的大小保持线性。
- 两阶段设计和单遍汇编器怎么比较。
- 精确匹配、模糊匹配、diff 解析三者怎么比较。
- 怎么在没有任何 diff 解析器或文件系统的情况下测试补丁器：契约只用代码就能检验。

## 学完标准

- [ ] 我能讲清关键思想和它们的 trade-off。
- [ ] 我能手工按降序应用两个 hunk 的补丁，并说清为什么。
- [ ] 我能算一个 hunk 的移位和它下面一行的新下标。
- [ ] 我的练习通过了给定的测试。
- [ ] 我加了边界例子，并尝试了进阶作业。
- [ ] 我能说清部署到生产还缺什么。

## 跑实验

1. 读 [exercise.py](exercise.py) 和 [test_lab.py](test_lab.py)，运行之前预测每个测试结果。
2. 在 [exercise.py](exercise.py) 里实现 `apply(lines, hunks)`：对照原始行验证全部 hunk，陈旧或重叠的 hunk 抛出 `ValueError`，再按降序应用它们。
3. 用下面的 `--exercise` 命令，对自己的实现跑验收测试。
4. 给测试至少加两个否定或边界例子。
5. 完成实验后再对照参考实现比较你的做法。

```bash
# 从仓库根目录运行：用参考实现跑验收测试
python scripts/check.py 91-line-hunks

# 用 exercise.py 里自己的实现跑同样的测试
python scripts/check.py 91-line-hunks --exercise
```

第一条命令用参考实现跑测试，第二条用你的实现跑同样的测试。两条都必须通过。

测试失败时先读失败信息：它会点名是哪条契约断了。

进阶作业：加入带显式锚点的仅插入 hunk，比较精确匹配与模糊补丁恢复，拒绝歧义匹配。
参考设计在教材第 12 节 Q5。

## 链接

- 完整教材：[TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md) · [Full textbook](TEXTBOOK.md)
- 动手实验：[exercise.py](exercise.py)
- 参考实现：[solution.py](solution.py)
- 验收测试：[test_lab.py](test_lab.py)
- 进阶研读：[DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md) · [Deep dive](DEEP_DIVE.md)
