# 蒙特卡洛树搜索 UCT

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../74-ucb/README.zh-CN.md)

**L5 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学或工程契约

MCTS 交替选择、扩展、模拟与反传。UCT 用平均回报+c·sqrt(log(父访问数)/子访问数) 选择已访问子节点。本有限确定性单玩家树回传叶奖励；对抗游戏需考虑玩家视角。固定模拟预算支持复现。

![Monte Carlo tree search with UCT](../../docs/diagrams/mermaid/78-mcts-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Select UCT child"] -->
    B["Expand new child"] -->
    C["Roll out to leaf"] -->
    D["Backpropagate return"]
```
</details>

## 2. 手算或故障案例

根节点有终止子节点 A=.2、B=.9，多次 UCT 后 B 应访问更多。

## 3. 动手实验

mcts 返回根节点访问数最多的子节点；有限无环树，叶奖励在 [0,1]。

阅读[测试](test_lab.py)，独立实现[练习](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 78-mcts --exercise
python scripts/check.py 78-mcts
```

## 4. 消融与研究作业

固定模拟数比较贪心叶启发式、随机 rollout 与 UCT，测试欺骗性延迟奖励与分支数。

比较前固定数据/负载、种子、版本、评价协议与预算。记录全部失败与不确定性，不将离线模拟器冒充生产或真实模型结果。

## 5. 验收

通过测试，推导核心公式或不变量，补一个原创边界反例，说明时间/空间复杂度及生产局限。

## 6. 延伸阅读

- https://arxiv.org/abs/2310.04406
