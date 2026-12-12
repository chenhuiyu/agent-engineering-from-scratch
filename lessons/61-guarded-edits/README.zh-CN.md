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

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

保护编辑先查预期基版本/旧文再改，防丢更新。文本合法/应用成功非行为正确。所有操作对不可变基验证再应用，测试候选；原子发布防部分改。

### 先预测，再看答案

**问题：** Agent读 x=1，别人改 x=2，提 x=1→3。应怎样？

<details><summary>完整参考解析</summary>

拒陈旧预期文本/hash；刷新理解并发改再产补丁。盲改丢他人更新。无操作/不匹配非成功；验精确出现及路径范围。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def edit(text,expected_sha,old,new):
    import hashlib
    if hashlib.sha256(text.encode()).hexdigest()!=expected_sha:
        raise ValueError("stale revision")
    first=text.find(old) if old else -1
    if first<0 or text.find(old,first+1)!=-1:
        raise ValueError("ambiguous or absent fragment")
    return text[:first]+new+text[first+len(old):]
```

</details>

```bash
python scripts/check.py 61-guarded-edits
python scripts/check.py 61-guarded-edits --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

临时库匹配/陈旧/歧义/重叠编辑；写前验、复制应用测试、版本检查原子发布。交错比较盲/保护，报拒/丢更新。OS Sandbox 独立于字符串路径。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
