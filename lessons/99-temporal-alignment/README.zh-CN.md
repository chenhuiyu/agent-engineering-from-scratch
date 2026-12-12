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

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

多模态流需共享时间原点尺度，区间明边界；IoU 衡时交非语义正确。音视频时钟偏移漂移抖动；保源区间和对齐不确定。

### 先预测，再看答案

**问题：** A=[2,5)、B=[1,3)、C=[5,7)，A/B 和 A/C 交及 IoU？

<details><summary>完整参考解析</summary>

A/B交1并4 IoU.25；A/C仅接触，交0 IoU0。时钟偏移可假重叠，先校时再匹配定义容忍。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def align(window,events):
    import math
    start,end=window
    if not all(math.isfinite(x) for x in (start,end)) or end<=start:raise ValueError("invalid window")
    out=[]
    for key,a,b in events:
        if not all(math.isfinite(x) for x in (a,b)) or b<=a:raise ValueError("invalid event")
        overlap=min(end,b)-max(start,a)
        if overlap>0:out.append((key,overlap))
    return sorted(out,key=lambda x:(-x[1],x[0]))
```

</details>

```bash
python scripts/check.py 99-temporal-alignment
python scripts/check.py 99-temporal-alignment --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

模拟真音视频事件偏漂抖，比最近帧/区间交/扩窗，报事件精召、时间误差错源引用；测边界重复模态，时序与语义标签分开。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
