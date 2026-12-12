# Harness、事务与幂等

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/13-harness/notebook.ipynb)

[English](README.md) · [课程主页](../../README.zh-CN.md)

## 1. 原理与基础知识

Harness 管理模型之外的状态、工具、检查点和执行环境。幂等键确保重复请求不会重复改变状态；键相同而参数不同是冲突。单数据库事务可以原子提交操作记录与业务状态。

图：每一步都幂等——相同 key 重放得到相同结果，检查点在确认进度前持久化。

```mermaid
graph LR
    A["Step with op id"] --> B["Checkpoint state"]
    B --> C["Execute once"]
    C --> D["Persist result"]
    D --> E["Acknowledge"]
    F["Retry same op id"] --> G["Return stored result"]
    G --> E
```

## 2. 工程案例与运行机制

积分增加 10 后客户端超时，使用相同 op_id 重试不会再次增加；改成增加 20 应冲突。

## 3. 动手实验

实现 apply(db,op_id,delta)，在 SQLite 事务内记录操作并更新积分，重复同参数返回当前余额，不同参数抛 ValueError。

先阅读 [exercise.py](exercise.py) 与 [test_lab.py](test_lab.py)，写下输入、输出、不变量和错误路径，再实现练习。不要先复制答案。

```bash
python scripts/check.py 13-harness --exercise
```

完成后对照 [solution.py](solution.py)，解释每个分支存在的原因。

## 4. 进阶作业

分析崩溃点；实现 outbox 及下游去重，区分本地事务与外部副作用。

## 5. 验收与面试

- 给出正常、边界、失败各一个例子并新增测试。
- 解释这个实现的时间与空间复杂度、适用范围与生产缺口。
- 写一份简短设计决策记录：方案、替代方案、代价、监控指标。

## 6. 延伸学习


- [SQLite transactions](https://docs.python.org/3/library/sqlite3.html)
- [AWS idempotent APIs](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/)
- [OpenAI Agents SDK](https://openai.github.io/openai-agents-python/)

## 运行

两种运行方式：在仓库根目录用 `python scripts/check.py 13-harness` 本地运行，或点击顶部的 **Open in Colab** 徽章直接在浏览器里运行交互式笔记本，无需配置。笔记本画出每步的重试次数，以及一次模拟崩溃前后的检查点/恢复时间线。
