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

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

路由按任务特征约束选择模型或级联。便宜模型成功与升级行为合算才省期望成本。置信非真值；阈值需留出校准、高风险护栏。

### 先预测，再看答案

**问题：** 便宜成本1、贵5，便宜后30%升级。期望级联成本？与直贵比。

<details><summary>完整参考解析</summary>

1+.3*5=2.5 vs5，假每题先便宜升级加成本。不代表质量，错误不升级可降成功；升级题延迟含两阶段。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def frontier(options):
    def dominates(a,b):
        return a['quality']>=b['quality'] and a['cost']<=b['cost'] and a['latency']<=b['latency'] and (a['quality']>b['quality'] or a['cost']<b['cost'] or a['latency']<b['latency'])
    return sorted(a['id'] for a in options if not any(dominates(b,a) for b in options))
```

</details>

```bash
python scripts/check.py 36-model-routing
python scripts/check.py 36-model-routing --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

冻结任务及两模型结果、风险特征校准。验证扫阈值，比成本质量 Pareto/p95，保安全类别覆盖。留出报便宜误接受、升级率、真结果；不以 Test 标签路由。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
