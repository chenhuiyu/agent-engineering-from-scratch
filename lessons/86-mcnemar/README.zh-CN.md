<!-- landing-page -->
# 配对二元检验：精确 McNemar

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../33-paired-evals/README.zh-CN.md)

> **读完整章节：[TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)**——完整的教材式讲解，包括故事、定义、worked example、逐行代码讲解、失败模式、推导，以及带完整解答的练习题 Q1–Q5。

**L5 · 90–180 分钟 · Python 3.11+ 标准库**

## 你会学到什么

- 为什么两个系统在同一批情况上被评判时，只有不一致携带证据。
- 配对表：格子 a、b、c、d，以及为什么检验只读 b 和 c。
- 边际差异（新系统独对减旧系统独对，再除以总数）作为效应，精确 p 值作为证据。
- 二项尾部如何给出精确双侧 p 值，以及为什么卡方近似在不一致对很少时过于乐观。
- 为什么在配对数据上用非配对检验是错误的检验，而不是安全的选择。

## 需要准备什么

- Python 3.11 或更新版本，只用标准库。
- 不需要 GPU、API 密钥、账号，也不需要联网。
- 一个终端和一个文本编辑器。
- 大约 90–180 分钟，包括练习题。

## 本课的位置

- 前置：[第 33 课配对评估](../33-paired-evals/README.zh-CN.md)，以及[第 85 课 ECE](../85-ece/README.zh-CN.md)，后者给一个系统打分，本章比较两个系统。
- 后续：[第 87 课错误预算](../87-error-budget/README.zh-CN.md)，在那里 p 值不再是问题，burn rate 才是。
- 在教材主线里，本章讲如何用同一批情况在两个系统之间做决定：delta、不一致，以及以它们为条件的精确检验。

## 完成标准

- 所有实验测试通过（见下文）。
- 能手算建立一百个情况的配对表，并算出 delta 和精确 p 值。
- 能用自己的话解释，为什么一致格子从不进入计算。
- 能说清配对检验什么时候是正确的检验，情况对成簇时该怎么办。

## 跑实验

1. 先读 [test_lab.py](test_lab.py)：每个测试都点名了它所保护的契约。
2. 在 [exercise.py](exercise.py) 里实现 `mcnemar(old, new)`。
3. 用你的实现跑测试：

```bash
python scripts/check.py 86-mcnemar --exercise
```

4. 和参考实现对照：

```bash
python scripts/check.py 86-mcnemar
```

第二条命令用同一套测试跑 [solution.py](solution.py)。

## 实验之后

- 读 [DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md)，它是本章的进阶 companion。
- 继续[第 87 课错误预算](../87-error-budget/README.zh-CN.md)。

## 文件

- [TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)——完整章节，从这里开始。
- [exercise.py](exercise.py)——实验：实现精确 McNemar 检验。
- [solution.py](solution.py)——参考实现。
- [test_lab.py](test_lab.py)——你的实现必须通过的测试。
- [DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md)——进阶阅读：配对区间、成簇情况对和分层研究实验。
