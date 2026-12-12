# 确定性重放与事件溯源执行

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../27-checkpoint/README.zh-CN.md)

**L4 · 90–150 分钟 · Python 标准库**

## 1. 原理与工程价值

可重放工作流通过按顺序折叠事件历史重建状态：s(t+1)=reduce(s(t),e(t))。模型调用、当前时间、随机选择、外部 API 返回都是非确定性输入，应记录结果而不是在重放时重新执行。严格序号与状态转换契约可以发现遗漏、重复事件和非法转换。本实验仅实现 Reducer，并不提供持久化事件库。记录意图不代表外部副作用已完成；不确定的执行状态需要稳定幂等键及对账机制。

## 2. 具体案例

事件 started、tool_result('order found')、finished 重建已完成状态和历史结果，不产生任何新工具调用。未开始就完成是非法状态转换。

## 3. 动手实验

实现 replay(events)。事件字典包含从 1 开始的连续 seq、kind 和可选 value。只能启动一次；只在 running 状态接受工具结果；只能结束一次。拒绝非法转换及序号缺口；空历史返回 new 状态。

先阅读[测试](test_lab.py)，独立完成[练习代码](exercise.py)，再查看[参考实现](solution.py)。

```bash
python scripts/check.py 40-deterministic-replay --exercise
python scripts/check.py 40-deterministic-replay
```

## 4. 故障驱动进阶作业

为事件 Schema 增加版本，在工作流升级后重放旧测试数据。设计支持原子序号、快照、压缩及恢复的追加式存储，解释为何 LLM 调用不能进入确定性 Reducer。

## 5. 验收标准

提交通过的测试、至少一个原创反例、实验或故障轨迹，以及一份简短设计评审，说明假设、取舍和局限。区分代码已验证的性质与尚未具备的生产保证。

## 6. 一手参考资料

- https://docs.temporal.io/encyclopedia/retry-policies

阅读官方资料并对比生产契约与教学实现，记录版本或访问日期。
