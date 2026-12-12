# 带 Mask 的序列负对数似然

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../18-sampling/README.zh-CN.md)

**L1 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学或工程契约

单 token 目标 y 的 NLL=logsumexp(logits)−logit_y。监督损失仅平均有效标注位置，Padding 与 Prompt 可排除。Logsumexp 最大值平移避免溢出。输入已对齐下一 token 标签，真实因果 LM 训练需正确移位。

![Masked sequence negative log-likelihood](../../docs/diagrams/mermaid/66-masked-nll-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Aligned logits"] -->
    B["Active label mask"] -->
    C["Stable logsumexp"] -->
    D["Mean NLL"]
```
</details>

## 2. 手算或故障案例

[1000,1000] 对任一目标损失 log(2)，被 mask 位置不贡献损失。

## 3. 动手实验

nll(logits,labels,mask) 返回有效位置平均 NLL；拒绝长度不一致、无有效标签及非法有效行。

阅读[测试](test_lab.py)，独立实现[练习](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 66-masked-nll --exercise
python scripts/check.py 66-masked-nll
```

## 4. 消融与研究作业

对不等长回答比较 token 平均和序列平均，分析指令 mask 如何改变监督信号。

比较前固定数据/负载、种子、版本、评价协议与预算。记录全部失败与不确定性，不将离线模拟器冒充生产或真实模型结果。

## 5. 验收

通过测试，推导核心公式或不变量，补一个原创边界反例，说明时间/空间复杂度及生产局限。

## 6. 延伸阅读

- https://docs.pytorch.org/docs/stable/generated/torch.nn.CrossEntropyLoss.html
