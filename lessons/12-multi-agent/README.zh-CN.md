<!-- landing-page -->
# Multi-Agent 路由与交接

[English](README.md) · [课程主页](../../README.zh-CN.md)

**先读完整教材：[TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)**

教材是本课完整的讲授：故事引入、定义、手算例子、失败模式、数学推导和带完整解答的练习 Q1–Q5。本页只是着陆页，教学内容全在教材里。先读教材，再用本页跑实验。

**级别：** 进阶 · **建议用时：** 3–5 小时（含练习） · **前置知识：** 第 06–11 课，尤其是 Agent 循环（第 06 课）和工作流（第 07 课）

## 本课学什么

- 路由器、交接、编排器、专家分别是什么，以及它们之间怎么配合。
- 交接时带走什么——一个有类型的任务和相关状态——以及永远不带走什么：无限的权限。
- visited 集合怎么检测环、跳数预算怎么限定工作量，以及为什么两者都需要。
- 为什么每个副作用必须恰好归一个 Agent，以及两个 Agent 都能执行同一个不可逆动作时会发生什么。
- 多 Agent 协作的代价：消息成本、重复的上下文、分歧，以及相关的错误。
- 怎么在相同的 token 和工具预算下，把路由设计和单 Agent 基线比较，以及为什么组件数量不是证据。
- 怎么给分歧设计一条确定性的平局规则，以及交接契约里包含什么。
- 本课不讲什么：嵌套的模型调用、真实的多 Agent 框架、生产编排——教材把这些列为下一步。
- 怎么在没有任何模型的情况下测试交接：路由契约只用名字和回复就能检验。

## 学完标准

- [ ] 我能讲清关键思想和它们的 trade-off。
- [ ] 我能解释交接转移的是任务、不是权限。
- [ ] 我的练习通过了给定的测试。
- [ ] 我加了边界例子，并尝试了进阶作业。
- [ ] 我能说清部署到生产还缺什么。

## 跑实验

1. 读 [exercise.py](exercise.py) 和 [test_lab.py](test_lab.py)，运行之前预测每个测试结果。
2. 在 [exercise.py](exercise.py) 里实现 `handoff(start, handlers, max_hops=4)`：每个 handler 返回 `{"answer": string}` 或 `{"next": name}`，未知名字、环和耗尽的预算抛出 `RuntimeError`。
3. 用下面的 `--exercise` 命令，对自己的实现跑验收测试。
4. 给测试至少加两个否定或边界例子。
5. 完成实验后再对照参考实现比较你的做法。

```bash
# 从仓库根目录运行：用参考实现跑验收测试
python scripts/check.py 12-multi-agent

# 用 exercise.py 里自己的实现跑同样的测试
python scripts/check.py 12-multi-agent --exercise
```

第一条命令用参考实现跑测试，第二条用你的实现跑同样的测试。两条都必须通过。

测试失败时先读失败信息：它会点名是哪条契约断了。

进阶作业：在相同的任务 ID、相同的总 token 和工具预算下，比较单 Agent 基线和路由专家：任务成功率、模型调用数、延迟。
参考设计在教材第 12 节 Q5。

## 链接

- 完整教材：[TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md) · [Full textbook](TEXTBOOK.md)
- 动手实验：[exercise.py](exercise.py)
- 参考实现：[solution.py](solution.py)
- 验收测试：[test_lab.py](test_lab.py)
- 进阶研读：[DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md) · [Deep dive](DEEP_DIVE.md)
