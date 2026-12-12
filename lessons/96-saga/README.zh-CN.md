<!-- landing-page -->
# 部分工作流的 Saga 补偿

[English](README.md) · [课程主页](../../README.zh-CN.md)

**先读完整教材：[TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)**

教材是本课完整的讲授：故事引入、定义、手算例子、失败模式、数学推导和带完整解答的练习 Q1–Q5。本页只是着陆页，教学内容全在教材里。先读教材，再用本页跑实验。

**级别：** L4 · **建议用时：** 含练习 90–180 分钟 · **前置知识：** 第 6 课和第 28 课，尤其是 Agent 循环和 outbox 模式

## 本课学什么

- saga、本地事务、补偿、轨迹和对账是什么，以及它们怎么配合。
- 补偿怎么按倒序撤销已完成的步骤，以及为什么正序是错的。
- 三种状态的意思：`finished`、`compensated` 和 `reconcile`。
- 为什么失败的步骤永远不被补偿，以及为什么 `done` 列表是边界。
- 补偿失败时怎么记录，为什么 saga 继续走下去，以及什么时候需要人介入。
- 为什么补偿必须是幂等的，不幂等时会发生什么。
- 轨迹长度和补偿个数的期望值是怎么数出来的。
- saga 做不到什么：原子性、持久性、重试和未知效果的对账。
- saga、两阶段提交、单个事务和 outbox 怎么比较。
- 不用任何服务怎么测试 saga：状态约定只看代码就能检查。

## 学完标准

- [ ] 我能说清关键思想和它们的取舍。
- [ ] 我能手算顺利的路径、已补偿的失败和对账的情况。
- [ ] 我的实验通过了提供的测试。
- [ ] 我加了边界情况，并尝试了拓展作业。
- [ ] 我能说清生产部署还缺什么。

## 跑实验

1. 先读 [exercise.py](exercise.py) 和 [test_lab.py](test_lab.py)，运行之前先预测每个测试的结果。
2. 在 [exercise.py](exercise.py) 里实现 `saga(steps)`：按顺序运行每个步骤，失败时把已完成的步骤按倒序补偿，每次补偿都尝试，报告 `compensated` 或 `reconcile`。
3. 用下面的 `--exercise` 命令，对照你的实现跑验收测试。
4. 给测试至少加两个否定或边界情况。
5. 先自己尝试，再对照参考实现比较。

```bash
# 在仓库根目录下：对照参考实现跑验收测试
python scripts/check.py 96-saga

# 对照 exercise.py 里你自己的实现跑同样的测试
python scripts/check.py 96-saga --exercise
```

第一条命令对照参考实现跑测试，第二条对照你的实现跑同样的测试。两条都必须通过。

如果测试失败了，先读失败信息：它点明了哪个约定被打破了。

拓展作业：用一个稳定的操作 ID 和一次条件写入，让补偿幂等，并通过把补偿运行两次来测试它。参考设计在教材 §12 Q4。

## 链接

- 完整教材：[TEXTBOOK.md](TEXTBOOK.md) · [完整教材](TEXTBOOK.zh-CN.md)
- 动手实验：[exercise.py](exercise.py)
- 参考实现：[solution.py](solution.py)
- 验收测试：[test_lab.py](test_lab.py)
- 进阶研读：[DEEP_DIVE.md](DEEP_DIVE.md) · [进阶研读](DEEP_DIVE.zh-CN.md)
