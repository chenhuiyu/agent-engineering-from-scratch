# Token Bucket 限流与准入

[English](README.md) · [课程主页](../../README.zh-CN.md)

**L4 · 60–120 min**

## 1. 原理、数学与取舍

令牌桶每秒补充 r 个令牌，上限 C：b(t)=min(C,b(t0)+r*(t-t0))。余额足够才接受请求。相比固定速率，允许突发流量。分布式需协调或划分配额；本实现单线程。

图：令牌桶有令牌就放行——桶空时超额请求被拒绝，而不是无限排队。

![Token Bucket 限流与准入 — 图表](../../docs/diagrams/mermaid/31-rate-limit.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Request arrives"] --> B["Tokens available?"]
    B -->|"yes"| C["Spend token"]
    B -->|"no"| D["Deny"]
    C --> E["Allow request"]
    F["Refill over time"] --> B
    D --> G["Retry after delay"]
```
</details>

## 2. 工程案例

容量 3、速率 2/s：t=0 消耗 3，立即请求拒绝，t=.5 可消耗 1。

图：t=0 时三次取用耗尽桶；下一次取用被拒，直到 t=0.5 补充一个令牌。

![工程案例：容量 3、速率每秒 2](../../docs/diagrams/mermaid/31-rate-limit-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Capacity 3, rate 2/s"] --> B["t=0: take 1, take 1, take 1"]
    B --> C["Bucket empty"]
    C --> D["t=0: take 1, reject"]
    D --> E["t=0.5: refill +1 token"]
    E --> F["t=0.5: take 1, allow"]
    F --> G["b(t) = min(C, b(t0) + r*(t-t0))"]
```
</details>

## 3. 动手实验与契约

实现 Bucket(capacity,rate,now=0) 与 take(cost,now)，根据单调时间补充，余额足够返回 True，非法参数抛 ValueError。

先写正常、边界、失败测试，再实现练习；通过后比较参考答案。 [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 31-rate-limit --exercise
```

## 4. 进阶研究作业

比较用户级与全局配额，加入有界队列，测试过载和公平性。

图：Token Bucket 允许容量内的突发；固定速率门不允许。分布式配额需要协调或分区。

![Token Bucket 与固定速率门对比](../../docs/diagrams/mermaid/31-rate-limit-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Token bucket"] --> B["Bursts allowed up to C"]
    A --> C["Refills at rate r"]
    D["Fixed constant-rate gate"] --> E["No bursts"]
    D --> F["Steady rate only"]
    B --> G["Choose bucket for bursty agents"]
    E --> G
    C --> H["Distributed: coordinate or partition quota"]
    F --> H
```
</details>

## 5. 验收与阅读

交付：测试通过、一个新增反例、一份设计决策记录（假设、复杂度、失败模式、生产缺口及验证指标）。阅读一手资料并记录版本。

- https://sre.google/sre-book/handling-overload/

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

令牌桶按 r 补 token 至 C，准入消费1或加权成本。允许可用 token 内突发且限长程到达。单调时钟和并发原子记账；限速不限制活跃或队列。

### 先预测，再看答案

**问题：** C5、r2/s 初满，t0 用5，.2s 和 .5s 各请求1。谁通过？

<details><summary>完整参考解析</summary>

.2 只有 .4 拒；.5 累补1通过（拒绝不消费）。不超 C；定义等待/拒，防负时间差。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
import math
class Bucket:
    def __init__(self,capacity,rate,now=0):
        if not all(map(math.isfinite,[capacity,rate,now])) or capacity<=0 or rate<=0: raise ValueError('policy')
        self.capacity=capacity; self.rate=rate; self.time=now; self.tokens=capacity
    def take(self,cost,now):
        if not all(map(math.isfinite,[cost,now])) or cost<=0 or now<self.time: raise ValueError('request')
        self.tokens=min(self.capacity,self.tokens+(now-self.time)*self.rate); self.time=now
        if self.tokens<cost: return False
        self.tokens-=cost; return True
```

</details>

```bash
python scripts/check.py 31-rate-limit
python scripts/check.py 31-rate-limit --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

虚拟时钟重放尖峰长闲加权并发，验准入工作≤初 C+rT、无负、闲上限。比固定窗边界，结合并发队列限，拒绝与 Goodput 分报。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
