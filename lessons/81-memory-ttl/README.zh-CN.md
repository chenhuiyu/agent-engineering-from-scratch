# TTL 与时间感知记忆检索

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../25-memory-versioning/README.zh-CN.md)

**L3 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学或工程契约

事实即使语义相关也可能过期。相对 TTL 使用显式观察时间、过期时间及调用方提供的单调时钟。过期值不能进入检索；TTL 不等于同意、物理删除或血缘传播。时间有效性与新鲜度排序分离。

![TTL and time-aware memory retrieval](../../docs/diagrams/mermaid/81-memory-ttl-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Write fact and expiry"] -->
    B["Trusted monotonic clock"] -->
    C["Expiration filter"] -->
    D["Return valid fact"]
```
</details>

## 2. 手算或故障案例

t=10 写入 TTL=5 的事实，14.9 有效，15 无效。

## 3. 动手实验

Memory.put 与 get；拒绝时间倒退、非法 TTL；缺失或过期返回 None。

阅读[测试](test_lab.py)，独立实现[练习](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 81-memory-ttl --exercise
python scripts/check.py 81-memory-ttl
```

## 4. 消融与研究作业

在合成变化事实比较 TTL 策略，报告陈旧回答率及不必要遗忘，并整合删除血缘。

比较前固定数据/负载、种子、版本、评价协议与预算。记录全部失败与不确定性，不将离线模拟器冒充生产或真实模型结果。

## 5. 验收

通过测试，推导核心公式或不变量，补一个原创边界反例，说明时间/空间复杂度及生产局限。

## 6. 延伸阅读

- https://docs.python.org/3/library/time.html#time.monotonic
