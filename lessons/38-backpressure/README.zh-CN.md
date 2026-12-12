# 有界队列与背压

[English](README.md) · [课程主页](../../README.zh-CN.md)

**L4 · 60–120 min**

## 1. 原理、数学与取舍

Little 定律 L=λW 描述稳定系统中平均在途量、吞吐与停留时间。无界队列将过载转化为内存增长和延迟。采用有界准入、固定 worker、取消和显式拒绝。本实验用有界 asyncio 队列处理有限 iterable，不是消息中间件。

图：队列超过上限时系统开始减载——新工作被拒绝，而不是无限制堆积。

```mermaid
graph TD
    A["Work arrives"] --> B["Queue depth"]
    B --> C["Over limit?"]
    C -->|"no"| D["Accept work"]
    C -->|"yes"| E["Shed load"]
    E --> F["Reject or delay"]
    D --> G["Worker processes"]
    G --> B
```

## 2. 工程案例

3 个 worker、队列容量 2，活跃任务不超过 3，排队不超过 2。

## 3. 动手实验与契约

实现 async process(items,fn,workers=3,capacity=2)，有界队列保持输入顺序，失败传播并取消其余任务。

先写正常、边界、失败测试，再实现练习；通过后比较参考答案。 [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 38-backpressure --exercise
```

## 4. 进阶研究作业

分离排队与服务时延，加入 deadline 拒绝与租户公平性。

## 5. 验收与阅读

交付：测试通过、一个新增反例、一份设计决策记录（假设、复杂度、失败模式、生产缺口及验证指标）。阅读一手资料并记录版本。

- https://docs.python.org/3/library/asyncio-queue.html
