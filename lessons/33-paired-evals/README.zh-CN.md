# 配对评估与 Bootstrap 置信区间

[English](README.md) · [课程主页](../../README.zh-CN.md)

**L5 · 60–120 min**

## 1. 原理、数学与取舍

在相同任务 ID 上比较候选，消除任务间差异。配对二元结果 Δ=mean(candidate-baseline)。有放回重采样任务对，百分位区间近似不确定性，前提是任务独立且有代表性。相关任务应按簇采样；小样本和反复调参不能支持过度确定结论。

图：两个版本跑同一批任务，比较是成对的——按任务计胜负，而不是把差异平均掉。

![配对评估与 Bootstrap 置信区间 — 图表](../../docs/diagrams/mermaid/33-paired-evals.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Same task set"] --> B["Run variant A"]
    A --> C["Run variant B"]
    B --> D["Pair results"]
    C --> D
    D --> E["Count wins and losses"]
    E --> F["Paired comparison"]
```
</details>

## 2. 工程案例

基线 [0,1,0]、候选 [1,1,0]，Δ=1/3；不能据此证明稳定显著提升。

图：有放回地重采样任务对，得到 Delta 的分布；2.5 与 97.5 百分位构成区间。

![Bootstrap 流程：重采样配对，读取区间](../../docs/diagrams/mermaid/33-paired-evals-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Paired results per task"] --> B["Resample task pairs with replacement"]
    B --> C["Compute Delta per resample"]
    C --> D["Repeat 1000 draws, seed 0"]
    D --> E["2.5 and 97.5 percentiles"]
    E --> F["Interval for Delta"]
    F --> G["Small sample: wide interval, no certainty"]
```
</details>

## 3. 动手实验与契约

实现 bootstrap(base,candidate,draws=1000,seed=0)，返回均值差与 2.5/97.5 百分位区间，固定 RNG，nearest-rank 分位数。

先写正常、边界、失败测试，再实现练习；通过后比较参考答案。 [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 33-paired-evals --exercise
```

## 4. 进阶研究作业

与二元配对的 exact McNemar 检验比较，按任务族分层并预先定义发布门槛。

图：非配对比较、相关任务与反复调参都会让朴素的确定性失效。

![什么会破坏配对比较](../../docs/diagrams/mermaid/33-paired-evals-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Unpaired comparison"] --> B["Between-task variation swamps Delta"]
    C["Correlated tasks"] --> D["Need cluster resampling"]
    E["Repeated tuning on same set"] --> F["Naive certainty is invalid"]
    B --> G["Compare on identical task IDs"]
    D --> G
    F --> G
```
</details>

## 5. 验收与阅读

交付：测试通过、一个新增反例、一份设计决策记录（假设、复杂度、失败模式、生产缺口及验证指标）。阅读一手资料并记录版本。

- https://developers.openai.com/api/docs/guides/agent-evals

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

同任务比版本，逐题差 d=new−old，均值为边际改善。配对保共享难度，有放回重采样整对估不确定；同用户/源按独立簇抽。区间非等价证明。

### 先预测，再看答案

**问题：** 100题同对77、旧独3、新独5、同错15。算差并解释显著性。

<details><summary>完整参考解析</summary>

旧.80新.82，差.02，退3胜5。McNemar 8 不一致、少数3双侧 2*(1+8+28+56)/256≈.727。小效应不确定，不能称显著或等价。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
import math,random
def bootstrap(base,candidate,draws=1000,seed=0):
    if not base or len(base)!=len(candidate) or draws<1 or any(v not in (0,1) for v in [*base,*candidate]): raise ValueError('samples')
    d=[b-a for a,b in zip(base,candidate)]; n=len(d); rng=random.Random(seed)
    samples=sorted(sum(rng.choice(d) for _ in range(n))/n for _ in range(draws))
    q=lambda p:samples[max(0,math.ceil(p*draws)-1)]
    return sum(d)/n,(q(.025),q(.975))
```

</details>

```bash
python scripts/check.py 33-paired-evals
python scripts/check.py 33-paired-evals --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

用逐对 d Bootstrap，独立抽仅作刻意错误基线。冻结最小实际效应，按需簇抽；比 CI 与精确二元检验，报胜负安全退步非仅 p。调参不碰 Test。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
