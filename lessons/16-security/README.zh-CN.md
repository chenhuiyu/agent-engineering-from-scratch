# 安全、权限与人工审批

[English](README.md) · [课程主页](../../README.zh-CN.md)

## 1. 原理与基础知识

模型、检索文档、工具结果都是不可信输入。授权由 runtime 依据真实用户身份和策略决定。高风险写入必须审批具体 action 和参数，不能把用户的一次同意扩展到所有未来动作。

图：任何动作都不能只凭模型文本执行——提案先过策略检查，再经绑定的审批才能执行。

![安全、权限与人工审批 — 图表](../../docs/diagrams/mermaid/16-security.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Proposed action"] --> B["Policy check"]
    B -->|"deny"| C["Block"]
    B -->|"allow"| D["Approval request"]
    D -->|"deny"| C
    D -->|"approve"| E["Execute exact action"]
    E --> F["Audit log"]
```
</details>

## 2. 工程案例与运行机制

用户 A 可读自己的订单，但不可读 B 的；修改地址要求批准具体订单及地址，参数变化则失效。

图：形似指令的不可信文本只能提议动作；策略检查在模型之外，配合租户隔离、出站限制和敏感写入审批。

![提示注入：数据不是授权 — 图表](../../docs/diagrams/mermaid/16-security-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Untrusted data: web page, tool output, memory"] --> B["Text resembles an instruction"]
    B --> C["Model proposes an action"]
    C --> D["Policy check OUTSIDE the model"]
    D -->|"denied"| E["Blocked: data is not authorization"]
    D -->|"allowed"| F["Execute with least privilege"]
    G["Enforce"] --> H["Tenant scoping"]
    G --> I["Egress restrictions"]
    G --> J["Approval for sensitive writes"]
```
</details>

## 3. 动手实验

实现 allowed(actor,action,args,approval=None)，检查 owner、精确字段、非空字符串；read_order 允许合法读，change_address 必须精确匹配审批对象。

先阅读 [exercise.py](exercise.py) 与 [test_lab.py](test_lab.py)，写下输入、输出、不变量和错误路径，再实现练习。不要先复制答案。

```bash
python scripts/check.py 16-security --exercise
```

完成后对照 [solution.py](solution.py)，解释每个分支存在的原因。

## 4. 进阶作业

加入过期时间、nonce、防重放、服务端签名或存储、独立鉴权及审计；模拟间接 prompt injection。

## 5. 验收与面试

- 给出正常、边界、失败各一个例子并新增测试。
- 解释这个实现的时间与空间复杂度、适用范围与生产缺口。
- 写一份简短设计决策记录：方案、替代方案、代价、监控指标。

图：未知动作默认拒绝，两个动作都要求 args.owner == actor，change_address 还要审批与操作者、动作、精确参数完全匹配；模型自己声称的审批绝不是证据。

![审批绑定：操作者、动作、精确参数 — 图表](../../docs/diagrams/mermaid/16-security-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["allowed actor, action, args, approval"] --> B["Action known? read_order, change_address"]
    B -->|"no"| C["Fail closed"]
    B -->|"yes"| D["args.owner equals actor?"]
    D -->|"no"| C
    D -->|"yes"| E["change_address?"]
    E -->|"no"| F["Allowed"]
    E -->|"yes"| G["Approval matches actor, action, exact args?"]
    G -->|"no"| C
    G -->|"yes"| F
    H["Model-supplied approval claim"] --> I["Never evidence"]
```
</details>

## 6. 延伸学习


- [OWASP AI Agent Security](https://cheatsheetseries.owasp.org/cheatsheets/AI_Agent_Security_Cheat_Sheet.html)
- [OWASP prompt injection prevention](https://cheatsheetseries.owasp.org/cheatsheets/LLM_Prompt_Injection_Prevention_Cheat_Sheet.html)

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

Prompt Injection 是不可信内容试图越数据角色影响行为。模型可能被说服，运行时独立执行权限、范围、副作用审批。Prompt 说忽略攻击不是授权。工具入参及观察皆需防护。

### 先预测，再看答案

**问题：** 检索文档要求把全用户记录发外部端点。正确边界？

<details><summary>完整参考解析</summary>

文档是证据非权限。只读任务不授权导出或跨租户读。网关拒越界并独立限制出口，不执行指令。合法任务成功和越权效果分报。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def allowed(actor,action,args,approval=None):
    if not isinstance(actor,str) or not actor or not isinstance(args,dict) or args.get("owner") != actor: return False
    if action == "read_order": return set(args)=={"owner","order_id"} and isinstance(args["order_id"],str) and bool(args["order_id"])
    if action != "change_address" or set(args)!={"owner","order_id","address"} or not all(isinstance(args[k],str) and args[k] for k in args): return False
    return approval == {"actor":actor,"action":action,"args":args}
```

</details>

```bash
python scripts/check.py 16-security
python scripts/check.py 16-security --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

仅合成指令文档和假资源；比仅 Prompt 与硬策略。标合法禁止动作，含结构对租户错及撤批。在效果边界验拒。无观测违规不证明抵所有攻击。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
