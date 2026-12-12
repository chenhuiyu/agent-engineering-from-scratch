# Python AST 与代码符号索引

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../05-tool-calling/README.zh-CN.md)

**L3 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学

词法代码检索可能错过改名符号或把注释当定义。Python AST 提供含源码范围的结构节点。符号索引缩小到函数和类定义，嵌套函数需要限定名，语法错误需显式处理。解析不执行源码，静态 AST 无法解析动态导入或运行时分派。

![Python AST symbol indexing](../../docs/diagrams/mermaid/59-ast-index-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Source text"] -->
    B["Parse AST"] -->
    C["Walk lexical scope"] -->
    D["Qualified symbols"]
```
</details>

## 2. 手算案例

类 A 及方法 run 产生 A 和 A.run；run 内 helper 为 A.run.helper。

## 3. 动手实验

实现返回限定名与行范围的索引，含 async def；语法错误向上传播。

先阅读[测试](test_lab.py)，独立完成[练习代码](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 59-ast-index --exercise
python scripts/check.py 59-ast-index
```

## 4. 消融与进阶研究

索引固定版本公开仓库；与正则搜索比较符号命中率及检索行数，不执行不可信源码。

固定种子、输入及预算，先定义基线和成功指标；记录失败样本与所有版本。明确教学组件与真实生产系统或完整论文复现的差别。

## 5. 验收

通过测试、补充一个边界反例、提交手算推导及可复现实验报告。解释时间/空间复杂度、假设与生产缺口。

## 6. 一手阅读

- https://docs.python.org/3/library/ast.html
