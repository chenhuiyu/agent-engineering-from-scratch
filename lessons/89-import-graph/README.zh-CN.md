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
