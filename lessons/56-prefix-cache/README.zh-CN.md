<!-- landing-page -->
# 前缀复用与缓存隔离

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../55-kv-memory/README.zh-CN.md)

> **读完整章节：[TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)**——完整的教材式讲解，包括故事、定义、worked example、逐行代码讲解、失败模式、推导，以及带完整解答的练习题 Q1–Q5。

**L5 · 90–180 分钟 · Python 3.11+ 标准库**

## 你会学到什么

- 缓存的前缀是什么，以及缓存键为什么是命名空间加上 token 序列。
- 最长前缀匹配：为什么 `[1, 2, 4]` 能从 `[1, 2, 3]` 复用 2 个 token，而同样的 token 在另一个租户下面复用 0 个。
- 为什么一个 50% 的命中率可以意味着省了 1%，也可以意味着省了 97%——以及为什么要报告省下的 prefill token 数。
- 节省比例怎么随共用前缀变化，以及缓存的价值为什么是请求里被共享的那部分。
- 生产环境要加什么：字节预算、逐出、钉住和一棵基数树。

## 你需要什么

- Python 3.11 或更新版本，只用标准库。
- 不需要 GPU、API Key、账号、网络。
- 一个终端和一个文本编辑器。
- 大约 90–180 分钟，含练习。

## 这课在课程里的位置

- 承接：[第 55 课，KV 缓存内存](../55-kv-memory/README.zh-CN.md)，在那里每个缓存的 token 都按字节定过价。
- 通向：[第 57 课，推测采样](../57-speculative-sampling/README.zh-CN.md)，在那里复用变成预测。
- 在教材的主线里，这是服务三章的第二章：算内存账（55），这里共享它（56），再下一章围绕它做调度（58）。

## 学完的标准

- 全部实验测试通过（见下）。
- 你能手算一次最长前缀匹配，包括命名空间检查。
- 你能解释命中率为什么藏起了节省量，以及应该报告哪个数字。
- 你能说出生产缓存要加什么，以及每加一样要付什么代价。

## 跑实验

1. 读 [test_lab.py](test_lab.py)：每个测试都点名了它保护的契约。
2. 在 [exercise.py](exercise.py) 里实现 `Cache.add(namespace, tokens)` 和 `Cache.reused(namespace, tokens)`。
3. 用你的实现跑测试：

```bash
python scripts/check.py 56-prefix-cache --exercise
```

4. 和参考实现对照：

```bash
python scripts/check.py 56-prefix-cache
```

第二条命令用 [solution.py](solution.py) 跑同一套测试。

## 实验之后

- 读 [DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md)，本章的进阶 companion。
- 继续[第 57 课，推测采样](../57-speculative-sampling/README.zh-CN.md)。

## 文件

- [TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)——完整章节，从这里开始。
- [exercise.py](exercise.py)——实验：实现前缀缓存。
- [solution.py](solution.py)——参考实现。
- [test_lab.py](test_lab.py)——你的实现必须通过的测试。
- [DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md)——进阶阅读：缓存键语义与逐出策略。
