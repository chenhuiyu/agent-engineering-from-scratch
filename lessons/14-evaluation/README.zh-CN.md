# Evaluation 与回归测试

[English](README.md) · [课程主页](../../README.zh-CN.md)

## 1. 原理与基础知识

评估应把任务目标转换为可复现的检查。准确率为正确数除以总数，异常也进入分母。按类别拆分可暴露总体均值掩盖的弱点。开发集与独立测试集必须分离。

## 2. 工程案例与运行机制

分类器在 billing 上表现好但 shipping 较差，总体准确率无法反映该风险。空集合不报告虚假的 100%。

## 3. 动手实验

实现 evaluate(predict,cases)，返回 total、correct、accuracy、by_label；预测异常记为错误，空集合 accuracy=None。

先阅读 [exercise.py](exercise.py) 与 [test_lab.py](test_lab.py)，写下输入、输出、不变量和错误路径，再实现练习。不要先复制答案。

```bash
python scripts/check.py 14-evaluation --exercise
```

完成后对照 [solution.py](solution.py)，解释每个分支存在的原因。

## 4. 进阶作业

加入配对 bootstrap、置信区间、关键安全用例和状态验证；区分 pass@k 与 pass^k。

## 5. 验收与面试

- 给出正常、边界、失败各一个例子并新增测试。
- 解释这个实现的时间与空间复杂度、适用范围与生产缺口。
- 写一份简短设计决策记录：方案、替代方案、代价、监控指标。

## 6. 延伸学习


- [OpenAI building agents](https://developers.openai.com/tracks/building-agents)
- [Agent evaluation example: SWE-bench](https://www.swebench.com/)
- [Python unittest](https://docs.python.org/3/library/unittest.html)
