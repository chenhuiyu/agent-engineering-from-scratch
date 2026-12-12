# Workflow、规划与 DAG

[English](README.md) · [课程主页](../../README.zh-CN.md)

## 1. 原理与基础知识

常见模式包括顺序链、路由、并行 fan-out、评估-修订和 orchestrator-worker。DAG 的有向边表示依赖；拓扑排序只能保证依赖顺序，不能保证计划在权限、资源上可执行。

图：计划是一个 DAG——任务只有在依赖完成后才能运行，有环的计划在执行前被拒绝。

```mermaid
graph TD
    A["Validate plan"] --> B["Cycle?"]
    B -->|"yes"| C["Reject plan"]
    B -->|"no"| D["Fetch order"]
    D --> F["Check policy"]
    E["Fetch profile"] --> F
    F --> G["Decide refund"]
    G --> H["Notify customer"]
```

## 2. 工程案例与运行机制

先查订单，才能检查政策；独立任务可并行。未知依赖和环必须在执行前拒绝。

## 3. 动手实验

实现 order_tasks(graph)，graph 将任务映射到依赖列表；每次选字典序最小的就绪任务，未知依赖或循环抛 ValueError。

先阅读 [exercise.py](exercise.py) 与 [test_lab.py](test_lab.py)，写下输入、输出、不变量和错误路径，再实现练习。不要先复制答案。

```bash
python scripts/check.py 07-workflows-planning --exercise
```

完成后对照 [solution.py](solution.py)，解释每个分支存在的原因。

## 4. 进阶作业

使用入度表和优先队列优化复杂度；模拟单个节点失败、重规划及取消下游任务。

## 5. 验收与面试

- 给出正常、边界、失败各一个例子并新增测试。
- 解释这个实现的时间与空间复杂度、适用范围与生产缺口。
- 写一份简短设计决策记录：方案、替代方案、代价、监控指标。

## 6. 延伸学习


- [Agent workflow patterns](https://www.anthropic.com/research/building-effective-agents)
- [Python graphlib](https://docs.python.org/3/library/graphlib.html)
