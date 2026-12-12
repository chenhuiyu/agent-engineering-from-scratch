# MCP 与 JSON-RPC 基础

[English](README.md) · [课程主页](../../README.zh-CN.md)

## 1. 原理与基础知识

MCP 将模型应用与外部能力连接；JSON-RPC 是消息层，包含请求 ID、method、params、result/error。协议还包含初始化、能力协商、传输与授权，不能把 JSON-RPC 消息构造器当作完整 MCP 客户端。

图：宿主通过 JSON-RPC 与服务器通信——请求带 ID，响应按 ID 匹配，发现的工具不等于可信。

![MCP 与 JSON-RPC 基础 — 图表](../../docs/diagrams/mermaid/11-mcp.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
sequenceDiagram
    participant H as Host
    participant S as MCP Server
    participant T as Tool
    H->>S: initialize
    S-->>H: capabilities
    H->>S: tools/list
    S-->>H: tool list
    H->>S: tools/call id 42
    S->>T: execute
    T-->>S: result
    S-->>H: result id 42
```
</details>

## 2. 工程案例与运行机制

构造工具列表请求；检查响应协议版本、ID 及 result。错误响应或不匹配 ID 拒绝。

图：2.0 请求带 id、method 和可选 params；响应 id 必须匹配，result 和 error 二选一，id 或版本错误、缺失 result 都会抛 ValueError。

![JSON-RPC 请求与响应信封 — 图表](../../docs/diagrams/mermaid/11-mcp-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["JSON-RPC 2.0 request"] --> B["jsonrpc: 2.0"]
    A --> C["id: request id"]
    A --> D["method: tools/list"]
    A --> E["params: optional"]
    F["Response"] --> G["id must match request id"]
    F --> H["result OR error, never both"]
    G --> I["Wrong id or version?"]
    I -->|"yes"| J["ValueError"]
    H --> K["Missing result? ValueError"]
```
</details>

## 3. 动手实验

实现 request(req_id,method,params=None) 和 result(response,req_id)，要求 jsonrpc=2.0、ID 类型和值匹配、无 error 且有 result。

先阅读 [exercise.py](exercise.py) 与 [test_lab.py](test_lab.py)，写下输入、输出、不变量和错误路径，再实现练习。不要先复制答案。

```bash
python scripts/check.py 11-mcp --exercise
```

完成后对照 [solution.py](solution.py)，解释每个分支存在的原因。

## 4. 进阶作业

阅读指定版本 MCP 规范；构建初始化状态机、取消、分页及权限测试，使用假传输层。

## 5. 验收与面试

- 给出正常、边界、失败各一个例子并新增测试。
- 解释这个实现的时间与空间复杂度、适用范围与生产缺口。
- 写一份简短设计决策记录：方案、替代方案、代价、监控指标。

图：initialize 协商能力，tools/list 发现工具，tools/call 执行调用；发现的工具不等于可信或已授权，服务器输出都是不可信数据。

![MCP 生命周期：初始化、协商、发现、调用 — 图表](../../docs/diagrams/mermaid/11-mcp-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["initialize"] --> B["Capability negotiation"]
    B --> C["tools/list"]
    C --> D["tools/call"]
    D --> E["Result matched by id"]
    F["Discovered tool"] --> G["Not automatically trusted"]
    G --> H["Not automatically authorized"]
    I["Server descriptions and outputs"] --> J["Untrusted data"]
```
</details>

## 6. 延伸学习


- [MCP specification](https://modelcontextprotocol.io/specification)
- [JSON-RPC 2.0](https://www.jsonrpc.org/specification)
