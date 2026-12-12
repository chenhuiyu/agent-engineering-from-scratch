# Deadline、重试与抖动

[English](README.md) · [课程主页](../../README.zh-CN.md)

**L1 · 60–120 min**

## 1. 原理、数学与取舍

超时限制等待而非副作用。只重试可恢复错误及可安全重放的操作。退避 d_i=min(cap,base*2^i)，full jitter 在 [0,d_i] 均匀采样，避免同步重试风暴。单调时钟的 deadline 覆盖全流程。本实验只规划延迟，不取消远程调用。

图：每次尝试都受 deadline 约束——带抖动的退避拉开重试间隔，deadline 到即结束。

![Deadline、重试与抖动 — 图表](../../docs/diagrams/mermaid/20-retry.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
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
</details>

## 2. 工程案例

仅剩 0.4 秒时不能计划等待 0.5 秒。Retry-After 也可能超过预算。

图：d_i = min(上限 8, 基数 0.5 x 2^i)，再在 [0, d_i] 内均匀抽样；抖动防止重试同步成突发。

![带全抖动的指数退避 — 图表](../../docs/diagrams/mermaid/20-retry-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Attempt 0 fails, transient"] --> B["d0 = min 8, 0.5 x 2^0 = 0.5s"]
    B --> C["Full jitter: uniform 0 to d0"]
    C --> D["Attempt 1 fails"]
    D --> E["d1 = min 8, 0.5 x 2^1 = 1s"]
    E --> F["Attempt 2 fails"]
    F --> G["d2 = min 8, 0.5 x 2^2 = 2s"]
    G --> H["Cap 8s stops growth"]
    I["Jitter"] --> J["Avoids synchronized retry bursts"]
```
</details>

## 3. 动手实验与契约

实现 delay(attempt,remaining,random01,base=.5,cap=8)，返回等待时间，耗尽预算则 None，校验参数。

先写正常、边界、失败测试，再实现练习；通过后比较参考答案。 [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 20-retry --exercise
```

## 4. 进阶研究作业

用假时钟实现 HTTP client 重试，测量重试放大率。

图：非瞬时失败立即失败；带副作用的写入先对账再重试；会超出剩余期限的等待返回 None——剩 0.4 秒、要等 0.5 秒就不安排等待。

![哪些失败不该重试 — 图表](../../docs/diagrams/mermaid/20-retry-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Failure"] --> B["Transient?"]
    B -->|"no"| C["Fail fast, no retry"]
    B -->|"yes"| D["Safe to repeat?"]
    D -->|"no, side effect"| E["Reconcile first, do not blind-retry"]
    D -->|"yes"| F["Deadline left?"]
    F -->|"no"| G["Give up"]
    F -->|"yes"| H["Schedule delay"]
    H --> I["Delay would exceed remaining?"]
    I -->|"yes"| J["Return None: do not schedule"]
    K["Example"] --> L["0.4s left, 0.5s wait: None"]
```
</details>

## 5. 验收与阅读

交付：测试通过、一个新增反例、一份设计决策记录（假设、复杂度、失败模式、生产缺口及验证指标）。阅读一手资料并记录版本。

- https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

重试用额外时间负载换恢复概率。指数退避拉开尝试，Jitter 去同步。所有尝试共享端到端 deadline。仅分类瞬态失败重试；歧义写需幂等/对账。

### 先预测，再看答案

**问题：** 基延迟 .1s，上限 .5s，指数倍增。前四上限？.4s 等待前剩 .15s？

<details><summary>完整参考解析</summary>

.1、.2、.4、.5秒。剩 .15s 不够 .4s；仅下一尝试可有效执行才截短，否则超时。Full Jitter 在0到上限均匀抽。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
import math
def delay(attempt,remaining,random01,base=.5,cap=8):
    if type(attempt) is not int or attempt<0 or not all(map(math.isfinite,[remaining,random01,base,cap])) or not 0<=random01<=1 or base<=0 or cap<=0: raise ValueError('policy')
    upper=cap if attempt>=max(0, math.log2(cap)-math.log2(base)) else min(cap,math.ldexp(base,attempt))
    wait=upper*random01
    return wait if remaining>wait else None
```

</details>

```bash
python scripts/check.py 20-retry
python scripts/check.py 20-retry --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

种子 RNG 假时钟同步故障比固定、指数、Jitter。报尝试、总等待、成功、重试峰。服务提示受共享 deadline，限尝试，永久错不重试，写同幂等键。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
