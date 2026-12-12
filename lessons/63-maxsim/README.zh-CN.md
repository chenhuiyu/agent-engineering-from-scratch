<!-- landing-page -->
# MaxSim：晚期交互词检索

[English](README.md) · [课程主页](../../README.zh-CN.md) · [前置知识](../09-rag-retrieval/README.zh-CN.md)

**先读完整教材：[TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)**

教材是本课完整的讲授：故事引入、定义、手算例子、失败模式、数学推导和带完整解答的练习 Q1–Q5。本页只是着陆页，教学内容全在教材里。先读教材，再用本页跑实验。

**级别：** L3 · **建议用时：** 含练习 90–180 分钟 · **前置知识：** 第 9 课，尤其是检索

## 本课学什么

- 词向量、点积、相似矩阵、MaxSim、晚期交互各是什么，以及它们之间怎么配合。
- 怎么从相似矩阵手算 MaxSim 分数，以及最大值和求和各自在做什么。
- 为什么 MaxSim 把不同的线索分开保留，而池化余弦把它们平均掉。
- 为什么分数随查询长度增长、偏爱长文档，以及均值版怎么解决第一个问题。
- 单位向量对分数意味着什么：余弦的和，以查询长度为界。
- 空输入、维度不匹配、非有限值、填充词各自对分数做了什么。
- 保留每个词要花什么代价：每篇文档的存储、每对的评分代价。
- 晚期交互什么时候值得付出代价，池化什么时候才是正确答案。
- 本课不讲什么：训练编码器、搭建索引、生产检索器——教材把这些列为下一步。

## 学完标准

- [ ] 我能讲清关键思想和它们的 trade-off。
- [ ] 我能从相似矩阵手算 MaxSim 分数。
- [ ] 我的练习通过了给定的测试。
- [ ] 我加了边界例子，并尝试了进阶作业。
- [ ] 我能说清部署到生产还缺什么。

## 跑实验

1. 读 [exercise.py](exercise.py) 和 [test_lab.py](test_lab.py)，运行之前预测每个测试结果。
2. 在 [exercise.py](exercise.py) 里实现 `maxsim(query, doc)`：它接受词向量列表，返回查询词上最大点积之和，空输入或不兼容的向量抛出 `ValueError`。
3. 用下面的 `--exercise` 命令，对自己的实现跑验收测试。
4. 给测试至少加两个否定或边界例子。
5. 完成实验后再对照参考实现比较你的做法。

```bash
# 从仓库根目录运行：用参考实现跑验收测试
python scripts/check.py 63-maxsim

# 用 exercise.py 里自己的实现跑同样的测试
python scripts/check.py 63-maxsim --exercise
```

第一条命令用参考实现跑测试，第二条用你的实现跑同样的测试。两条都必须通过。

测试失败时先读失败信息：它会点名是哪条契约断了。

进阶作业：构造两篇在池化余弦下打平、在 MaxSim 下不同的文档，把两种分数和存储代价并排报告。
参考设计在教材第 12 节 Q4。

## 链接

- 完整教材：[TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md) · [Full textbook](TEXTBOOK.md)
- 动手实验：[exercise.py](exercise.py)
- 参考实现：[solution.py](solution.py)
- 验收测试：[test_lab.py](test_lab.py)
- 进阶研读：[DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md) · [Deep dive](DEEP_DIVE.md)
