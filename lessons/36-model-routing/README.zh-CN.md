# 模型级联与质量成本前沿

[English](README.md) · [课程主页](../../README.zh-CN.md)

**L5 · 60–120 min**

## 1. 原理、数学与取舍

级联把简单任务给低成本模型，不确定任务升级更强模型。期望成本 C=c_small+P(escalate)c_large，延迟包含串行升级。置信阈值需在代表性数据校准；小模型可能自信地错。Pareto 最优方案不会在质量、时延、成本三个维度同时被支配。

图：路由器为每个任务匹配模型——简单任务用便宜快速的小模型，困难任务用大模型。

![模型级联与质量成本前沿 — 图表](../../docs/diagrams/mermaid/36-model-routing.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Task arrives"] --> B["Router scores task"]
    B --> C["Easy task?"]
    C -->|"yes"| D["Small model"]
    C -->|"no"| E["Large model"]
    D --> F["Answer"]
    E --> F
    F --> G["Log cost and quality"]
```
</details>

## 2. 工程案例

小模型成本 1、大模型 5、升级率 20%，期望成本 2，全部大模型为 5；仅示例。

图：小模型成本 1、大模型成本 5、升级率 20% 时，期望成本为 2。

![级联算术：期望成本 2，对比全用大模型 5](../../docs/diagrams/mermaid/36-model-routing-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Small model cost 1"] --> C["Expected cost"]
    B["Large model cost 5"] --> C
    D["Escalation rate 20 percent"] --> C
    C --> E["C = 1 + 0.2*5 = 2"]
    E --> F["vs always-large: 5"]
    F --> G["Save 60 percent when routing works"]
```
</details>

## 3. 动手实验与契约

实现 frontier(options)，每项 id、quality 最大化、cost 与 latency 最小化，返回排序后的非支配 ID。

先写正常、边界、失败测试，再实现练习；通过后比较参考答案。 [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 36-model-routing --exercise
```

## 4. 进阶研究作业

在开发轨迹扫描阈值，在质量和安全约束下选择，报告独立集质量与真实成本。

图：在质量、成本与延迟三项上同时被击败的选项是被支配的；其余构成前沿。

![帕累托前沿：被支配的选项出局](../../docs/diagrams/mermaid/36-model-routing-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Options: quality, cost, latency"] --> B["Option X dominated?"]
    B -->|yes: another option is better on all three| C["Drop X"]
    B -->|no| D["Keep X on frontier"]
    C --> E["frontier(options)"]
    D --> E
    E --> F["Return sorted non-dominated IDs"]
    G["Cheap model confidently wrong"] --> H["Confidence thresholds need calibration"]
    H --> F
```
</details>

## 5. 验收与阅读

交付：测试通过、一个新增反例、一份设计决策记录（假设、复杂度、失败模式、生产缺口及验证指标）。阅读一手资料并记录版本。

- https://developers.openai.com/cookbook/topic/agents
