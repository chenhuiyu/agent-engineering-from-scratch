# HTTP 基础

[English](http-basics.md) · [回到 HTTP 工程基础](../foundations/02-http.zh-CN.md)

本页是 [HTTP、API、数据库与异步基础](../foundations/02-http.zh-CN.md) 的入门台阶，用大白话逐个讲清那篇讲义默认的前置知识。每个概念配一个小例子。如果某个概念你已经觉得显然，跳过它——课程真正开始的地方是基础讲义。

## 互联网是什么，一段话讲清

程序之间通过网络互相发送消息来交流。你的程序（客户端）向另一个程序（服务端）发送请求消息，服务端发回响应消息。HTTP 就是这些消息约定的格式——就像一封信有地址、问候和正文一样，一条 HTTP 消息有目标、请求头和请求体。Agent 做的几乎所有事——问模型一个问题、取一个订单、存一条记忆——都是一次或多次这样的请求/响应交换。
![一次 HTTP 交换：客户端发请求，服务端发响应](../diagrams/mermaid/basics-http-basics-1.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart LR
    Client["Client<br/>your program"] -- "1. request<br/>GET /orders/A100" --> Server["Server<br/>api.example.com"]
    Server -- "2. response<br/>200 OK + JSON" --> Client
```
</details>


## URL 是什么

URL 是网络上某个东西的地址。从左往右读：

```
https://api.example.com/orders/A100?limit=2
\___/   \_______________/ \_________/ \_____/
scheme   host              path       query
```

- **scheme（`https`）**：如何连接。`https` 是加密的 HTTP（TLS）；`http` 是不加密的。
- **host（`api.example.com`）**：要跟哪台计算机说话。
- **path（`/orders/A100`）**：那台计算机上的哪个东西——这里是 A100 号订单。
- **query（`?limit=2`）**：附加指令，用 `name=value` 的形式，以 `&` 连接。

改 path 就是要另一个东西；改 query 就是用另一种方式要同一个东西（这里是每页最多 2 条）。

## HTTP 请求是什么

请求是一条简短消息，分四部分：方法、URL、请求头和可选的请求体。

```http
GET /orders/A100 HTTP/1.1
Host: api.example.com
Accept: application/json
```

- **方法（`GET`）**：你想做什么。`GET` 读取；`POST` 通常创建；`PUT` 通常替换；`DELETE` 删除。
- **请求头（`Accept: ...`）**：关于请求的附加事实，每行一个，格式为 `Name: value`。这里客户端说“请用 JSON 回答”。
- **请求体**：随请求发送的数据。`GET` 通常没有；创建订单的 `POST` 会在请求体里携带订单的 JSON。

可以把它读成一句话：“GET（请给我）/orders/A100（A100 号订单），希望用 JSON 回答。”

## HTTP 响应是什么

响应也是一条消息，分三部分：状态行、响应头和可选的响应体。

```http
HTTP/1.1 200 OK
Content-Type: application/json

{"id": "A100", "status": "shipped"}
```

第一行携带**状态码**（见下文）。响应头描述答案——这里是“响应体是 JSON”。响应体是真正的数据。请求头与响应体之间的空行是格式的一部分，不是装饰。
![请求与响应逐步拆解：以 A100 订单为例](../diagrams/mermaid/basics-http-basics-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart LR
    A["Request<br/>GET /orders/A100<br/>Accept: application/json"] --> B["Server<br/>finds order A100"]
    B --> C["Response<br/>200 OK<br/>body: order A100, shipped"]
```
</details>


## 状态码是什么意思

状态码是一个三位数，概括发生了什么。只看第一位就能把握大局：

| 代码范围 | 含义 | 例子 |
|---|---|---|
| 2xx | 成功——请求生效了 | 200 OK、201 Created |
| 3xx | 重定向——去别处看 | 301 Moved Permanently |
| 4xx | 客户端错误——请求本身错了 | 400 Bad Request、401 Unauthorized、404 Not Found、429 Too Many Requests |
| 5xx | 服务端错误——服务端失败了 | 500 Internal Server Error、503 Service Unavailable |

课程依赖两个区分：**401** 是“我不知道你是谁”（缺失或错误的凭证）；**403** 是“我知道你是谁，答案是不行”。**429** 是“你问得太快了——慢一点”，这正是基础讲义讲重试延迟的原因。
![401 与 403：身份未知 vs 身份已知但被拒绝](../diagrams/mermaid/basics-http-basics-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TB
    subgraph A401["401 Unauthorized"]
        X["Server does not know<br/>who you are"]
    end
    subgraph A403["403 Forbidden"]
        Y["Server knows who you are<br/>and the answer is no"]
    end
```
</details>


## API 是什么

API（应用程序接口）是服务端提供的一组有文档的 URL，外加使用规则：哪些方法、哪些参数、响应长什么样、会出什么错。“调用订单 API”就是“按文档里的 URL 发 HTTP 请求并读响应”。模型 API 的形状并无不同：你向某个 URL `POST` 一个提示，拿回一段补全。基础讲义讲的是如何可靠地调用 API——分页、重试、超时——而不是某个 API 的细节。

## 延迟与超时是什么

**延迟**是一次请求花的时间，通常以毫秒计。100 毫秒的请求算快；5 秒的让人觉得坏了。**超时**是你设的上限：“2 秒内没收到响应就停止等待并告诉我”。超时不意味着服务端失败了——它只意味着你停止等待了，而服务端可能已经完成了工作。“我不知道”和“它失败了”之间的这道缝隙，是基础讲义最重要的思想之一。

## 一次完整的交换，用你自己的电脑

用 Python 标准库就能看到一次真实的请求与响应，不需要联网——这段小程序在你自己的电脑上起一个服务，再向它说 HTTP：

```python
import json, threading, urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        body = json.dumps({"args": {"limit": "2"}}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def log_message(self, *args):  # 保持输出干净
        pass

server = HTTPServer(("127.0.0.1", 0), Handler)  # 端口 0 = 自动选一个空闲端口
threading.Thread(target=server.serve_forever, daemon=True).start()
port = server.server_address[1]

# 一次真实的 HTTP 请求，发给你自己的电脑——不需要联网。
with urllib.request.urlopen(f"http://127.0.0.1:{port}/orders?limit=2", timeout=10) as resp:
    print(resp.status)            # 200
    data = json.loads(resp.read())
    print(data["args"])           # {'limit': '2'}
server.shutdown()
```

如果它打印出 `200` 和 `{'limit': '2'}`，你就完成了一次真实的 HTTP 请求：一个 `GET` 发出去了，一个 `200` 回来了，响应体是能解析的 JSON。基础讲义讲的，就是当这样的交换无人值守地发生成千上万次时，如何让它不出错。

## 下一步去哪

- [HTTP、API、数据库与异步基础](../foundations/02-http.zh-CN.md)——完整讲义；从第一节起默认你掌握本页内容。
- [MDN：HTTP 概述](https://developer.mozilla.org/zh-CN/docs/Web/HTTP/Overview)——温和、带图的入门介绍；如果本页感觉太快，可以读它。
