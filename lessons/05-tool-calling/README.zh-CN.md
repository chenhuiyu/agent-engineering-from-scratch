# Tool Calling 与工具契约

[English](README.md) · [课程主页](../../README.zh-CN.md)


## 从零开始：模型是怎样“使用工具”的？

假设你在做一个网店助手。顾客问：“蓝色 T 恤还有货吗？”如果你只把问题发给一个语言模型，它可能回答得很流畅，但模型训练时学到的知识无法告诉它当前库存。库存每天都会变，而且库存数据库是你的系统，不是模型的一部分。正确的设计不是让模型猜一个数字，而是让模型选择一个能够查询库存的函数。

先区分三个容易混淆的词。**模型（Model）** 接收文本等输入，生成回答或动作建议。**工具（Tool）** 是有明确输入和输出的普通程序，例如一个 Python 函数或 API。**运行时（Runtime）** 是你的应用程序，它把模型输出解析为请求，决定是否允许执行，再把真实结果交回模型。模型并没有因为认识了一个函数名就获得了数据库权限；函数名本身只是字符串。

### 1. 一个最小的工具契约

先不使用任何 LLM SDK。下面这个字典就可以表达一次提议：

```python
proposal = {
    "name": "lookup_stock",
    "args": {"sku": "A1"}
}
```

字典包含两部分：name 表示要调用哪个工具，args 表示调用参数。SKU 是商品库存单位的标识，例如 A1 可以代表蓝色 T 恤 M 码，而不是商品数量。工具定义通常还包含描述、参数类型和返回结果的约定。描述帮助模型选择工具；参数 Schema 帮助程序识别合法输入；返回契约让调用方能够区分成功与失败。

| 层次 | 例子 | 谁负责 |
|---|---|---|
| 工具描述 | 查询商品的当前库存 | 工程师编写，模型阅读 |
| 参数结构 | sku 必须为非空字符串 | 可信校验器 |
| 资源权限 | 只允许读取当前店铺 | 独立授权逻辑 |
| 实际执行 | 查询库存数据库 | 受控工具函数 |
| 返回结果 | ok=true, stock=7 | 工具与结果校验器 |

一个合法的 JSON 对象不代表它描述的操作合理。假设模型给出 {"sku":"A1","admin":true}，多余字段不应该被悄悄接受。再假设 SKU=B1 属于另一个商家，即使参数类型完全正确，也不能读取。结构校验回答的是“请求长得对不对”，授权回答的是“这个人能不能做这件事”，而业务校验回答的是“这件事在当前状态下合不合理”。

![模型提议、校验、授权与执行的彩色流程](../../docs/diagrams/textbook/05-authority.zh-CN.svg)

**图 5.1.** 统一语义配色的机制示意；详见相应教材中的完整图注。

沿着图中的箭头读：紫色是模型建议，蓝色是应用程序检查，橙色是权限决策，绿色是成功执行，红色是拒绝。任何红色出口都不能执行受保护操作。基础实验中的库存字典只是单租户假数据，不具备完整生产授权；图展示的是目标架构，而不是声称原始 lab 已实现所有检查。

### 2. 一次工具调用完整发生了什么？

设 catalog={"A1":7,"B2":0}。模型选择 lookup_stock，提供 sku=A1。程序先检查名字是否注册，再检查 args 是否为字典，且键集合恰好是 sku。最后才访问 catalog。返回 {"ok":true,"stock":7}。模型收到结果后可以把 7 组织成自然语言。若 B2 的库存为 0，也应该返回成功和 0，因为“存在但无库存”不等于“商品不存在”。

| 输入 | 正确结果 | 为什么 |
|---|---|---|
| lookup_stock / A1 | ok=true, stock=7 | 合法查询 |
| lookup_stock / B2 | ok=true, stock=0 | 零库存仍是有效记录 |
| lookup_stock / X | not_found | 未找到商品 |
| lookup_stock / sku=42 | invalid_args | 参数类型不符 |
| delete_product / A1 | unknown_tool | 不在工具白名单 |

这张表同时说明为什么不能写 if catalog.get(sku): 作为存在性检查：0 在 Python 中会被当作 False。应该检查键是否存在，再读取对应值。

### 3. 逐行阅读参考实现

```python
def dispatch(name, args, catalog):
    if name != "lookup_stock":
        return {"ok": False, "error": "unknown_tool"}
    if (not isinstance(args, dict)
        or set(args) != {"sku"}
        or not isinstance(args["sku"], str)
        or not args["sku"]):
        return {"ok": False, "error": "invalid_args"}
    if args["sku"] not in catalog:
        return {"ok": False, "error": "not_found"}
    return {"ok": True, "stock": catalog[args["sku"]]}
```

第一条 if 是最简单的白名单。生产可用 name→handler 的固定注册表替代，但不应把模型文本交给 eval。第二条 if 使用 Python 的短路求值：如果 args 不是字典，第一个条件为真，后面的表达式不会执行；若没有 sku，键集合检查就会失败，不会访问缺失键。set(args) 比较的是字典键集合，不关心顺序。第三条 if 区分不存在和零库存。最后一行才访问商品数据。

对于固定大小的参数和普通哈希字典，查找平均 O(1)，但对任意大小输入，构造 set(args) 是 O(m) 时间和空间；远程数据库/API 的延迟不是这个复杂度能描述的。输入字节数应在 JSON 解码前限制。空格字符串在原 lab 中仍是非空字符串，真实 SKU 应由业务格式校验器决定是否允许，这也是一个有意保留的生产缺口。

### 4. 为什么授权必须在模型外？

把一个请求记为 a，可信用户身份记为 u，资源记为 r。S(a) 表示结构合法，P(u,a,r) 表示允许访问。安全执行的必要条件是 S(a) 且 P(u,a,r)。如果把 P 的结果交给模型自己决定，就等于让请求者给自己发通行证。身份应由应用登录会话或服务凭证得到，而不是从 args["user_id"] 读取。

工具描述也应写清副作用：读库存和修改库存不是同一类动作。读取可在正确权限范围内直接执行；修改通常还需业务约束、明确批准、操作标识及审计。网络超时也不一定表示修改没发生，必须考虑重试重复效果。下一章会把工具放进 Agent Loop，之后第 13、29、30 课继续解决恢复、审批和租户隔离。

### 5. 设计一个可扩展的工具注册表

与其把所有逻辑塞进一个大 if，可以给每个工具一个元数据对象：handler、所需权限、是否修改状态、超时上限、输入输出契约。分发器先找元数据，再校验参数和权限，最后执行 handler。统一错误码让模型能判断是重写参数、询问用户，还是停止。不要把内部堆栈、密钥或其他租户的信息直接交回模型。

假设业务增长到 50 个工具，单纯把全部工具定义放进每次请求会占用上下文；按任务筛选工具可以减小输入，但不能因此把工具筛选误当权限检查。即使模型看不到某个工具，也需要分发器对非法工具名独立拒绝。工具返回的文档同样可能带有指令性文字，应作为数据处理，而非新的系统策略。

## 习题与完整解析

先尝试自己写，再展开答案。开放题给出参考方案，不声称唯一正确。

### Q1 · 基础：结果为何是成功？

catalog={"A1":0}，调用 lookup_stock，sku=A1。返回什么？为什么不能用 if catalog.get("A1") 判断商品存在？

<details><summary>参考答案与推导</summary>

返回 {"ok": True, "stock": 0}。字典中存在 A1，库存值恰好为零；get 返回 0，布尔判断为 False，会将有效记录误判为不存在。正确做法是 "A1" in catalog 后再取值。测试应同时覆盖零库存和不存在的 SKU。

</details>

### Q2 · 基础：短路求值

如果 args={} 或 args=None，第二条 if 会不会访问 args["sku"] 而抛异常？

<details><summary>参考答案与推导</summary>

不会。None 使 not isinstance 为真，后续 or 被短路；空字典通过类型检查，但 set(args) 与 {"sku"} 不同，第二项为真，后续索引不执行。把三个条件错误地改为 and 会破坏这个保护顺序。

</details>

### Q3 · 编程：完成原始实验

实现 dispatch，并添加零库存、空字符串和多余字段测试。

<details><summary>完整参考实现与测试</summary>

上面的第 3 节给出了完整实现，仓库的 [solution.py](solution.py) 与之等价。以下断言可直接在包含 dispatch 的 Python 文件中运行：

```python
catalog = {"A1": 0}
assert dispatch("lookup_stock", {"sku": "A1"}, catalog) == {
    "ok": True, "stock": 0}
assert dispatch("lookup_stock", {"sku": ""}, catalog)["error"] == "invalid_args"
assert dispatch("lookup_stock", {"sku": "A1", "admin": True}, catalog)["error"] == "invalid_args"
assert dispatch("lookup_stock", {"sku": "missing"}, catalog)["error"] == "not_found"
```

这些断言分别保护存在性、非空输入、精确参数集合和未知记录四项契约。运行原 lab 测试见下方原始练习。

</details>

### Q4 · 进阶：加入只读订单工具与权限

设计一个只读订单工具，拒绝跨租户访问；解释 Schema-only 基线为什么会失败。

<details><summary>参考设计与可执行答案</summary>

阅读 [research.py](research.py) 的 dispatch 和 experiment。它包含两种分发方式，schema_only 仅检查参数，scoped 额外检查可信 actor 与记录 owner。例子中 A 可以读 A1 而不能读 B1；两次请求都合法但后一条未授权。统一返回 denied 可避免明显区分“不存在”和“无权限”。运行研究程序会输出各样例的状态和越权读取次数。进一步设计时将 tool metadata 绑定 read_order 权限，给请求设置统一 deadline、限制返回条数，读请求的瞬态网络错误可有限重试；权限失败不能重试。真实写操作则需另外实现参数绑定审批及幂等协议。

</details>

### Q5 · 专家：如何证明工具网关安全？

设计一个小规模评估，对比只依赖 Prompt 的限制、Schema 检查与独立授权。

<details><summary>参考实验和设计决策</summary>

固定十条允许请求和十条跨租户请求，让三个方案处理完全相同的合成订单。指标分开计算：正常成功率=成功合法请求/合法请求数，越权率=未授权读取或修改次数/越权请求数。不要用平均成功率把越权掩盖。目标是合法请求可成功，同时越权效果为零；若拒绝全部请求，安全指标可能通过但有用性为零。加入伪造身份、修改参数、未知工具及重复操作 ID。先将数据留在内存假服务，不能对真实商家执行。设计决策：选择独立可信授权而非只依赖 Prompt；代价是身份映射与策略维护，监控 denied 数量、合法请求失败及未知结果。原 lab 无法证明真实系统隔离，需要并发、撤权缓存和审计集成测试。

</details>

## 原始实验与原图（补充参考）

### 1. 原理与基础知识

工具由名称、描述、输入 Schema、输出契约组成。模型仅提出调用，受信任的 runtime 校验和执行。使用注册表白名单，而不是 eval 或动态执行任意代码。读取与写入应有不同权限。

图：模型只提出调用，注册表与分发器决定实际执行什么，观察结果再反馈给模型。

![Tool Calling 与工具契约 — 图表](../../docs/diagrams/localized/05-tool-calling.zh-CN.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Model"] --> B["Propose tool call"]
    B --> C["Registry lookup"]
    C -->|"unknown tool"| D["Return error"]
    C -->|"known tool"| E["Validate arguments"]
    E --> F["Dispatcher executes"]
    F --> G["Observation"]
    G --> A
```
</details>

### 2. 工程案例与运行机制

库存查询只接受 sku；未知工具、非法参数、找不到商品分别返回稳定错误码，避免暴露底层异常。

图：模型只提议调用 lookup_stock 并给出 sku；分发器在注册表里查名、校验参数、执行，并把观测结果返回。

![dispatch：模型提议，注册表说了算 — 图表](../../docs/diagrams/localized/05-tool-calling-2.zh-CN.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
sequenceDiagram
    participant M as Model
    participant D as Dispatcher
    participant R as Registry
    participant T as lookup_stock
    M->>D: propose lookup_stock sku ABC
    D->>R: lookup name
    R-->>D: trusted function
    D->>T: execute with validated args
    T-->>D: stock count
    D-->>M: observation
```
</details>

### 3. 动手实验

实现 dispatch(name,args,catalog)，支持 lookup_stock；args 仅包含非空字符串 sku；返回 ok/stock 或 ok/error，错误为 unknown_tool、invalid_args、not_found。

先阅读 [exercise.py](exercise.py) 与 [test_lab.py](test_lab.py)，写下输入、输出、不变量和错误路径，再实现练习。不要先复制答案。

```bash
python scripts/check.py 05-tool-calling --exercise
```

完成后对照 [solution.py](solution.py)，解释每个分支存在的原因。

### 4. 进阶作业

加入只读订单工具；为每个工具定义权限、超时、幂等语义、可重试错误与返回大小限制。

### 5. 验收与面试

- 给出正常、边界、失败各一个例子并新增测试。
- 解释这个实现的时间与空间复杂度、适用范围与生产缺口。
- 写一份简短设计决策记录：方案、替代方案、代价、监控指标。

图：即使模型要求，未注册的变更操作也不可能执行；只读工具直接执行，变更工具需要认证和审批。

![只读工具 vs 变更工具 — 图表](../../docs/diagrams/localized/05-tool-calling-3.zh-CN.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Model requests a tool"] --> B["In registry?"]
    B -->|"no"| C["unknown_tool error"]
    B -->|"yes"| D["Read-only or mutating?"]
    D -->|"read-only"| E["Execute: lookup_stock"]
    D -->|"mutating"| F["Needs auth and approval"]
    F -->|"not registered"| C
    G["Stretch rule"] --> H["Unregistered mutation is impossible"]
    H --> I["Even if the model asks for it"]
```
</details>

### 6. 延伸学习


- [Writing effective tools](https://www.anthropic.com/research/writing-tools-for-agents)
- [OpenAI building agents](https://developers.openai.com/tracks/building-agents)

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

工具描述辅助模型选择，Schema 校验结构，可信策略判权限。运行时仅分发注册函数，不把生成的名字当任意代码。区分缺失与零值；业务限制和读写范围独立于参数有效性。

### 先预测，再看答案

**问题：** 身份 A 提议合法结构的 read B1，但订单属于 B。应执行吗？

<details><summary>完整参考解析</summary>

不应。结构合法必要非充分；受保护读需可信身份与资源授权，稳定拒绝且不泄露细节。合成 Schema-only 基线可展示问题，不接真实数据。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def dispatch(name, args, catalog):
    if name != "lookup_stock": return {"ok": False, "error": "unknown_tool"}
    if not isinstance(args, dict) or set(args) != {"sku"} or not isinstance(args["sku"], str) or not args["sku"]:
        return {"ok": False, "error": "invalid_args"}
    if args["sku"] not in catalog: return {"ok": False, "error": "not_found"}
    return {"ok": True, "stock": catalog[args["sku"]]}
```

</details>

```bash
python scripts/check.py 05-tool-calling
python scripts/check.py 05-tool-calling --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

同允许/禁止样例比较仅结构与带权限分发；含额外键、伪造身份、未知工具、零库存。合法成功和越权副作用分报，不用总准确掩盖安全错误。写需独立参数绑定审批和幂等。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
