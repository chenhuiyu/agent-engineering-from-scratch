# 生产可靠性与 Circuit Breaker

[English](README.md) · [课程主页](../../README.zh-CN.md)

![生产架构](../../docs/diagrams/production-topology.svg)
*图：生产架构——每个不可逆副作用只有一个负责人；遥测和评估在模型之外。*

## 1. 原理与基础知识

生产服务需要超时、取消、限流、健康检查、隔离与观测。熔断器连续失败到阈值后打开，冷却后允许探测。liveness 表示进程存活，readiness 表示可接收流量。

图：网关在熔断器后接工作节点——反复失败会打开熔断器，流量走降级路径。

![生产可靠性与 Circuit Breaker — 图表](../../docs/diagrams/mermaid/17-production.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Request"] --> B["Gateway"]
    B --> C["Worker"]
    C --> D["Dependency"]
    D -->|"repeated failures"| E["Circuit breaker opens"]
    E --> F["Fallback response"]
    D -->|"healthy"| G["Response"]
    E --> H["Probe after cooldown"]
    H --> D
```
</details>

## 2. 工程案例与运行机制

依赖连续失败两次后打开熔断器，冷却期间不调用；用假单调时钟推进时间，成功探测后恢复。

图：关闭态放行调用，2 次失败后打开熔断器，直接抛 RuntimeError 且不调用 fn；10 秒冷却后放行一次探针，成功则关闭并清零计数。

![熔断器状态机 — 图表](../../docs/diagrams/mermaid/17-production-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Closed: calls pass through"] --> B["Failure?"]
    B -->|"yes"| C["Count failures"]
    C --> D["Threshold 2 reached?"]
    D -->|"no"| A
    D -->|"yes"| E["Open: raise RuntimeError, fn NOT called"]
    E --> F["Cooldown 10s elapsed?"]
    F -->|"no"| E
    F -->|"yes"| G["Half-open: one probe call"]
    G -->|"success"| H["Closed, counter reset"]
    G -->|"failure"| E
    I["Liveness vs readiness"] --> J["Alive is not ready to serve"]
```
</details>

## 3. 动手实验

实现 Breaker(threshold=2,cooldown=10,clock=...) 与 call(fn)，打开时抛 RuntimeError，原始失败继续抛出，冷却后探测，成功重置。

先阅读 [exercise.py](exercise.py) 与 [test_lab.py](test_lab.py)，写下输入、输出、不变量和错误路径，再实现练习。不要先复制答案。

```bash
python scripts/check.py 17-production --exercise
```

完成后对照 [solution.py](solution.py)，解释每个分支存在的原因。

## 4. 进阶作业

并发环境限制 half-open 探测次数；区分业务拒绝与依赖故障；加入 bulkhead、限流和负载测试。

## 5. 验收与面试

- 给出正常、边界、失败各一个例子并新增测试。
- 解释这个实现的时间与空间复杂度、适用范围与生产缺口。
- 写一份简短设计决策记录：方案、替代方案、代价、监控指标。

## 6. 延伸学习


- [Google SRE book](https://sre.google/sre-book/table-of-contents/)
- [Azure circuit breaker pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/circuit-breaker)
- [FastAPI tutorial](https://fastapi.tiangolo.com/tutorial/)
