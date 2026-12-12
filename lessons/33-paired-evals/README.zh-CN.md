# 配对评估与 Bootstrap 置信区间

[English](README.md) · [课程主页](../../README.zh-CN.md)

**L5 · 60–120 min**

## 1. 原理、数学与取舍

在相同任务 ID 上比较候选，消除任务间差异。配对二元结果 Δ=mean(candidate-baseline)。有放回重采样任务对，百分位区间近似不确定性，前提是任务独立且有代表性。相关任务应按簇采样；小样本和反复调参不能支持过度确定结论。

图：两个版本跑同一批任务，比较是成对的——按任务计胜负，而不是把差异平均掉。

```mermaid
graph LR
    A["Same task set"] --> B["Run variant A"]
    A --> C["Run variant B"]
    B --> D["Pair results"]
    C --> D
    D --> E["Count wins and losses"]
    E --> F["Paired comparison"]
```

## 2. 工程案例

基线 [0,1,0]、候选 [1,1,0]，Δ=1/3；不能据此证明稳定显著提升。

## 3. 动手实验与契约

实现 bootstrap(base,candidate,draws=1000,seed=0)，返回均值差与 2.5/97.5 百分位区间，固定 RNG，nearest-rank 分位数。

先写正常、边界、失败测试，再实现练习；通过后比较参考答案。 [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 33-paired-evals --exercise
```

## 4. 进阶研究作业

与二元配对的 exact McNemar 检验比较，按任务族分层并预先定义发布门槛。

## 5. 验收与阅读

交付：测试通过、一个新增反例、一份设计决策记录（假设、复杂度、失败模式、生产缺口及验证指标）。阅读一手资料并记录版本。

- https://developers.openai.com/api/docs/guides/agent-evals
