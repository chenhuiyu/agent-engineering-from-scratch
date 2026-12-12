# 异步 I/O、超时与并发

[English](README.md) · [课程主页](../../README.zh-CN.md)

## 1. 原理与基础知识

并发是交错推进任务，并行是同时执行。asyncio 协程主动让出事件循环，阻塞 I/O 会拖慢其他协程。信号量限制活跃请求数，但不限制排队任务数；超时并不证明远端写入失败。

## 2. 工程案例与运行机制

并发检索多个独立文档，使用 semaphore 限制并发，并保持输入顺序。慢请求超时后取消其他未完成任务。

## 3. 动手实验

实现 fetch_all(items, fetch, limit=3, timeout=1)，保持输入顺序，限制活跃请求数，每次调用有超时，非正限制抛 ValueError。

先阅读 [exercise.py](exercise.py) 与 [test_lab.py](test_lab.py)，写下输入、输出、不变量和错误路径，再实现练习。不要先复制答案。

```bash
python scripts/check.py 03-async-resilience --exercise
```

完成后对照 [solution.py](solution.py)，解释每个分支存在的原因。

## 4. 进阶作业

用有界队列与固定 worker 处理百万条任务；加入全局 deadline、重试抖动和取消传播。

## 5. 验收与面试

- 给出正常、边界、失败各一个例子并新增测试。
- 解释这个实现的时间与空间复杂度、适用范围与生产缺口。
- 写一份简短设计决策记录：方案、替代方案、代价、监控指标。

## 6. 延伸学习


- [asyncio tasks](https://docs.python.org/3/library/asyncio-task.html)
- [Synchronization primitives](https://docs.python.org/3/library/asyncio-sync.html)
