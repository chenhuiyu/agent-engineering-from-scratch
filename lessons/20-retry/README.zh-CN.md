# Deadline、重试与抖动

[English](README.md) · [课程主页](../../README.zh-CN.md)

**L1 · 60–120 min**

## 1. 原理、数学与取舍

超时限制等待而非副作用。只重试可恢复错误及可安全重放的操作。退避 d_i=min(cap,base*2^i)，full jitter 在 [0,d_i] 均匀采样，避免同步重试风暴。单调时钟的 deadline 覆盖全流程。本实验只规划延迟，不取消远程调用。

图：每次尝试都受 deadline 约束——带抖动的退避拉开重试间隔，deadline 到即结束。

```mermaid
graph TD
    A["Attempt"] --> B["Success?"]
    B -->|"yes"| C["Return"]
    B -->|"no"| D["Transient?"]
    D -->|"no"| E["Fail fast"]
    D -->|"yes"| F["Deadline left?"]
    F -->|"no"| G["Give up"]
    F -->|"yes"| H["Backoff with jitter"]
    H --> A
```

## 2. 工程案例

仅剩 0.4 秒时不能计划等待 0.5 秒。Retry-After 也可能超过预算。

## 3. 动手实验与契约

实现 delay(attempt,remaining,random01,base=.5,cap=8)，返回等待时间，耗尽预算则 None，校验参数。

先写正常、边界、失败测试，再实现练习；通过后比较参考答案。 [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 20-retry --exercise
```

## 4. 进阶研究作业

用假时钟实现 HTTP client 重试，测量重试放大率。

## 5. 验收与阅读

交付：测试通过、一个新增反例、一份设计决策记录（假设、复杂度、失败模式、生产缺口及验证指标）。阅读一手资料并记录版本。

- https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/
