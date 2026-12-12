<!-- landing-page -->
# 改代码之前，先知道代码依赖什么

[English](README.md) · [课程主页](../../README.zh-CN.md)

**先读完整教材：[TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)**

教材是本课完整的讲授：故事引入、定义、手算例子、失败模式、数学推导和带完整解答的练习 Q1–Q5。本页只是着陆页，教学内容全在教材里。先读教材，再用本页跑实验。

**级别：** L3 · **建议用时：** 含练习 3–5 小时 · **前置知识：** 第 1 课和第 59 课，尤其是 Python 语法（第 1 课）和 AST 索引（第 59 课）

## 本课学什么

- 模块、import 语句、语法依赖、AST 和相对导入分别是什么，以及它们之间怎么配合。
- 怎么用解析而不是文本搜索，从 Python 源代码里抽出模块名集合。
- 为什么 from-import 记录的是模块，绝不是被 import 的名字。
- 相对导入里的点号是什么意思，怎么用导入文件自己的名字解析它们。
- 怎么数抽出的名字，以及计数上界什么时候是紧的。
- 为什么动态导入对静态抽取是看不见的，以及怎么诚实地记录这一点。
- 语法错误、条件导入、命名属性的 from-import 各自对图做了什么。
- 扫描整个仓库的成本怎么随源代码总量保持线性。
- 解析、定位、追踪这三种了解文件依赖的办法怎么比较。
- 怎么在没有任何包或文件系统的情况下测试提取器：契约只用代码就能检验。

## 学完标准

- [ ] 我能讲清关键思想和它们的 trade-off。
- [ ] 我能手工追踪一个短源文件的抽取过程，包括相对导入。
- [ ] 我能用导入文件自己的名字解析相对导入，并说清什么时候它是无效的。
- [ ] 我的练习通过了给定的测试。
- [ ] 我加了边界例子，并尝试了进阶作业。
- [ ] 我能说清部署到生产还缺什么。

## 跑实验

1. 读 [exercise.py](exercise.py) 和 [test_lab.py](test_lab.py)，运行之前预测每个测试结果。
2. 在 [exercise.py](exercise.py) 里实现 `imports(source)`：返回语法模块名集合，保留相对导入的点号，让 `SyntaxError` 透传。
3. 用下面的 `--exercise` 命令，对自己的实现跑验收测试。
4. 给测试至少加两个否定或边界例子。
5. 完成实验后再对照参考实现比较你的做法。

```bash
# 从仓库根目录运行：用参考实现跑验收测试
python scripts/check.py 89-import-graph

# 用 exercise.py 里自己的实现跑同样的测试
python scripts/check.py 89-import-graph --exercise
```

第一条命令用参考实现跑测试，第二条用你的实现跑同样的测试。两条都必须通过。

测试失败时先读失败信息：它会点名是哪条契约断了。

进阶作业：对照包树解析相对名字，把静态 import 边和可信样例代码的运行时追踪比较，记录误报和未解析的边。
参考设计在教材第 12 节 Q5。

## 链接

- 完整教材：[TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md) · [Full textbook](TEXTBOOK.md)
- 动手实验：[exercise.py](exercise.py)
- 参考实现：[solution.py](solution.py)
- 验收测试：[test_lab.py](test_lab.py)
- 进阶研读：[DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md) · [Deep dive](DEEP_DIVE.md)
