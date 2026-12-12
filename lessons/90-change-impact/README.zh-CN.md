<!-- landing-page -->
# 改一个模块，找出它可能弄坏的一切

[English](README.md) · [课程主页](../../README.zh-CN.md)

**先读完整教材：[TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)**

教材是本课完整的讲授：故事引入、定义、手算例子、失败模式、数学推导和带完整解答的练习 Q1–Q5。本页只是着陆页，教学内容全在教材里。先读教材，再用本页跑实验。

**级别：** L3 · **建议用时：** 含练习 3–5 小时 · **前置知识：** 第 89 课，尤其是 import 图（第 89 课）

## 本课学什么

- 依赖、反向边、impact 集合、传递闭包和强连通分量分别是什么，以及它们之间怎么配合。
- 怎么从依赖表构建反向图，并广度优先遍历它。
- 为什么被改的模块永远在自己的 impact 集合里。
- `seen` 集合怎么让带环的遍历不至于永远循环。
- 怎么按轮次算 impact 集合，以及轮次什么时候停止。
- 为什么直接依赖者会低估影响，以及低估了多少。
- SCC 压缩怎么把图变成 DAG，同时不改变任何 impact 集合。
- 遍历的成本怎么随图的规模保持线性。
- impact 集合的大小怎么决定它能省多少测试时间。
- 直接依赖者、传递闭包、覆盖率辅助选择三者怎么比较。
- 怎么在没有任何测试套件的情况下测试遍历：契约只用代码就能检验。

## 学完标准

- [ ] 我能讲清关键思想和它们的 trade-off。
- [ ] 我能手工追踪一次遍历的轮次，包括环。
- [ ] 我能区分直接依赖者和传递依赖者，并说清各自回答哪个问题。
- [ ] 我的练习通过了给定的测试。
- [ ] 我加了边界例子，并尝试了进阶作业。
- [ ] 我能说清部署到生产还缺什么。

## 跑实验

1. 读 [exercise.py](exercise.py) 和 [test_lab.py](test_lab.py)，运行之前预测每个测试结果。
2. 在 [exercise.py](exercise.py) 里实现 `impact(dependencies, changed)`：返回变更集合在反向边下的传递闭包，包括变更集合本身。
3. 用下面的 `--exercise` 命令，对自己的实现跑验收测试。
4. 给测试至少加两个否定或边界例子。
5. 完成实验后再对照参考实现比较你的做法。

```bash
# 从仓库根目录运行：用参考实现跑验收测试
python scripts/check.py 90-change-impact

# 用 exercise.py 里自己的实现跑同样的测试
python scripts/check.py 90-change-impact --exercise
```

第一条命令用参考实现跑测试，第二条用你的实现跑同样的测试。两条都必须通过。

测试失败时先读失败信息：它会点名是哪条契约断了。

进阶作业：把静态图和测试覆盖结合起来选回归子集，测量动态导入导致的漏检。
参考设计在教材第 12 节 Q5。

## 链接

- 完整教材：[TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md) · [Full textbook](TEXTBOOK.md)
- 动手实验：[exercise.py](exercise.py)
- 参考实现：[solution.py](solution.py)
- 验收测试：[test_lab.py](test_lab.py)
- 进阶研读：[DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md) · [Deep dive](DEEP_DIVE.md)
