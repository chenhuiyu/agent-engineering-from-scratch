# 数值稳定性与采样

[English](README.md) · [课程主页](../../README.zh-CN.md)

**L1 · 60–120 min**

## 1. 原理、数学与取舍

Softmax 将 logit 转为离散分布。先减最大值再取指数：p_i=exp((z_i-max(z))/T)/sum_j exp((z_j-max(z))/T)，数学等价但避免上溢。温度必须为正，logit 必须有限。熵 H=-sum p log p 度量分布不确定性，不代表事实正确性。贪心解码与 nucleus sampling 在多样性和可复现性间取舍。

图：温度在数值稳定的 softmax 之后重塑分布——贪心可复现，采样更多样。

![数值稳定性与采样 — 图表](../../docs/diagrams/mermaid/18-sampling.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Logits"] --> B["Subtract max"]
    B --> C["Stable softmax"]
    C --> D["Temperature"]
    D --> E["Low T, near greedy"]
    D --> F["High T, diverse"]
    E --> G["Sample token"]
    F --> G
```
</details>

## 2. 工程案例

对 [1000,1001] 直接 exp 会溢出，稳定版本约为 [.269,.731]。词表大小 V，时间和空间均 O(V)。

图：直接算 exp 会溢出成 inf；先减最大值再算，数学等价，得到 exp(0) 与 exp(1)，约 0.269 与 0.731。

![朴素 vs 稳定 softmax：logits 1000、1001 — 图表](../../docs/diagrams/mermaid/18-sampling-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Logits 1000, 1001"] --> B["Naive exp"]
    B --> C["Overflow: inf"]
    A --> D["Subtract max first"]
    D --> E["exp 0, exp 1"]
    E --> F["Stable softmax"]
    F --> G["About 0.269, 0.731"]
    H["Same math"] --> I["No overflow"]
    J["Rules"] --> K["Temperature positive, logits finite"]
```
</details>

## 3. 动手实验与契约

实现 distribution(logits, temperature=1)，输出归一化概率，非法输入抛 ValueError。

先写正常、边界、失败测试，再实现练习；通过后比较参考答案。 [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 18-sampling --exercise
```

## 4. 进阶研究作业

实现 top-p 与固定随机种子采样，比较温度与熵。

图：贪心解码每步取最可能 token，可复现；核采样从累计概率超过 p 的最小集合里抽样，更多样；熵衡量不确定性，不是真实性。

![贪心解码 vs 核采样 — 图表](../../docs/diagrams/mermaid/18-sampling-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Greedy decoding"] --> B["Most likely token each step"]
    A --> C["Reproducible"]
    D["Nucleus top-p sampling"] --> E["Sample from smallest set over p"]
    D --> F["Diverse, less reproducible"]
    G["Temperature"] --> H["Low: sharper, near greedy"]
    G --> I["High: flatter, more diverse"]
    J["Entropy H"] --> K["Measures uncertainty, not truth"]
```
</details>

## 5. 验收与阅读

交付：测试通过、一个新增反例、一份设计决策记录（假设、复杂度、失败模式、生产缺口及验证指标）。阅读一手资料并记录版本。

- https://stanford-cs336.github.io/spring2025/
