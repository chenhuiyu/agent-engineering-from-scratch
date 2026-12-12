# Tracing、Metrics 与 Debugging

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/15-observability/notebook.ipynb)

[English](README.md) · [课程主页](../../README.zh-CN.md)

## 1. 原理与基础知识

Trace 表示一次请求的因果执行链，span 表示模型或工具调用。p95 是尾部延迟指标；nearest-rank 定义为排序后第 ceil(0.95n) 个值。错误率、Token、成本和延迟应按阶段归因。

图：Span 组成 Trace，延迟从分布中读取——p50 看典型情况，p95 看尾部。

```mermaid
graph TD
    A["Request"] --> B["Span model call"]
    A --> C["Span tool call"]
    B --> D["Trace"]
    C --> D
    D --> E["Collect durations"]
    E --> F["p50 typical"]
    E --> G["p95 tail"]
```

## 2. 工程案例与运行机制

将 20 个时延排序，p95 取第 19 个。空集返回 None；负值、NaN 或无穷时延无效。

## 3. 动手实验

实现 summarize(spans)，每个 span 有 duration_ms 与 ok，返回 count、errors、p95_ms；拒绝非法时延。

先阅读 [exercise.py](exercise.py) 与 [test_lab.py](test_lab.py)，写下输入、输出、不变量和错误路径，再实现练习。不要先复制答案。

```bash
python scripts/check.py 15-observability --exercise
```

完成后对照 [solution.py](solution.py)，解释每个分支存在的原因。

## 4. 进阶作业

构建 parent-child trace，计算关键路径而不是把并行 span 延迟相加；设计脱敏和采样策略。

## 5. 验收与面试

- 给出正常、边界、失败各一个例子并新增测试。
- 解释这个实现的时间与空间复杂度、适用范围与生产缺口。
- 写一份简短设计决策记录：方案、替代方案、代价、监控指标。

## 6. 延伸学习


- [OpenTelemetry GenAI semantic conventions](https://github.com/open-telemetry/semantic-conventions-genai)
- [OpenTelemetry Python](https://opentelemetry.io/docs/languages/python/)

## 运行

两种运行方式：在仓库根目录用 `python scripts/check.py 15-observability` 本地运行，或点击顶部的 **Open in Colab** 徽章直接在浏览器里运行交互式笔记本，无需配置。笔记本展示标注了 p50/p95 的延迟分布直方图，以及一次请求的追踪 span 瀑布图。
