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

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

生产可靠性结合有界资源、故障隔离、健康指标、安全发布。Rate limit 限到达，Concurrency 限活跃，Queue 限积压。重试放大过载和尾延迟。SLO 是显式用户目标非泛可用。

### 先预测，再看答案

**问题：** 到达120/s、服务100/s，恒速30秒无界队列怎样？

<details><summary>完整参考解析</summary>

积压每秒20，约600（忽略初瞬态）。等待增，重试可加剧。限制队列、拒绝/卸载、传播 deadline，测 Goodput 而非仅接收。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
import time

class Breaker:
    def __init__(self,threshold=2,cooldown=10,clock=None):
        if threshold<1 or cooldown<0: raise ValueError("invalid policy")
        self.threshold,self.cooldown,self.clock=threshold,cooldown,clock or time.monotonic
        self.failures,self.opened=0,None
    def call(self,fn):
        if self.opened is not None and self.clock()-self.opened < self.cooldown: raise RuntimeError("circuit open")
        try: result=fn()
        except Exception:
            self.failures+=1
            if self.failures>=self.threshold: self.opened=self.clock()
            raise
        self.failures,self.opened=0,None
        return result
```

</details>

```bash
python scripts/check.py 17-production
python scripts/check.py 17-production --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

虚拟时钟重放正常、尖峰、持续过载。比无界/有界卸载，报接收、SLO内完成、拒绝、p95、队列峰和恢复。按预定错误预算燃烧回滚非临时均值。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
