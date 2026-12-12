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

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

人工审批是范围授权非通用权限。绑定审批者、身份、工具、规范参数、资源、过期及操作 ID。一次性凭证需执行时原子消费防重放。审批不绕其他策略，不授权改参。

### 先预测，再看答案

**问题：** 用户批准向 X 转10，模型改20，原凭证能用吗？

<details><summary>完整参考解析</summary>

否。规范参数摘要变，需新审批。消费后重复应拒或映射原幂等回执，非新效果。过期用可信时钟。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
import math
def accept(record,actor,action,args,now,used):
    if not isinstance(record,dict) or not actor or not action or not isinstance(args,dict): return False
    nonce=record.get('nonce'); expires=record.get('expires')
    if not isinstance(nonce,str) or not nonce or nonce in used or not isinstance(expires,(int,float)) or not math.isfinite(expires) or not math.isfinite(now) or now>=expires: return False
    if (record.get('actor'),record.get('action'),record.get('args'))!=(actor,action,args): return False
    used.add(nonce); return True
```

</details>

```bash
python scripts/check.py 29-approval
python scripts/check.py 29-approval --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

造假审批逐一改 actor/资源/参数/过期/操作。比未绑定与精确绑定，只合法效果。并发消费用事务，取消和未知外部结果独立建模。记审批引用非敏感凭证。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
