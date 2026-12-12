# 依赖任务的关键路径规划

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../07-workflows-planning/README.zh-CN.md)

**L4 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学或工程契约

DAG 节点 v 最早完成时刻为 duration(v)+前驱最早完成最大值。所有节点最大值是无限 Worker 的 makespan 下界；有限资源争用增加延迟。拓扑处理检测环，避免递归永久等待。

![Critical-path planning under dependencies](../../docs/diagrams/mermaid/79-critical-path-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Dependency DAG"] -->
    B["Topological order"] -->
    C["Earliest finish"] -->
    D["Makespan bound"]
```
</details>

## 2. 手算或故障案例

A=2、B=4 无依赖，C=3 依赖 A、B，最早完成为 7。

## 3. 动手实验

critical_path 返回最早完成映射；校验缺失节点、负时长及环。

阅读[测试](test_lab.py)，独立实现[练习](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 79-critical-path --exercise
python scripts/check.py 79-critical-path
```

## 4. 消融与研究作业

加入 Worker 上限，比较列表调度与关键路径下界，解释排队开销。

比较前固定数据/负载、种子、版本、评价协议与预算。记录全部失败与不确定性，不将离线模拟器冒充生产或真实模型结果。

## 5. 验收

通过测试，推导核心公式或不变量，补一个原创边界反例，说明时间/空间复杂度及生产局限。

## 6. 延伸阅读

- https://docs.python.org/3/library/graphlib.html
