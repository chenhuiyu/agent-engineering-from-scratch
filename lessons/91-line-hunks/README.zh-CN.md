# 精确行 Hunk 补丁应用

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../61-guarded-edits/README.zh-CN.md)

**L4 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学或工程契约

补丁 Hunk 绑定原始行范围及预期旧行。构造输出前对原文件验证所有 Hunk，拒绝重叠和陈旧上下文。降序应用可避免偏移，但验证必须基于原始坐标。本实验是内存结构化 Hunk，不是完整 unified diff 解析器。

![Exact line-hunk patch application](../../docs/diagrams/mermaid/91-line-hunks-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Original lines"] -->
    B["Validate all hunks"] -->
    C["Apply in reverse order"] -->
    D["New content"]
```
</details>

## 2. 手算或故障案例

['a','b','c'] 中第 2 行 ['b']→['B','B2']、第 3 行 ['c']→[]，得 ['a','B','B2']。

## 3. 动手实验

apply：每项 (零基起点,旧行,新行)，旧行非空，不允许重叠，返回新列表。

阅读[测试](test_lab.py)，独立实现[练习](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 91-line-hunks --exercise
python scripts/check.py 91-line-hunks
```

## 4. 消融与研究作业

加入带显式锚点的仅插入 Hunk，比较精确匹配与模糊补丁恢复，拒绝歧义。

比较前固定数据/负载、种子、版本、评价协议与预算。记录全部失败与不确定性，不将离线模拟器冒充生产或真实模型结果。

## 5. 验收

通过测试，推导核心公式或不变量，补一个原创边界反例，说明时间/空间复杂度及生产局限。

## 6. 延伸阅读

- https://git-scm.com/docs/git-apply

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

Hunk 引原范围/预期旧行。对不可变基验，拒重叠歧义重定位，再降序或单遍重构防后坐标移。合法补丁仍需语义测试。

### 先预测，再看答案

**问题：** 原[a,b,c,d]，b→[B1,B2]，d→D，为何降序？

<details><summary>完整参考解析</summary>

不修偏移升序使 d 后移，第二改到 c；降序先 d 后 b 得[a,B1,B2,c,D]。全旧 Span 写前验，重叠拒。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def apply(lines,hunks):
    lines=list(lines);ordered=sorted(hunks,key=lambda h:h[0]);end=0
    for start,old,new in ordered:
        if type(start) is not int or start<end or not old or start+len(old)>len(lines) or lines[start:start+len(old)]!=list(old):
            raise ValueError("stale or overlapping hunk")
        end=start+len(old)
    result=lines[:]
    for start,old,new in reversed(ordered):result[start:start+len(old)]=new
    return result
```

</details>

```bash
python scripts/check.py 91-line-hunks
python scripts/check.py 91-line-hunks --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

生成非重叠随机 Hunk 比降序/单遍，含删/相邻/空插；测陈旧歧义。比盲/保护丢更新，测试及基版本校验后发布。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
