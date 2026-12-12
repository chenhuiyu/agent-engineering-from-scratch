<!-- landing-page -->
# 连续批处理调度

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../55-kv-memory/README.zh-CN.md)

> **读完整章节：[TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)**——完整的教材式讲解，包括故事、定义、worked example、逐行代码讲解、失败模式、推导，以及带完整解答的练习题 Q1–Q5。

**L5 · 90–180 分钟 · Python 3.11+ 标准库**

## 你会学到什么

- 已完成的槽位在静态批处理下怎么浪费容量，连续批处理又怎么处理它。
- 两条调度规则写成代码：固定批 vs 槽位空闲时间的最小堆。
- 怎么手算完成时间，以及平均值、总耗时、利用率各自量的是什么。
- 连续批处理什么时候有用，以及收益消失的四种情况。
- tick 模型漏掉了什么：到达时间、prefill 成本和 KV 显存。

## 你需要什么

- Python 3.11 或更新版本，只用标准库。
- 不需要 GPU、API Key、账号、网络。
- 一个终端和一个文本编辑器。
- 大约 90–180 分钟，含练习。

## 这课在课程里的位置

- 承接：[第 55 课，KV Cache 显存](../55-kv-memory/README.zh-CN.md)，限制准入的显存预算在那里算过价。
- 通向：[第 59 课，AST 符号索引](../59-ast-index/README.zh-CN.md)，调度在那里变成找值得做的工作。
- 在教材的主线里，这是服务三章的第三章：算内存账（55），共享它（56），再围绕它做调度（58）。

## 学完的标准

- 全部实验测试通过（见下）。
- 你能手算一个小工作负载在两种规则下的调度，并说出它们在哪里分叉。
- 你能说出逐请求的保证，以及它成立的模型。
- 你能说出三种收益消失的工作负载，以及每种的特征。

## 跑实验

1. 读 [test_lab.py](test_lab.py)：每个测试都点名了它保护的契约。
2. 在 [exercise.py](exercise.py) 里实现 `schedule(lengths, capacity, continuous)`。
3. 用你的实现跑测试：

```bash
python scripts/check.py 58-continuous-batching --exercise
```

4. 和参考实现对照：

```bash
python scripts/check.py 58-continuous-batching
```

第二条命令用 [solution.py](solution.py) 跑同一套测试。

## 实验之后

- 读 [DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md)，本章的进阶 companion。
- 继续[第 59 课，AST 符号索引](../59-ast-index/README.zh-CN.md)。

## 文件

- [TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)——完整章节，从这里开始。
- [exercise.py](exercise.py)——实验：实现连续批处理调度器。
- [solution.py](solution.py)——参考实现。
- [test_lab.py](test_lab.py)——你的实现必须通过的测试。
- [DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md)——进阶阅读：prefill 分块、token 预算与公平性。
