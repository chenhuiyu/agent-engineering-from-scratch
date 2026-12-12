# 推测采样的分布修正

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../18-sampling/README.zh-CN.md)

**L5 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学

目标 p 与草稿 q：x~q 后以 min(1,p(x)/q(x)) 接受；拒绝质量为 1−Σmin(p,q)。从归一化正残差 (p−q)+ 重采样。接受质量与残差质量之和严格等于 p。本单 token 解析实验不实现多 token 验证或真实加速。

![Speculative sampling distribution correction](../../docs/diagrams/mermaid/57-speculative-sampling-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Draft q and target p"] -->
    B["Accepted min(p,q)"] -->
    C["Residual positive mass"] -->
    D["Exact target p"]
```
</details>

## 2. 手算案例

p=[.8,.2],q=[.5,.5]：接受质量 [.5,.2]、拒绝 .3、残差 [.3,0]。

## 3. 动手实验

实现分布修正并返回未归一化接受质量和残差，拒绝非法分布。

先阅读[测试](test_lab.py)，独立完成[练习代码](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 57-speculative-sampling --exercise
python scripts/check.py 57-speculative-sampling
```

## 4. 消融与进阶研究

从修正混合分布采样，与目标频率及置信区间比较，测草稿散度增加时的接受率。

固定种子、输入及预算，先定义基线和成功指标；记录失败样本与所有版本。明确教学组件与真实生产系统或完整论文复现的差别。

## 5. 验收

通过测试、补充一个边界反例、提交手算推导及可复现实验报告。解释时间/空间复杂度、假设与生产缺口。

## 6. 一手阅读

- https://arxiv.org/abs/2211.17192
