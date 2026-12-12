<!-- landing-page -->
# 版本化记忆与冲突处理

[English](README.md) · [课程主页](../../README.zh-CN.md)

**先读完整教材：[TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)**

教材是本课完整的讲授：故事引入、定义、手算例子、失败模式、数学推导和带完整解答的练习 Q1–Q5。本页只是着陆页，教学内容全在教材里。先读教材，再用本页跑实验。

**级别：** L3 · **建议用时：** 含练习 60–120 分钟 · **前置知识：** 第 6 课和第 13 课，尤其是持久化状态

## 本课学什么

- 事实、版本、来源、冲突、墓碑分别是什么，以及它们之间怎么配合。
- 乐观并发怎么用一次比较，把静默覆盖变成显式冲突。
- 缺失的事实为什么版本是 0，以及每次被接受的写入为什么恰好加一。
- 怎么从冲突中恢复：重新读、重新决定、再用新鲜的期望写入。
- 到达顺序为什么不是因果顺序，迟到的写入为什么必须按版本来判断。
- 墓碑是干什么用的，以及物理删除为什么会让过期写入复活事实。
- 竞争如何改变成本：期望尝试次数、丢失更新、什么时候该换机制。
- 版本检查做不到什么：多事实原子性、持久性、检查本身的原子性。
- 四种冲突策略——比较并交换、最后写入者胜、字段合并、拒绝——如何比较。
- 怎么在没有任何数据库的情况下测试版本化存储：版本契约只用代码就能检验。

## 学完标准

- [ ] 我能讲清关键思想和它们的 trade-off。
- [ ] 我能手算过期写入、冲突、删除后迟到写入的例子。
- [ ] 我的练习通过了给定的测试。
- [ ] 我加了边界例子，并尝试了进阶作业。
- [ ] 我能说清部署到生产还缺什么。

## 跑实验

1. 读 [exercise.py](exercise.py) 和 [test_lab.py](test_lab.py)，运行之前预测每个测试结果。
2. 在 [exercise.py](exercise.py) 里实现 `update(store, user, key, expected, value, source)`：缺失事实版本为 0，被接受的写入返回新版本，冲突或来源缺失抛出 `ValueError`。
3. 用下面的 `--exercise` 命令，对自己的实现跑验收测试。
4. 给测试至少加两个否定或边界例子。
5. 完成实验后再对照参考实现比较你的做法。

```bash
# 从仓库根目录运行：用参考实现跑验收测试
python scripts/check.py 25-memory-versioning

# 用 exercise.py 里自己的实现跑同样的测试
python scripts/check.py 25-memory-versioning --exercise
```

第一条命令用参考实现跑测试，第二条用你的实现跑同样的测试。两条都必须通过。

测试失败时先读失败信息：它会点名是哪条契约断了。

进阶作业：用 SQLite 条件 `UPDATE` 实现并用两个连接测试；增加删除墓碑、来源可信度、过期和隐私评估。
参考设计在教材第 12 节 Q4。

## 链接

- 完整教材：[TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md) · [Full textbook](TEXTBOOK.md)
- 动手实验：[exercise.py](exercise.py)
- 参考实现：[solution.py](solution.py)
- 验收测试：[test_lab.py](test_lab.py)
- 进阶研读：[DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md) · [Deep dive](DEEP_DIVE.md)
