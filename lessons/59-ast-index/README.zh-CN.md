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

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

AST 表解析结构非字符匹配，可按限定名及源 Span 索引 Python 函数类导入。AST 是语法非完整语义解析；动态定义、生成代码、运行导入仍不确定。

### 先预测，再看答案

**问题：** 文件 A.f/B.f 都叫 f，为何仅名字索引歧义？

<details><summary>完整参考解析</summary>

同非限定名；用 module/class/function 路径加文件行 Span。Scope 栈跟踪嵌套。语法错显式，非无符号；运行替换可改绑定。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def symbols(source):
    import ast
    out=[]
    class Visitor(ast.NodeVisitor):
        def __init__(self):self.scope=[]
        def scoped(self,node):
            self.scope.append(node.name)
            out.append((".".join(self.scope),node.lineno,node.end_lineno))
            self.generic_visit(node)
            self.scope.pop()
        visit_ClassDef=scoped
        visit_FunctionDef=scoped
        visit_AsyncFunctionDef=scoped
    Visitor().visit(ast.parse(source))
    return out
```

</details>

```bash
python scripts/check.py 59-ast-index
python scripts/check.py 59-ast-index --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

样例包嵌套/async/重名/语法错，比 regex/AST 对标注精召，记解析错。按内容哈希缓存，增量文件及导入依赖。不执行不可信代码建索引。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
