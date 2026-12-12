<!-- landing-page -->
# MCP 与 JSON-RPC 基础

[English](README.md) · [课程主页](../../README.zh-CN.md)

**先读完整教材：[TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)**

教材是本课完整的讲授：故事引入、定义、手算例子、失败模式、数学推导和带完整解答的练习 Q1–Q5。本页只是着陆页，教学内容全在教材里。先读教材，再用本页跑实验。

**级别：** 进阶 · **建议用时：** 3–5 小时（含练习） · **前置知识：** 第 06–10 课，尤其是工具调用（第 05 课）和 Agent 循环（第 06 课）

## 本课学什么

- 协议在客户端和服务器之间标准化了什么，以及它刻意不保证什么。
- JSON-RPC 信封怎么工作：带 id 的请求、按 id 匹配的响应、result 或 error 二者取其一、没有 id 的通知。
- MCP 在 JSON-RPC 之上加了什么：初始化、能力协商、工具、资源、提示词和传输方式。
- 怎么严格验证响应——版本、id 的存在与类型、id 相等、没有 error、有 result——再返回任何东西。
- 为什么发现的工具不等于可信或已授权，为什么服务器输出是不可信数据。
- 为什么回复按 id 关联、绝不按到达顺序关联，以及超时和取消必须清理什么。
- 初始化和能力协商怎么给工具调用把门，完整的客户端在信封之外还要加什么。
- 本课不讲什么：完整的 MCP 客户端或服务器、传输方式、认证——教材把这些列为下一步。
- 怎么在没有服务器的情况下测试信封：验证契约只用字典就能检验。

## 学完标准

- [ ] 我能讲清关键思想和它们的 trade-off。
- [ ] 我能解释响应为什么必须按 id 匹配、绝不能按到达顺序匹配。
- [ ] 我的练习通过了给定的测试。
- [ ] 我加了边界例子，并尝试了进阶作业。
- [ ] 我能说清部署到生产还缺什么。

## 跑实验

1. 读 [exercise.py](exercise.py) 和 [test_lab.py](test_lab.py)，运行之前预测每个测试结果。
2. 在 [exercise.py](exercise.py) 里实现 `request(req_id, method, params=None)` 和 `result(response, req_id)`：返回 JSON-RPC 2.0 请求字典和结果，版本畸形、ID 错误、有 error 或缺 result 时抛出 `ValueError`。
3. 用下面的 `--exercise` 命令，对自己的实现跑验收测试。
4. 给测试至少加两个否定或边界例子。
5. 完成实验后再对照参考实现比较你的做法。

```bash
# 从仓库根目录运行：用参考实现跑验收测试
python scripts/check.py 11-mcp

# 用 exercise.py 里自己的实现跑同样的测试
python scripts/check.py 11-mcp --exercise
```

第一条命令用参考实现跑测试，第二条用你的实现跑同样的测试。两条都必须通过。

测试失败时先读失败信息：它会点名是哪条契约断了。

进阶作业：用官方 MCP SDK 实现一个本地只读服务器，检查初始化、发现和一次工具调用。不要暴露任意 shell 执行。
参考设计在教材第 12 节 Q4。

## 链接

- 完整教材：[TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md) · [Full textbook](TEXTBOOK.md)
- 动手实验：[exercise.py](exercise.py)
- 参考实现：[solution.py](solution.py)
- 验收测试：[test_lab.py](test_lab.py)
- 进阶研读：[DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md) · [Deep dive](DEEP_DIVE.md)
