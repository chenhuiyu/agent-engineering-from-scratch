# 审批绑定与防重放

[English](README.md) · [课程主页](../../README.zh-CN.md)

**L4 · 60–120 min**

## 1. 原理、数学与取舍

审批不是布尔值。将 actor、action、规范化参数、有效期与唯一 nonce 绑定，在模型之外执行。规范化序列化避免字段顺序歧义。本实验假设受信任服务端记录，内存 consumed set 不具备并发或持久授权保证。

图：敏感动作等待绑定的审批——批准只执行那个确切动作，拒绝即停止，过期即作废。

![审批绑定与防重放 — 图表](../../docs/diagrams/mermaid/29-approval.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Sensitive action"] --> B["Approval request"]
    B --> C["Human decides"]
    C -->|"approve"| D["Execute exact action"]
    C -->|"deny"| E["Blocked"]
    B --> F["Expired?"]
    F -->|"yes"| G["Void request"]
    D --> H["Audit record"]
```
</details>

## 2. 工程案例

批准订单 A 改为地址 X 不得授权订单 B、地址 Y、过期请求或二次使用。

图：accept() 仅在精确匹配且未过期时消耗 nonce；重放同一 nonce 返回 false。

![审批生命周期：批准一次，重放被拒](../../docs/diagrams/mermaid/29-approval-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
sequenceDiagram
    participant A as Agent
    participant H as Human
    participant S as Server record
    A->>S: request approval, actor, action, args, nonce, expiry
    S->>H: approval request
    H->>S: approve
    A->>S: accept(record, actor, action, args, now, used)
    S->>S: exact match and now before expiry?
    S->>S: consume nonce
    S-->>A: true, execute exact action
    A->>S: replay same nonce
    S-->>A: false, nonce already used
```
</details>

## 3. 动手实验与契约

实现 accept(record,actor,action,args,now,used)，精确匹配且 now<expires 时返回 True 并消费 nonce，否则 False。

先写正常、边界、失败测试，再实现练习；通过后比较参考答案。 [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 29-approval --exercise
```

## 4. 进阶研究作业

使用事务数据库唯一 nonce、可信身份和真实审批事件；加入 TOCTOU 和拒绝测试。

图：订单错、地址错、过期、nonce 已用或参数被改都会拒绝——只有精确匹配才执行。

![审批可能失败的每一种情况](../../docs/diagrams/mermaid/29-approval-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Approval check"] --> B["Wrong order or address?"]
    A --> C["Expired?"]
    A --> D["Nonce already used?"]
    A --> E["Args differ from record?"]
    B -->|yes| F["Deny"]
    C -->|yes| F
    D -->|yes| F
    E -->|yes| F
    B -->|no| G["Exact match, in time, unused"]
    C -->|no| G
    D -->|no| G
    E -->|no| G
    G --> H["Execute exactly once"]
```
</details>

## 5. 验收与阅读

交付：测试通过、一个新增反例、一份设计决策记录（假设、复杂度、失败模式、生产缺口及验证指标）。阅读一手资料并记录版本。

- https://cheatsheetseries.owasp.org/cheatsheets/AI_Agent_Security_Cheat_Sheet.html
