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
