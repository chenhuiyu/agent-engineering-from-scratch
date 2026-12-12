# 连续批处理调度

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../55-kv-memory/README.zh-CN.md)

**L5 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学

静态批次等待最长请求完成才准入下一批；迭代调度每有空槽即准入。在简化 Decoder 中每个活跃请求每 tick 生成一 token，所有请求 t=0 到达且 prefill 免费。完成时间均值为平均延迟；总 tick 不是实测硬件加速。

![Continuous batching scheduling](../../docs/diagrams/mermaid/58-continuous-batching-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Waiting requests"] -->
    B["Admit to active slots"] -->
    C["Decode one tick"] -->
    D["Release finished slots"]
```
</details>

## 2. 手算案例

长度 [1,5,1,1]、容量 2 时静态完成 [1,5,6,6]，连续完成 [1,5,2,3]。

## 3. 动手实验

实现返回每请求完成 tick 的调度。

先阅读[测试](test_lab.py)，独立完成[练习代码](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 58-continuous-batching --exercise
python scripts/check.py 58-continuous-batching
```

## 4. 消融与进阶研究

加入错峰到达、prefill 成本与 token 预算，在相同轨迹比较首 token 延迟及 token 间延迟。

固定种子、输入及预算，先定义基线和成功指标；记录失败样本与所有版本。明确教学组件与真实生产系统或完整论文复现的差别。

## 5. 验收

通过测试、补充一个边界反例、提交手算推导及可复现实验报告。解释时间/空间复杂度、假设与生产缺口。

## 6. 一手阅读

- https://www.usenix.org/conference/osdi22/presentation/yu
