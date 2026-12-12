<!-- landing-page -->
# 确定性重放与事件溯源执行

[English](README.md) · [上一课](../39-sql-transactions/) · [课程首页](../../README.zh-CN.md) · [下一课](../41-fencing-tokens/)

**级别：** L4 · **建议时间：** 90–150 分钟 · **前置：** 第 27 课，尤其是检查点与恢复

## 阅读完整章节

从这里开始：**[教材：确定性重放——同样的事件，同样的状态，零次新工具调用](TEXTBOOK.zh-CN.md)**——完整的书式章节。从一个做到任务一半就崩溃的 Agent 讲起，定义本章立足的五个概念（事件、折叠、确定性、序号、快照），逐行写出一个纯重放函数，说明为什么记录胜过重跑，证明它所依赖的前缀性质，最后是练习与完整解答。（[English textbook](TEXTBOOK.md)）

学完本课，你能从记录的事件重建一个已完成的任务，能解释为什么重放绝不能调用工具，并准确说清确定性保证什么、不保证什么——见下面的“完成标准”。

第一遍：读第 1–4 节，然后做实验；第二遍：读第 5–9 节，再做深入阅读里的进阶作业——第 7、8 节的数学是第 4 节代码长成这样的原因。

![重放把有序事件历史折叠成状态](../../docs/diagrams/mermaid/40-deterministic-replay-1.svg)
*图：有序事件历史折叠成确定性状态；非确定性调用只记录、不重跑。*

## 章节地图

1. 一个需要重放的问题
2. 五个词就够用了
3. 一次完整的运行，一步一步看
4. 写出重放函数
5. 所有可能出错的地方
6. 难题：为什么要记录，而不是重跑？
7. 从代码到状态机
8. 折叠的数学
9. 记住一切的代价
10. 三种重建状态的办法
11. 五个误解
12. 带完整解答的练习
13. 小结与下一步

## 动手实验

在 [exercise.py](exercise.py) 里实现 `replay(events)`。事件是字典，带从 1 开始连续的 `seq`、`kind` 和可选的 `value`。只能开始一次，只在运行中接受 `tool_result`，只能完成一次，拒绝每一次无效转移和序号缺口。空历史返回新状态。先读 [exercise.py](exercise.py) 和 [test_lab.py](test_lab.py)，写下输入、输出、不变量和错误路径，再实现契约，不要照抄参考实现。仅用 Python 标准库。

```bash
# 从仓库根目录运行——参考检查
python scripts/check.py 40-deterministic-replay
# 用验收测试检查你的实现
python scripts/check.py 40-deterministic-replay --exercise
```

完成后对照 [solution.py](solution.py)，解释每个分支为什么存在。

**进阶：** 给事件模式做版本管理，在工作流升级后重放旧的 fixture。设计只追加存储，带原子序号分配、快照、压缩和恢复。

## 完成标准

- [ ] 我能说清确定性重放保证什么、不保证什么。
- [ ] 我的练习通过了提供的测试。
- [ ] 我加了边界情况，并尝试了进阶作业。
- [ ] 我能说清离生产部署还缺什么。

## 链接

- **教材：** [English](TEXTBOOK.md) · [中文](TEXTBOOK.zh-CN.md)
- **实验：** [练习](exercise.py) · [参考实现](solution.py) · [测试](test_lab.py)
- **更多：** [深入阅读](DEEP_DIVE.zh-CN.md)
- **延伸阅读：** [Temporal 重试策略](https://docs.temporal.io/encyclopedia/retry-policies)
