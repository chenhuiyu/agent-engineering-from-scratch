# Agent Loop 与终止条件

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/06-agent-loop/notebook.ipynb)

[English](README.md) · [课程主页](../../README.zh-CN.md)

![Agent 循环](../../docs/diagrams/agent-loop.svg)
*图：Agent 循环——每次迭代消耗预算，以明确的停止条件结束。*

## 1. 原理与基础知识

Workflow 的路径主要由代码指定；Agent 根据观察动态选择动作。Agent Loop 是一个状态机：模型提出动作、runtime 校验、工具执行、观察加入历史、再次决策。每一步消耗预算，终止条件必须明确。

图：Agent 循环——每次迭代消耗预算，以明确的停止条件结束。

![Agent Loop 与终止条件 — 图表](../../docs/diagrams/mermaid/06-agent-loop.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Observe"] --> B["Decide"]
    B --> C["Final answer?"]
    C -->|"yes"| D["Stop"]
    C -->|"no"| E["Budget left?"]
    E -->|"no"| F["Stop, budget spent"]
    E -->|"yes"| G["Act"]
    G --> H["New observation"]
    H --> B
```
</details>

## 2. 工程案例与运行机制

订单查询 Agent 第一步提出 lookup，工具返回状态，第二步输出答案。异常动作、循环、预算耗尽都必须有可观测的失败结果。

图：每个出口都是显式的：最终答案返回，动作畸形或预算耗尽抛 RuntimeError，重复动作触发卡死检测。

![Agent Loop 的失败出口 — 图表](../../docs/diagrams/mermaid/06-agent-loop-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["run model, tool, max_steps 5"] --> B["Model returns final?"]
    B -->|"yes"| C["Return answer, events"]
    B -->|"no"| D["Malformed action?"]
    D -->|"yes"| E["RuntimeError"]
    D -->|"no"| F["Steps left?"]
    F -->|"no"| E
    F -->|"yes"| G["Call tool, record event"]
    G --> H["Same action repeated?"]
    H -->|"yes"| I["Stuck loop: repeated-action detector"]
    H -->|"no"| B
    J["Tool exception"] --> K["Propagates to caller"]
```
</details>

## 3. 动手实验

实现 run(model,tool,max_steps=5)。model 接收历史，返回 {final: string} 或 {tool: name,args: dict}。返回 (answer,events)，非法动作或超步数抛 RuntimeError。

先阅读 [exercise.py](exercise.py) 与 [test_lab.py](test_lab.py)，写下输入、输出、不变量和错误路径，再实现练习。不要先复制答案。

```bash
python scripts/check.py 06-agent-loop --exercise
```

完成后对照 [solution.py](solution.py)，解释每个分支存在的原因。

## 4. 进阶作业

区分合法轮询与死循环；加入总时间、token、费用和最大工具调用预算；对工具失败设计恢复策略。

## 5. 验收与面试

- 给出正常、边界、失败各一个例子并新增测试。
- 解释这个实现的时间与空间复杂度、适用范围与生产缺口。
- 写一份简短设计决策记录：方案、替代方案、代价、监控指标。

## 6. 延伸学习


- [Building effective agents](https://www.anthropic.com/research/building-effective-agents)
- [ReAct paper](https://arxiv.org/abs/2210.03629)
- [A practical guide](https://openai.com/business/guides-and-resources/a-practical-guide-to-building-ai-agents/)

## 运行

两种运行方式：在仓库根目录用 `python scripts/check.py 06-agent-loop` 本地运行，或点击顶部的 **Open in Colab** 徽章直接在浏览器里运行交互式笔记本，无需配置。笔记本画出智能体循环的步骤时间线，以及每步的 token 预算消耗。
