<!-- landing-page -->
# KV Cache 显存与分页碎片

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../54-online-attention/README.zh-CN.md)

> **读完整章节：[TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)**——完整的教材式讲解，包括故事、定义、worked example、逐行代码讲解、失败模式、推导，以及带完整解答的练习题 Q1–Q5。

**L5 · 90–180 分钟 · Python 3.11+ 标准库**

## 你会学到什么

- 一个 token 怎么定价：从层数、KV 头数、头维度、数据类型算出的每 token 字节数公式。
- 已用内存与预留内存：token 花了多少钱，分配器要了多少钱。
- 分页碎片化：为什么一个 17 个 token 的请求在块 16 下浪费 15 个槽位，以及浪费的界。
- 页大小如何在碎片化和分配器记账之间做权衡，以及怎么按长度直方图选它。
- 准入为什么要按请求将要达到的长度做预算，而不是按它现在的长度。

## 你需要什么

- Python 3.11 或更新版本，只用标准库。
- 不需要 GPU、API Key、账号、网络。
- 一个终端和一个文本编辑器。
- 大约 90–180 分钟，含练习。

## 这课在课程里的位置

- 承接：[第 54 课，在线注意力](../54-online-attention/README.zh-CN.md)，注意力在那里第一次产出本章要存的键和值。
- 通向：[第 56 课，前缀缓存](../56-prefix-cache/README.zh-CN.md)，在那里两个请求不再为同样的 token 付两次钱。
- 在教材的主线里，这是服务三章的第一章：这里算内存账（55），下一章共享它（56），再下一章围绕它做调度（58）。

## 学完的标准

- 全部实验测试通过（见下）。
- 你能手算两个请求的账：已用字节数、预留字节数，以及两者之间的浪费。
- 你能说出浪费的界、期望浪费，以及平均值依赖的那个假设。
- 你能解释为什么页越大不一定越糟，以及什么时候糟。

## 跑实验

1. 读 [test_lab.py](test_lab.py)：每个测试都点名了它保护的契约。
2. 在 [exercise.py](exercise.py) 里实现 `memory(lengths, layers, kv_heads, head_dim, element_bytes, block)`。
3. 用你的实现跑测试：

```bash
python scripts/check.py 55-kv-memory --exercise
```

4. 和参考实现对照：

```bash
python scripts/check.py 55-kv-memory
```

第二条命令用 [solution.py](solution.py) 跑同一套测试。

## 实验之后

- 读 [DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md)，本章的进阶 companion。
- 继续[第 56 课，前缀缓存](../56-prefix-cache/README.zh-CN.md)。

## 文件

- [TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)——完整章节，从这里开始。
- [exercise.py](exercise.py)——实验：实现 KV 内存记账。
- [solution.py](solution.py)——参考实现。
- [test_lab.py](test_lab.py)——你的实现必须通过的测试。
- [DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md)——进阶阅读：KV 几何、碎片化与准入。
