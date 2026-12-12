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
