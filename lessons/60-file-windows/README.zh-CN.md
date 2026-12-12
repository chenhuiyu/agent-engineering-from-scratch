# 有界代码文件窗口

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../59-ast-index/README.zh-CN.md)

**L3 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学

Agent 应请求小而显式的行范围，而非整文件倾倒。有界窗口含稳定的一基行号及截断元数据，严格边界避免负索引歧义。本实验仅处理已提供文本，任意文件路径授权属于工具边界。

![Bounded repository context windows](../../docs/diagrams/mermaid/60-file-windows-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Requested line range"] -->
    B["Validate bounds"] -->
    C["Apply maximum"] -->
    D["Numbered context"]
```
</details>

## 2. 手算案例

请求第 4–10 行且 max_lines=3 时返回 4–6 行并标记截断。

## 3. 动手实验

实现有界行窗口及截断标志。

先阅读[测试](test_lab.py)，独立完成[练习代码](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 60-file-windows --exercise
python scripts/check.py 60-file-windows
```

## 4. 消融与进阶研究

固定代码理解任务比较整文件及符号窗口的上下文 token，记录遗漏依赖失败。

固定种子、输入及预算，先定义基线和成功指标；记录失败样本与所有版本。明确教学组件与真实生产系统或完整论文复现的差别。

## 5. 验收

通过测试、补充一个边界反例、提交手算推导及可复现实验报告。解释时间/空间复杂度、假设与生产缺口。

## 6. 一手阅读

- https://arxiv.org/abs/2405.15793

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

Coding Agent 读相关行有界窗口适配上下文。半开区间简边界，重叠保定义但耗 token。行号映当前版本；字节字符非 token 数。避免丢必要导入/Scope。

### 先预测，再看答案

**问题：** 窗[5,10)、[8,12)、[20,22)，合重叠及唯一行数？

<details><summary>完整参考解析</summary>

合[5,12)、[20,22)，7+2=9行。相邻按政策合；一致裁文件长，保源文件/hash/偏移用于保护编辑。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def window(text,start,end,max_lines):
    if any(type(v) is not int for v in (start,end,max_lines)) or start<1 or end<start or max_lines<1:
        raise ValueError("invalid range")
    lines=text.splitlines()
    stop=min(end,len(lines))
    cap=min(stop,start+max_lines-1)
    return [(i,lines[i-1]) for i in range(start,cap+1)],cap<stop
```

</details>

```bash
python scripts/check.py 60-file-windows
python scripts/check.py 60-file-windows --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

造首尾行、重叠、长定义目标，同 token 比固定半径、合区间、AST 扩。报符号覆盖、重复行、陈旧引用拒；编辑前读当前版。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
