<!-- landing-page -->
# Recall、MRR 与 nDCG

[English](README.md) · [课程主页](../../README.zh-CN.md) · [前置知识](../09-rag-retrieval/README.zh-CN.md)

**先读完整教材：[TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)**

教材是本课完整的讲授：故事引入、定义、手算例子、失败模式、数学推导和带完整解答的练习 Q1–Q5。本页只是着陆页，教学内容全在教材里。先读教材，再用本页跑实验。

**级别：** L3 · **建议用时：** 含练习 60–120 分钟 · **前置知识：** 第 9 课，尤其是检索

## 本课学什么

- 相关集、相关等级、排名、截断 $k$、qrels 各是什么，以及它们之间怎么配合。
- 怎么手算 Recall@k、RR、Precision@k、nDCG@k，以及每个指标惩罚什么。
- 为什么 DCG 的增益随等级指数增长，而折损只随排名对数缩小。
- 为什么理想 DCG 让 nDCG 在不同查询之间可以比较，以及为什么它永远落在 $0$ 和 $1$ 之间。
- Macro 平均和 Micro 平均怎么对同一个系统回答不同的问题。
- 空的标准答案、重复编号、短排序、未判定文档各自对分数做了什么。
- 为什么检索分数不是答案分数，以及为什么 qrels 本身就是度量的一部分。
- 怎么在没有任何检索器的情况下测试指标实现：契约只用排序就能检验。
- 本课不讲什么：搭建检索器、判定相关性、生产评估流水线——教材把这些列为下一步。

## 学完标准

- [ ] 我能讲清关键思想和它们的 trade-off。
- [ ] 我能手算 Recall@k、RR 和 nDCG@k。
- [ ] 我的练习通过了给定的测试。
- [ ] 我加了边界例子，并尝试了进阶作业。
- [ ] 我能说清部署到生产还缺什么。

## 跑实验

1. 读 [exercise.py](exercise.py) 和 [test_lab.py](test_lab.py)，运行之前预测每个测试结果。
2. 在 [exercise.py](exercise.py) 里实现 `metrics(ids, relevant, k)`：它把文档编号映射到相关等级，返回 Recall、RR 和 nDCG，给编号去重，标准答案为空时抛出 `ValueError`。
3. 用下面的 `--exercise` 命令，对自己的实现跑验收测试。
4. 给测试至少加两个否定或边界例子。
5. 完成实验后再对照参考实现比较你的做法。

```bash
# 从仓库根目录运行：用参考实现跑验收测试
python scripts/check.py 24-retrieval-metrics

# 用 exercise.py 里自己的实现跑同样的测试
python scripts/check.py 24-retrieval-metrics --exercise
```

第一条命令用参考实现跑测试，第二条用你的实现跑同样的测试。两条都必须通过。

测试失败时先读失败信息：它会点名是哪条契约断了。

进阶作业：在一小份标注集上逐查询算指标，同时报告 Macro Recall 和 Micro Recall，再按查询类型对逐查询分数切片。
参考设计在教材第 12 节 Q5。

## 链接

- 完整教材：[TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md) · [Full textbook](TEXTBOOK.md)
- 动手实验：[exercise.py](exercise.py)
- 参考实现：[solution.py](solution.py)
- 验收测试：[test_lab.py](test_lab.py)
- 进阶研读：[DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md) · [Deep dive](DEEP_DIVE.md)
