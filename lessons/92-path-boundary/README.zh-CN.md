# 仓库路径边界与符号链接

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../42-authority-boundaries/README.zh-CN.md)

**L4 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学或工程契约

代码工具需授权规范路径而非字符串前缀。解析根目录与候选路径，逐路径组件检查包含关系。拒绝绝对路径及逃逸，包括符号链接逃逸。读取时校验并非完整沙箱：并发替换链接可造成 TOCTOU，文件权限仍重要。

![Repository path containment and symlinks](../../docs/diagrams/mermaid/92-path-boundary-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Trusted root"] -->
    B["Resolve candidate"] -->
    C["Containment check"] -->
    D["Authorized path"]
```
</details>

## 2. 手算或故障案例

根目录 /repo，src/a.py 通过；../secret 及指向外部的链接拒绝。

## 3. 动手实验

resolve_inside 返回规范 Path，拒绝绝对及根外路径；不打开文件。

阅读[测试](test_lab.py)，独立实现[练习](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 92-path-boundary --exercise
python scripts/check.py 92-path-boundary
```

## 4. 消融与研究作业

威胁建模文件系统竞态、硬链接、挂载与进程隔离，设计无任意执行的只读沙箱契约。

比较前固定数据/负载、种子、版本、评价协议与预算。记录全部失败与不确定性，不将离线模拟器冒充生产或真实模型结果。

## 5. 验收

通过测试，推导核心公式或不变量，补一个原创边界反例，说明时间/空间复杂度及生产局限。

## 6. 延伸阅读

- https://docs.python.org/3/library/pathlib.html#pathlib.Path.resolve

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

路径为组件非字符串前缀。解析符号链接比可信根祖先；词法包含不足。规范校验仍有检查使用竞态；真实沙箱需 OS 权限/挂载。

### 先预测，再看答案

**问题：** 根 /repo，候选 ../repo2/a 或 /repo/link 指外部，稳定 FS 稳健检查允？

<details><summary>完整参考解析</summary>

都不允，/repo2非后代，链接解析外部。读写独查；简单解析后还需抗竞态描述符或隔离。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def resolve_inside(root,relative):
    from pathlib import Path
    base=Path(root).resolve(strict=True);r=Path(relative)
    if r.is_absolute():raise PermissionError("absolute path")
    target=(base/r).resolve()
    if not target.is_relative_to(base):raise PermissionError("outside root")
    return target
```

</details>

```bash
python scripts/check.py 92-path-boundary
python scripts/check.py 92-path-boundary --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

临时目录测兄弟相对链接缺文件，比前缀与规范祖先。仅受控样例模拟检查使用竞态；定义可信根读写政策平台限及 OS 沙箱。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
