# 记忆血缘、删除传播与派生产物

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../25-memory-versioning/README.zh-CN.md)

**L3 · 90–150 分钟 · Python 标准库**

## 1. 原理与工程价值

同一记忆可能存在于原始消息、提取事实、摘要、检索索引及缓存 Prompt 中。仅删除一行并不能清除派生产物。将派生关系表示为从源到依赖项的有向图，对删除目标计算传递闭包，时间复杂度 O(V+E)。共享摘要可能需要用保留的源重新生成，而非整份永久删除。生产环境还需访问校验、保留策略、墓碑记录、缓存失效、备份过期及审计证据。本实验计算影响集合，不执行物理删除，也不保证法律合规。

图：派生是从来源到依赖的有向图；删除目标的传递闭包即影响集，时间为 O(V+E)。

![派生图与传递影响集](../../docs/diagrams/mermaid/43-memory-lineage-1.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Sources"] --> B["Derived artifacts"]
    B --> C["Derivation DAG"]
    C --> D["affected(edges, targets)"]
    D --> E["Transitive closure"]
    E --> F["Impact set in O(V+E)"]
    F --> G["Delete target + all dependents"]
```
</details>

## 2. 具体案例

message1 派生 fact1 和 summary1，fact1 派生 vector1，summary1 和 vector1 共同派生 cached_context。删除 message1 影响全部五个节点，独立 message2 不受影响。

图：message1 派生出 fact1、summary1、vector1 与 cached_context；无关的 message2 不受影响。

![工程案例：删除 message1 影响五个节点](../../docs/diagrams/mermaid/43-memory-lineage-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["message1"] --> B["fact1"]
    A --> C["summary1"]
    B --> D["vector1"]
    C --> E["cached_context"]
    D --> E
    F["Delete message1"] --> G["Affects: message1, fact1, summary1, vector1, cached_context"]
    H["message2"] --> I["Unrelated: survives"]
```
</details>

## 3. 动手实验

实现 affected(edges, targets)，边为 (源, 依赖项) 元组。结果包含目标本身，正确处理多父节点、重复边和环，返回集合。

先阅读[测试](test_lab.py)，独立完成[练习代码](exercise.py)，再查看[参考实现](solution.py)。

```bash
python scripts/check.py 43-memory-lineage --exercise
python scripts/check.py 43-memory-lineage
```

## 4. 故障驱动进阶作业

实现区分独占派生数据与混合来源摘要的再生成计划。模拟陈旧副本和乱序删除事件；设计覆盖全部在线索引的验证查询，明确备份到期不等于立即清除。

图：混合多来源的摘要须从保留的来源重新生成；备份过期不等于立即抹除。

![共享摘要：重新生成，而不是一概抹除](../../docs/diagrams/mermaid/43-memory-lineage-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Shared summary mixes sources"] --> B["Blanket erasure destroys retained data"]
    B --> C["Regenerate from retained sources"]
    C --> D["Exclusive derived data: erase"]
    D --> E["Mixed summaries: rebuild, not just delete"]
    F["Backups and caches"] --> G["Expiration is not immediate erasure"]
    G --> E
```
</details>

## 5. 验收标准

提交通过的测试、至少一个原创反例、实验或故障轨迹，以及一份简短设计评审，说明假设、取舍和局限。区分代码已验证的性质与尚未具备的生产保证。

## 6. 一手参考资料

- https://www.w3.org/TR/prov-dm/

阅读官方资料并对比生产契约与教学实现，记录版本或访问日期。
