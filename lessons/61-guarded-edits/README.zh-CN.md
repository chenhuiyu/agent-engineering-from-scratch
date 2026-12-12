# 受保护代码编辑与乐观并发

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../60-file-windows/README.zh-CN.md)

**L4 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学

Coding Agent 可能基于陈旧文件生成编辑。将编辑绑定观察到的 SHA-256，并要求旧片段唯一匹配；拒绝陈旧版本或歧义匹配而非覆盖他人修改。本实验仅为内存编辑提案，实际写文件仍需原子替换、路径校验与并发控制。

![Guarded edits and optimistic concurrency](../../docs/diagrams/mermaid/61-guarded-edits-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Observed revision"] -->
    B["Verify SHA"] -->
    C["Unique match"] -->
    D["Return proposed edit"]
```
</details>

## 2. 手算案例

若哈希来自 x=1，但当前内容变成 x=2，即使另有匹配片段也必须失败。

## 3. 动手实验

实现绑定版本且非空旧片段唯一的编辑。

先阅读[测试](test_lab.py)，独立完成[练习代码](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 61-guarded-edits --exercise
python scripts/check.py 61-guarded-edits
```

## 4. 消融与进阶研究

设计带基础版本与冲突编辑的三路合并，冲突要求显式审批而非静默覆盖。

固定种子、输入及预算，先定义基线和成功指标；记录失败样本与所有版本。明确教学组件与真实生产系统或完整论文复现的差别。

## 5. 验收

通过测试、补充一个边界反例、提交手算推导及可复现实验报告。解释时间/空间复杂度、假设与生产缺口。

## 6. 一手阅读

- https://arxiv.org/abs/2405.15793
