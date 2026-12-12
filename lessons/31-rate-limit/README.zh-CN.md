# Token Bucket 限流与准入

[English](README.md) · [课程主页](../../README.zh-CN.md)

**L4 · 60–120 min**

## 1. 原理、数学与取舍

令牌桶每秒补充 r 个令牌，上限 C：b(t)=min(C,b(t0)+r*(t-t0))。余额足够才接受请求。相比固定速率，允许突发流量。分布式需协调或划分配额；本实现单线程。

图：令牌桶有令牌就放行——桶空时超额请求被拒绝，而不是无限排队。

```mermaid
graph TD
    A["Request arrives"] --> B["Tokens available?"]
    B -->|"yes"| C["Spend token"]
    B -->|"no"| D["Deny"]
    C --> E["Allow request"]
    F["Refill over time"] --> B
    D --> G["Retry after delay"]
```

## 2. 工程案例

容量 3、速率 2/s：t=0 消耗 3，立即请求拒绝，t=.5 可消耗 1。

## 3. 动手实验与契约

实现 Bucket(capacity,rate,now=0) 与 take(cost,now)，根据单调时间补充，余额足够返回 True，非法参数抛 ValueError。

先写正常、边界、失败测试，再实现练习；通过后比较参考答案。 [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 31-rate-limit --exercise
```

## 4. 进阶研究作业

比较用户级与全局配额，加入有界队列，测试过载和公平性。

## 5. 验收与阅读

交付：测试通过、一个新增反例、一份设计决策记录（假设、复杂度、失败模式、生产缺口及验证指标）。阅读一手资料并记录版本。

- https://sre.google/sre-book/handling-overload/
