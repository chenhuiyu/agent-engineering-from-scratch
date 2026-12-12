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

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

MCTS 反复选择扩展 Rollout 回传估动作值，UCT 经验奖加探索。回传选路径；未访子显式。随机/对抗环境需正确转移和视角。

### 先预测，再看答案

**问题：** 父 N100、A均.8,n90、B均.6,n10，UCT bonus sqrt(2ln100/n)，选谁？

<details><summary>完整参考解析</summary>

A≈1.12、B≈1.56，选 B。低经验均仍值得探索。确定终态树单视角；零和对抗回传要处理轮次/值视角。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def mcts(tree,rewards,root,steps,seed):
    import math,random
    from collections import defaultdict
    if type(steps) is not int or steps<1 or not tree.get(root):raise ValueError("invalid budget/root")
    rng=random.Random(seed);n=defaultdict(int);total=defaultdict(float)
    for _ in range(steps):
        path=[root];u=root
        while tree.get(u):
            children=tree[u];unseen=[v for v in children if n[tuple(path+[v])]==0]
            if unseen:
                u=rng.choice(unseen);path.append(u)
                leaf=u;seen=set(path)
                while tree.get(leaf):
                    leaf=rng.choice(tree[leaf])
                    if leaf in seen:raise ValueError("cycle")
                    seen.add(leaf)
                reward=rewards[leaf];break
            u=max(children,key=lambda v:total[tuple(path+[v])]/n[tuple(path+[v])]+math.sqrt(2*math.log(n[tuple(path)])/n[tuple(path+[v])]))
            if u in path:raise ValueError("cycle")
            path.append(u)
        else:reward=rewards[u]
        if not 0<=reward<=1:raise ValueError("invalid reward")
        for i in range(1,len(path)+1):
            key=tuple(path[:i]);n[key]+=1;total[key]+=reward
    return max(tree[root],key=lambda v:(n[(root,v)],total[(root,v)]))
```

</details>

```bash
python scripts/check.py 78-mcts
python scripts/check.py 78-mcts --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

造欺骗有限树精确最优支，等模拟调用多种子比随机/贪心/UCT，扫探索常数，报奖、差、访问。加随机终奖，规划模拟非真实模型推理。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
