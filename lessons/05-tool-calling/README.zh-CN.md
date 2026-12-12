# Tool Calling 与工具契约

[English](README.md) · [课程主页](../../README.zh-CN.md)

## 1. 原理与基础知识

工具由名称、描述、输入 Schema、输出契约组成。模型仅提出调用，受信任的 runtime 校验和执行。使用注册表白名单，而不是 eval 或动态执行任意代码。读取与写入应有不同权限。

图：模型只提出调用，注册表与分发器决定实际执行什么，观察结果再反馈给模型。

![Tool Calling 与工具契约 — 图表](../../docs/diagrams/mermaid/05-tool-calling.svg)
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

## 2. 工程案例与运行机制

库存查询只接受 sku；未知工具、非法参数、找不到商品分别返回稳定错误码，避免暴露底层异常。

图：模型只提议调用 lookup_stock 并给出 sku；分发器在注册表里查名、校验参数、执行，并把观测结果返回。

![dispatch：模型提议，注册表说了算 — 图表](../../docs/diagrams/mermaid/05-tool-calling-2.svg)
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

## 3. 动手实验

实现 dispatch(name,args,catalog)，支持 lookup_stock；args 仅包含非空字符串 sku；返回 ok/stock 或 ok/error，错误为 unknown_tool、invalid_args、not_found。

先阅读 [exercise.py](exercise.py) 与 [test_lab.py](test_lab.py)，写下输入、输出、不变量和错误路径，再实现练习。不要先复制答案。

```bash
python scripts/check.py 05-tool-calling --exercise
```

完成后对照 [solution.py](solution.py)，解释每个分支存在的原因。

## 4. 进阶作业

加入只读订单工具；为每个工具定义权限、超时、幂等语义、可重试错误与返回大小限制。

## 5. 验收与面试

- 给出正常、边界、失败各一个例子并新增测试。
- 解释这个实现的时间与空间复杂度、适用范围与生产缺口。
- 写一份简短设计决策记录：方案、替代方案、代价、监控指标。

图：即使模型要求，未注册的变更操作也不可能执行；只读工具直接执行，变更工具需要认证和审批。

![只读工具 vs 变更工具 — 图表](../../docs/diagrams/mermaid/05-tool-calling-3.svg)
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

## 6. 延伸学习


- [Writing effective tools](https://www.anthropic.com/research/writing-tools-for-agents)
- [OpenAI building agents](https://developers.openai.com/tracks/building-agents)
