<!-- landing-page -->
# 置信度校准与选择性预测

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../36-model-routing/README.zh-CN.md)

> **读完整章节：[TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)**——完整的教材式讲解，包括故事、定义、worked example、逐行代码讲解、失败模式、推导，以及带完整解答的练习题 Q1–Q5。

**L5 · 90–150 分钟 · Python 3.11+ 标准库**

## 你会学到什么

- 一个数字如何给一整组置信度打分：Brier 分数。
- 校准与区分能力：数字是否言行一致，以及它们是否把对的排在错的前面。
- 覆盖率与选择性风险：阈值接受了什么，拒绝其余部分要付出什么代价。
- 为什么排序错误时提高阈值反而会提高风险。
- 为什么诚实是正常评分规则下的最优策略，以及如何给一次夸大定价。

## 需要准备什么

- Python 3.11 或更新版本，只用标准库。
- 不需要 GPU、API 密钥、账号，也不需要联网。
- 一个终端和一个文本编辑器。
- 大约 90–150 分钟，包括练习题。

## 本课的位置

- 前置：[第 36 课模型路由](../36-model-routing/README.zh-CN.md)，置信度数字第一次在那里引导决策。
- 后续：[第 46 课分组评估划分](../46-grouped-eval-splits/README.zh-CN.md)，让评估本身保持诚实。
- 在教材主线里，这是“信任一个数字”两章中的第一章：本课给置信度打分（45），下一课划分数据，让分数有意义（46）。

## 完成标准

- 所有实验测试通过（见下文）。
- 不看表格，能手算四行数据的 Brier 分数、覆盖率和选择性风险。
- 能用自己的话解释，为什么空已接受集合的风险是未定义而不是零。
- 能说清阈值什么时候有帮助，什么时候只是在收获一个本来就坏掉的排序。

## 跑实验

1. 先读 [test_lab.py](test_lab.py)：每个测试都点名了它所保护的契约。
2. 在 [exercise.py](exercise.py) 里实现 `metrics(rows, threshold)`。
3. 用你的实现跑测试：

```bash
python scripts/check.py 45-calibration-abstention --exercise
```

4. 和参考实现对照：

```bash
python scripts/check.py 45-calibration-abstention
```

第二条命令用同一套测试跑 [solution.py](solution.py)。

## 实验之后

- 读 [DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md)，它是本章的进阶 companion。
- 继续[第 46 课分组评估划分](../46-grouped-eval-splits/README.zh-CN.md)。

## 文件

- [TEXTBOOK.zh-CN.md](TEXTBOOK.zh-CN.md)——完整章节，从这里开始。
- [exercise.py](exercise.py)——实验：实现置信度度量。
- [solution.py](solution.py)——参考实现。
- [test_lab.py](test_lab.py)——你的实现必须通过的测试。
- [DEEP_DIVE.zh-CN.md](DEEP_DIVE.zh-CN.md)——进阶阅读：风险–覆盖率曲线、重新校准和分层研究实验。
