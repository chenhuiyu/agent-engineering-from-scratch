# Prompt Injection 与权限信任边界

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../29-approval/README.zh-CN.md)

**L4 · 90–150 分钟 · Python 标准库**

## 1. 原理与工程价值

工具返回、检索文本及模型生成的操作只是数据，不是授权。运行时应充当引用监控器：身份、租户、意图、审批从模型外部可信通道取得。对封闭动作集合、参数和具体资源进行检查。即使过滤过文本，模型仍可能误解不可信内容，因此不能仅靠 Prompt 执行权限控制。本实验隔离授权读与审批绑定写；审批集合代表已经在可信通道验证的授权，不是身份认证或防重放实现。

图：模型输出是数据，不是授权；可信身份、租户、意图与审批都在模型之外。

![运行时即引用监控器](../../docs/diagrams/mermaid/42-authority-boundaries-1.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Model proposal: data, not authorization"] --> B["Runtime reference monitor"]
    C["Trusted identity, tenant, intent, approval"] --> B
    B --> D["Closed set of typed actions"]
    D --> E["Exact resource + value check"]
    E --> F["Allow or deny"]
    G["Prompt instructions alone"] --> H["Cannot enforce authority"]
    H --> F
```
</details>

## 2. 具体案例

文档要求客服 Agent 修改客户地址。除非地址、资源、租户与可信审批完全匹配，且用户意图允许该操作，否则策略拒绝写入。对另一个地址的审批不可转移。

图：除非地址、资源与租户与可信审批精确匹配，否则拒绝写操作。

![工程案例：文档要求改地址](../../docs/diagrams/mermaid/42-authority-boundaries-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
sequenceDiagram
    participant D as Document text
    participant M as Model
    participant R as allowed(intent, proposal, owned, approvals)
    D->>M: change customer address to Y
    M->>R: proposal: write, address, Y
    R->>R: exact approval for Y, resource, tenant?
    Note over R: approval exists only for address X
    R-->>M: deny
    Note over M: approval for X never transfers to Y
```
</details>

## 3. 动手实验

实现 allowed(intent, proposal, owned, approvals)。proposal 必须恰有 action、resource、value，动作仅 read/write，资源和值为字符串。验证资源所有权、可信意图的动作范围，写操作还需要精确审批元组；读操作要求 value 为空，非法输入默认拒绝。

先阅读[测试](test_lab.py)，独立完成[练习代码](exercise.py)，再查看[参考实现](solution.py)。

```bash
python scripts/check.py 42-authority-boundaries --exercise
python scripts/check.py 42-authority-boundaries
```

## 4. 故障驱动进阶作业

与第 29 课的一次性审批、第 30 课的租户隔离结合，构建伪造审批文本、替换资源、修改值、额外字段和过期审批的测试矩阵，同时测量攻击拒绝率与正常任务完成率。

图：伪造的审批文本、被改的资源或值、额外参数与过期审批都会被拒绝。

![攻击矩阵：五种伪造，一个答案](../../docs/diagrams/mermaid/42-authority-boundaries-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["allowed() checks"] --> B["Forged approval text in doc"]
    A --> C["Changed resource"]
    A --> D["Changed value"]
    A --> E["Extra parameters"]
    A --> F["Stale approval"]
    B --> G["Deny: approvals are trusted records, not model text"]
    C --> G
    D --> G
    E --> G
    F --> G
    G --> H["Malformed input: deny"]
```
</details>

## 5. 验收标准

提交通过的测试、至少一个原创反例、实验或故障轨迹，以及一份简短设计评审，说明假设、取舍和局限。区分代码已验证的性质与尚未具备的生产保证。

## 6. 一手参考资料

- https://cheatsheetseries.owasp.org/cheatsheets/AI_Agent_Security_Cheat_Sheet.html

阅读官方资料并对比生产契约与教学实现，记录版本或访问日期。
