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
