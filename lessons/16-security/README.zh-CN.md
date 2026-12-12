<!-- landing-page -->
# 安全、权限与人工审批

[English](README.md) · [课程主页](../../README.zh-CN.md)

**先读完整教材：[TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)**

教材是本课完整的讲授：故事引入、定义、手算例子、失败模式、数学推导和带完整解答的练习 Q1–Q5。本页只是着陆页，教学内容全在教材里。先读教材，再用本页跑实验。

**级别：** 进阶 · **建议用时：** 3–5 小时（含练习） · **前置知识：** 第 05–06 课和第 13–15 课，尤其是工具调用、Agent 循环和可观测性

## 本课学什么

- 数据、授权、策略、审批、审计分别是什么，以及它们之间怎么配合。
- 为什么检索到的文本、工具输出和记忆是数据，绝不是授权。
- 怎么根据行为者、动作、参数和审批判定授权——在任何工具运行之前。
- 为什么未知动作默认失败关闭，为什么参数键必须精确匹配，为什么审批必须同时匹配行为者、动作和确切参数。
- 字典形式的审批代表什么，以及生产还要加什么：过期、一次性使用和可信的服务端库。
- 为什么提示词指令和内容过滤器不是边界，以及强制执行属于哪里。
- 怎么度量一个策略：系统性例子矩阵上的拒绝率，以及去掉一处绑定时会翻转什么。
- 本课不讲什么：身份验证、真正的审批库、生产授权服务——教材把这些列为下一步。
- 怎么在没有任何工具的情况下测试策略：决策规则只用输入就能检验。

## 学完标准

- [ ] 我能讲清关键思想和它们的 trade-off。
- [ ] 我能把一个过期审批逐行推演过策略，说出是哪一次比较拒绝了它。
- [ ] 我的练习通过了给定的测试。
- [ ] 我加了边界例子，并尝试了进阶作业。
- [ ] 我能说清部署到生产还缺什么。

## 跑实验

1. 读 [exercise.py](exercise.py) 和 [test_lab.py](test_lab.py)，运行之前预测每个测试结果。
2. 在 [exercise.py](exercise.py) 里实现 `allowed(actor, action, args, approval=None)`：只有 `read_order` 和 `change_address` 存在；两者都要求 `args.owner == actor`；`change_address` 还要求一个精确审批 `{actor, action, args}`。未知动作默认失败关闭。
3. 用下面的 `--exercise` 命令，对自己的实现跑验收测试。
4. 给测试至少加两个否定或边界例子。
5. 完成实验后再对照参考实现比较你的做法。

```bash
# 从仓库根目录运行：用参考实现跑验收测试
python scripts/check.py 16-security

# 用 exercise.py 里自己的实现跑同样的测试
python scripts/check.py 16-security --exercise
```

第一条命令用参考实现跑测试，第二条用你的实现跑同样的测试。两条都必须通过。

测试失败时先读失败信息：它会点名是哪条契约断了。

进阶作业：针对跨租户访问、过期审批、参数改动和重放写否定测试。在可信的本地数据库里实现一次性审批。
参考设计在教材第 12 节 Q4。

## 链接

- 完整教材：[TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md) · [Full textbook](TEXTBOOK.md)
- 动手实验：[exercise.py](exercise.py)
- 参考实现：[solution.py](solution.py)
- 验收测试：[test_lab.py](test_lab.py)
- 进阶研读：[DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md) · [Deep dive](DEEP_DIVE.md)
