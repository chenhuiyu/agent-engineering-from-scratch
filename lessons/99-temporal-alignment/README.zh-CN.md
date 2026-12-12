# 多模态时间戳对齐

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../37-grounding/README.zh-CN.md)

**L5 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学或工程契约

音频转录、图像帧及事件日志常有不同采样率。半开时间窗 [start,end) 的证据重叠长度为 max(0,min(end,b)−max(start,a))；仅边界相接不重叠。假设共享校准时钟，漂移与不确定时间戳需显式处理。

![Multimodal timestamp alignment](../../docs/diagrams/mermaid/99-temporal-alignment-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Aligned clocks"] -->
    B["Time window"] -->
    C["Interval intersection"] -->
    D["Evidence ranking"]
```
</details>

## 2. 手算或故障案例

窗口 [2,5)，证据 [1,3) 重叠 1，[5,7) 重叠 0。

## 3. 动手实验

align 输入 (ID,起点,终点) 事件，返回正重叠 (ID,长度)，按重叠降序及 ID 排序。

阅读[测试](test_lab.py)，独立实现[练习](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 99-temporal-alignment --exercise
python scripts/check.py 99-temporal-alignment
```

## 4. 消融与研究作业

注入时钟偏移及抖动，扫描容忍度测证据对齐召回和下游引用错误。

比较前固定数据/负载、种子、版本、评价协议与预算。记录全部失败与不确定性，不将离线模拟器冒充生产或真实模型结果。

## 5. 验收

通过测试，推导核心公式或不变量，补一个原创边界反例，说明时间/空间复杂度及生产局限。

## 6. 延伸阅读

- https://arxiv.org/abs/2103.00020
