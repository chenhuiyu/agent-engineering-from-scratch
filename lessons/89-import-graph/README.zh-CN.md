# 静态 Import 依赖抽取

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../59-ast-index/README.zh-CN.md)

**L3 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学或工程契约

Coding Agent 需要仓库级依赖上下文。Python AST 不执行源码即可暴露 import 与 from-import。教学提取器记录语法模块名，包括相对导入前导点；包解析、动态导入、条件导入及 namespace package 是独立问题。

![Static import dependency extraction](../../docs/diagrams/mermaid/89-import-graph-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Parse source"] -->
    B["Walk import nodes"] -->
    C["Preserve relative levels"] -->
    D["Dependency names"]
```
</details>

## 2. 手算或故障案例

import a.b, c；from .utils import f；from .. import x 得 {'a.b','c','.utils','..'}。

## 3. 动手实验

imports(source) 返回语法模块名集合，传播 SyntaxError。

阅读[测试](test_lab.py)，独立实现[练习](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 89-import-graph --exercise
python scripts/check.py 89-import-graph
```

## 4. 消融与研究作业

对包树解析相对名，比较静态导入边与运行轨迹，记录误报。

比较前固定数据/负载、种子、版本、评价协议与预算。记录全部失败与不确定性，不将离线模拟器冒充生产或真实模型结果。

## 5. 验收

通过测试，推导核心公式或不变量，补一个原创边界反例，说明时间/空间复杂度及生产局限。

## 6. 延伸阅读

- https://docs.python.org/3/library/ast.html

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

静态 Import Graph 映源模块潜依赖。解析导入语法、包身份及相对层；from 可子模块/属性。动态导入运行替换静态不可全解，显式未解析。

### 先预测，再看答案

**问题：** pkg.sub.mod 中 from ..util import x 指？动态 variable 可仅语法解析？

<details><summary>完整参考解析</summary>

常规布局 pkg.util.x，x 可属性；动态变量一般不能静态定，标未知；不按工作目录推。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def imports(source):
    import ast
    out=set()
    for n in ast.walk(ast.parse(source)):
        if isinstance(n,ast.Import):out.update(a.name for a in n.names)
        elif isinstance(n,ast.ImportFrom):out.add("."*n.level+(n.module or ""))
    return out
```

</details>

```bash
python scripts/check.py 89-import-graph
python scripts/check.py 89-import-graph --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

样例包相对、init、TYPE_CHECKING、环动态；比语法/解析图与标注；仅可信样例运行对照。报未解析假边、增量成本包歧义。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
