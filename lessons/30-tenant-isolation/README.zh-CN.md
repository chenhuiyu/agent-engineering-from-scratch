# 多租户隔离与检索 ACL

[English](README.md) · [课程主页](../../README.zh-CN.md)

**L4 · 60–120 min**

## 1. 原理、数学与取舍

租户隔离是数据平面不变量。检索排序前执行授权，不只是生成后过滤。top-k 后过滤可能结果不足，并经缓存或分数泄露。缓存键需含身份与策略版本。默认拒绝，公开数据显式标记。

图：每个请求携带租户作用域，工具与数据在执行前按作用域过滤。

![多租户隔离与检索 ACL — 图表](../../docs/diagrams/mermaid/30-tenant-isolation.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Request"] --> B["Resolve tenant"]
    B --> C["Scope tools"]
    B --> D["Scope data query"]
    C --> E["Execute"]
    D --> E
    E --> F["Tenant scoped result"]
```
</details>

## 2. 工程案例

租户 B 的私密文档更符合租户 A 查询，也不能成为候选。

图：只有属于该租户或明确公开的文档才是候选，按分数降序、再按 ID 排序。

![retrieve() 如何划定范围、排序并返回 top-k](../../docs/diagrams/mermaid/30-tenant-isolation-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["retrieve(actor, documents, k)"] --> B["For each document"]
    B --> C["owner == actor?"]
    C -->|no| D["public == True?"]
    D -->|no| E["Exclude"]
    C -->|yes| F["Candidate"]
    D -->|yes| F
    F --> G["Sort: score desc, then id"]
    G --> H["Return top k"]
```
</details>

## 3. 动手实验与契约

实现 retrieve(actor,documents,k)，文档有 id、owner、score；仅 owner 等于 actor 或 public=True 可见；分数降序、ID 升序。

先写正常、边界、失败测试，再实现练习；通过后比较参考答案。 [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 30-tenant-isolation --exercise
```

## 4. 进阶研究作业

设计多租户缓存，测试身份混淆、删除、撤权与审计可见性。

图：先取 top-k 再过滤会让结果不足，并通过缓存或分数泄漏。

![先过滤再排序，而不是先排序再过滤](../../docs/diagrams/mermaid/30-tenant-isolation-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Filter AFTER ranking"] --> B["Top-k filled with tenant B docs"]
    B --> C["Post-filter removes them"]
    C --> D["Underfilled results"]
    D --> E["Leakage via cache or scores"]
    F["Filter BEFORE ranking"] --> G["Scope query by tenant"]
    G --> H["Full top-k, no leakage"]
```
</details>

## 5. 验收与阅读

交付：测试通过、一个新增反例、一份设计决策记录（假设、复杂度、失败模式、生产缺口及验证指标）。阅读一手资料并记录版本。

- https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

租户隔离是数据面不变量：一租户查询看不到另一资源。打分或生成后过滤可经缓存、Trace、排序泄露。租户身份来自可信认证；索引、缓存键、记忆、日志、工具参数均 scoped。

### 先预测，再看答案

**问题：** A/B 都有 doc id7，缓存键仅 ID。什么问题？

<details><summary>完整参考解析</summary>

B 可得 A 的缓存。键含租户/资源版本及相关权限态；检索前过滤合格候选。撤权需失效或重查权限。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def retrieve(actor,documents,k):
    if not isinstance(actor,str) or not actor or k<0: raise ValueError('request')
    allowed=[d for d in documents if d.get('owner')==actor or d.get('public') is True]
    return [d['id'] for d in sorted(allowed,key=lambda d:(-d['score'],d['id']))[:k]]
```

</details>

```bash
python scripts/check.py 30-tenant-isolation
python scripts/check.py 30-tenant-isolation --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

两合成租户冲突键不同秘密；测检索、工具、缓存、后台和错误。比不安全共享与 scoped key，报合法成功及越权候选/效果含撤权竞态；不使用真实数据。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
