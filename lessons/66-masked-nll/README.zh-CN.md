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

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

NLL 罚目标 token 低概率；自回归标签移到下一位置。Mask 排除 Padding/非目标；分母有效 token 非总长。按序列均值和按 token 权重不同。

### 先预测，再看答案

**问题：** 三目标概率 [.5,.25,.1]、Mask[1,1,0]，平均 NLL？全0？

<details><summary>完整参考解析</summary>

(−ln.5−ln.25)/2≈1.03972，第三排除。全 Mask 显式 skip/错非除零；分布训练全局和 loss/有效计数再均。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def nll(logits,labels,mask):
    import math
    if not len(logits)==len(labels)==len(mask):raise ValueError("length mismatch")
    out=[]
    for row,y,keep in zip(logits,labels,mask):
        if not keep:continue
        if not row or type(y) is not int or not 0<=y<len(row) or not all(math.isfinite(x) for x in row):
            raise ValueError("invalid active row")
        m=max(row)
        out.append(math.log(sum(math.exp(x-m) for x in row))+(m-row[y]))
    if not out:raise ValueError("empty supervision")
    return sum(out)/len(out)
```

</details>

```bash
python scripts/check.py 66-masked-nll
python scripts/check.py 66-masked-nll --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

极 logits 比稳定 LSE 与朴素 log，测 Mask/shift/非法索引。变长展示 token/序列均；模拟分片 loss 和/count。留出 Loss 非单批。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
