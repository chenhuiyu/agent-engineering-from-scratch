# 模块解析与静态依赖局限

[English](DEEP_DIVE.md) · [主讲义](README.zh-CN.md) · [课程首页](../../README.zh-CN.md)

**进阶研读 · 建议 2–4 小时**

## 1. 第一性原理与复杂度

AST Import 得语法依赖候选；相对层级依包身份非工作目录，from package import name 可属性或子模块。静态见条件/类型检查导入但不能解析任意动态导入。依赖图需稳定文件模块映射和内外依赖分类。

## 2. 手算与反例

pkg.sub.mod 内 from ..util import x 通常指 pkg.util；importlib.import_module(variable) 仅语法不可知，标未知不编目标。

## 3. 分层实验与研究

合成包含 __init__、相对、TYPE_CHECKING、动态；比较语法/解析图，测歧义环；仅可信样例运行轨迹作对照，报未解析/假边及增量成本。

先完成原始 [练习](exercise.py)，使用 `python scripts/check.py 89-import-graph --exercise` 验收；再独立完成本节扩展，比较 [参考实现](solution.py)。记录数据、版本、种子、基线、变量及逐样例结果。

## 4. 设计评审与验收

先不看代码推导上述机制及例子，解释哪个假设被反例破坏；提交至少一个新增失败测试、扩展实现与实验结果。写明何时不使用本机制、时间空间成本、生产缺口与故障恢复方案。模拟结果不代表生产实测。
