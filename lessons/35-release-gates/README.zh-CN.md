# 灰度发布与门槛

[English](README.md) · [课程主页](../../README.zh-CN.md)

**L5 · 60–120 min**

## 1. 原理、数学与取舍

发布需同时满足产品与安全约束。Canary 用小流量与稳定基线比较，配监控与回滚。Shadow 执行不得产生副作用。预定义样本量、质量容忍度与时延预算减少挑选结果。本实验用确定性门槛，不做显著性检验。

图：发布要经过评估套件与门禁——绿灯上线，红灯回滚，没有未度量的发布。

![灰度发布与门槛 — 图表](../../docs/diagrams/mermaid/35-release-gates.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["New version"] --> B["Eval suite"]
    B --> C["Gate checks"]
    C -->|"pass"| D["Promote"]
    C -->|"fail"| E["Rollback"]
    D --> F["Monitor live"]
    F --> G["Regression?"]
    G -->|"yes"| E
    G -->|"no"| H["Stay live"]
```
</details>

## 2. 工程案例

候选更快但出现一次禁止写入，直接否决；样本极小即使全对也不足以放量。

图：任何违规、质量下降超 0.02 或 p95 超 2000 都回滚；样本太少则暂缓；其余放行。

![门槛决策树：回滚、暂缓、放行](../../docs/diagrams/mermaid/35-release-gates-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["gate(n, quality, baseline, p95, violations)"] --> B["violations > 0?"]
    B -->|yes| C["Rollback"]
    B -->|no| D["quality drop > 0.02?"]
    D -->|yes| C
    D -->|no| E["p95 > 2000ms?"]
    E -->|yes| C
    E -->|no| F["n < 100?"]
    F -->|yes| G["Hold"]
    F -->|no| H["Promote"]
```
</details>

## 3. 动手实验与契约

实现 gate(n,quality,baseline,p95,violations,min_n=100)，返回 hold/rollback/promote；有违规、质量下降超过 .02 或 p95>2000 回滚，其余样本不足 hold。

先写正常、边界、失败测试，再实现练习；通过后比较参考答案。 [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 35-release-gates --exercise
```

## 4. 进阶研究作业

设计用户级 A/B 分流、护栏监控与序贯检验策略，考虑任务分布和延迟结果。

图：小流量与稳定基线对比；出现回归即回滚，影子运行不产生副作用。

![带监控与回滚的灰度发布](../../docs/diagrams/mermaid/35-release-gates-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["New version"] --> B["Canary: small cohort"]
    B --> C["Compare vs stable baseline"]
    C --> D["Monitor quality + latency"]
    D --> E["Regression?"]
    E -->|yes| F["Rollback"]
    E -->|no| G["Promote wider"]
    H["Shadow execution"] --> I["No side effects"]
    I --> C
```
</details>

## 5. 验收与阅读

交付：测试通过、一个新增反例、一份设计决策记录（假设、复杂度、失败模式、生产缺口及验证指标）。阅读一手资料并记录版本。

- https://sre.google/sre-book/table-of-contents/
