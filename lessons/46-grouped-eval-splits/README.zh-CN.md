# 评估数据泄漏与分组留出

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../33-paired-evals/README.zh-CN.md)

**L5 · 90–150 分钟 · Python 标准库**

## 1. 原理与工程价值

Agent Benchmark 常包含关联样本：工单改写、对话多轮或同一文档派生任务。逐行随机划分会让近重复样本进入训练和测试两侧，夸大泛化能力。应根据稳定 Group ID 或多种血缘关系的连通分量划分。带种子的哈希实现与输入顺序无关的确定性分配，只保证期望上的分组比例，不保证精确样本比例。部署时间漂移场景应按时间留出后续分组。本实验审计分组重叠，无法识别 Group 标注错误的语义重复。

## 2. 具体案例

工单 A 的三个改写无论如何打乱都进入同一集合。新增无关工单不改变已有分组归属。验证集用于选择 Prompt 和模型，测试集保持独立。

## 3. 动手实验

实现 split(rows, seed, test_fraction)，每项为 (group_id: str, item)。返回 train、test 两个列表，分别保留输入顺序；比例严格在 0 与 1 之间，Group ID 非空；采用 SHA-256 及无歧义的种子/分组序列化。

先阅读[测试](test_lab.py)，独立完成[练习代码](exercise.py)，再查看[参考实现](solution.py)。

```bash
python scripts/check.py 46-grouped-eval-splits --exercise
python scripts/check.py 46-grouped-eval-splits
```

## 4. 故障驱动进阶作业

在合成改写数据上比较逐行与分组划分的得分。增加时间留出，报告分组数、类别失衡及按组聚类的置信区间。冻结评估数据清单并记录哈希。

## 5. 验收标准

提交通过的测试、至少一个原创反例、实验或故障轨迹，以及一份简短设计评审，说明假设、取舍和局限。区分代码已验证的性质与尚未具备的生产保证。

## 6. 一手参考资料

- https://scikit-learn.org/stable/modules/cross_validation.html#cross-validation-iterators-for-grouped-data

阅读官方资料并对比生产契约与教学实现，记录版本或访问日期。
