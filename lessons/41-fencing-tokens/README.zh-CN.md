# 分布式 Worker 租约与 Fencing Token

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../40-deterministic-replay/README.zh-CN.md)

**L4 · 90–150 分钟 · Python 标准库**

## 1. 原理与工程价值

Worker 可能暂停超过租约期限，在另一个 Worker 获得任务后恢复。单靠锁无法阻止过期 Worker 写入下游资源。每次新租约分配单调递增的 Fencing Token；受保护资源拒绝低于已接受 Token 的写入，且校验和写入必须原子执行。本实验使用调用方提供的单调时钟、单协调器和模拟资源，并未实现共识协议。Fencing 不能替代幂等。

## 2. 具体案例

A 在 t=0 获取 Token 1，t=5 到期。B 在 t=5 获取 Token 2 并写入。A 恢复后用 Token 1 写入，资源拒绝。在 B 的 Token 尚未到达资源之前，仅靠 Fencing 无法推断 A 已过期。

## 3. 动手实验

实现 Lease.acquire(now, ttl)：租约有效时返回 None，否则返回递增整数 Token。实现 Sink.write(token,value)：只接受正整数且不低于历史最高 Token 的写入。两者都是单线程模拟。

先阅读[测试](test_lab.py)，独立完成[练习代码](exercise.py)，再查看[参考实现](solution.py)。

```bash
python scripts/check.py 41-fencing-tokens --exercise
python scripts/check.py 41-fencing-tokens
```

## 4. 故障驱动进阶作业

构造时钟跳变与 Worker 暂停的故障时间表；用事务计数器替换协调器，并实现原子下游更新。讨论不支持 Fencing Token 的外部 API 如何对账。

## 5. 验收标准

提交通过的测试、至少一个原创反例、实验或故障轨迹，以及一份简短设计评审，说明假设、取舍和局限。区分代码已验证的性质与尚未具备的生产保证。

## 6. 一手参考资料

- https://redis.io/docs/latest/reference/patterns/distributed-locks/

阅读官方资料并对比生产契约与教学实现，记录版本或访问日期。
