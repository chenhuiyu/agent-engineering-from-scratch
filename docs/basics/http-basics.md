# HTTP basics

[中文版](http-basics.zh-CN.md) · [Back to HTTP foundations](../foundations/02-http.md)

This page is the on-ramp to [HTTP, APIs, databases and async I/O](../foundations/02-http.md). It explains the prerequisites that page assumes, in plain language, one idea at a time. Each idea gets a tiny example. If a concept here already feels obvious, skip it — the foundations page is where the course really starts.

## What the internet is, in one paragraph

Programs talk to each other over a network by sending messages. Your program (the client) sends a request message to another program (the server), and the server sends a response message back. HTTP is the agreed format for those messages — the same way a letter has an address, a greeting and a body, an HTTP message has a target, headers and a body. Almost everything an agent does — asking a model a question, fetching an order, saving a memory — is one or more of these request/response exchanges.
![One HTTP exchange: the client sends a request, the server sends a response](../diagrams/mermaid/basics-http-basics-1.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart LR
    Client["Client<br/>your program"] -- "1. request<br/>GET /orders/A100" --> Server["Server<br/>api.example.com"]
    Server -- "2. response<br/>200 OK + JSON" --> Client
```
</details>


## What a URL is

A URL is an address for a thing on the network. Read it left to right:

```
https://api.example.com/orders/A100?limit=2
\___/   \_______________/ \_________/ \_____/
scheme   host              path       query
```

- **Scheme** (`https`): how to connect. `https` means HTTP with encryption (TLS); `http` means without.
- **Host** (`api.example.com`): which computer to talk to.
- **Path** (`/orders/A100`): which thing on that computer — here, order A100.
- **Query** (`?limit=2`): extra instructions, as `name=value` pairs joined by `&`.

Change the path and you ask for a different thing; change the query and you ask for the same thing in a different way (here, at most 2 items per page).

## What an HTTP request is

A request is a short message with four parts: a method, a URL, headers, and an optional body.

```http
GET /orders/A100 HTTP/1.1
Host: api.example.com
Accept: application/json
```

- **Method** (`GET`): what you want to do. `GET` reads; `POST` usually creates; `PUT` usually replaces; `DELETE` removes.
- **Headers** (`Accept: ...`): extra facts about the request, one per line, as `Name: value`. Here the client says "please answer in JSON".
- **Body**: data sent with the request. A `GET` usually has none; a `POST` that creates an order would carry the order as JSON in the body.

You can think of it as a sentence: "GET (please give me) /orders/A100 (order A100), and I'd like the answer as JSON."

## What an HTTP response is

A response is also a message with three parts: a status line, headers, and an optional body.

```http
HTTP/1.1 200 OK
Content-Type: application/json

{"id": "A100", "status": "shipped"}
```

The first line carries the **status code** (see below). The headers describe the answer — here, "the body is JSON". The body is the actual data. The blank line between headers and body is part of the format, not decoration.
![A request and its response, step by step, for order A100](../diagrams/mermaid/basics-http-basics-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart LR
    A["Request<br/>GET /orders/A100<br/>Accept: application/json"] --> B["Server<br/>finds order A100"]
    B --> C["Response<br/>200 OK<br/>body: order A100, shipped"]
```
</details>


## What a status code means

The status code is a three-digit number that summarizes what happened. Only the first digit matters for the big picture:

| Code range | Meaning | Example |
|---|---|---|
| 2xx | Success — the request worked | 200 OK, 201 Created |
| 3xx | Redirection — look elsewhere | 301 Moved Permanently |
| 4xx | Client error — the request was wrong | 400 Bad Request, 401 Unauthorized, 404 Not Found, 429 Too Many Requests |
| 5xx | Server error — the server failed | 500 Internal Server Error, 503 Service Unavailable |

Two distinctions the course leans on: **401** means "I don't know who you are" (missing or bad credentials); **403** means "I know who you are, and the answer is no". And **429** means "you asked too fast — slow down", which is why the foundations page teaches retry delays.
![401 vs 403: unknown identity vs a known identity that is refused](../diagrams/mermaid/basics-http-basics-3.svg)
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


## What an API is

An API (Application Programming Interface) is a documented set of URLs a server offers, plus the rules for using them: which methods, which parameters, what the responses look like, and what can go wrong. "Call the orders API" means "send HTTP requests to the URLs in its documentation and read the responses". A model API is no different in shape: you `POST` a prompt to a URL and get a completion back. The foundations page is about calling APIs reliably — pagination, retries, timeouts — rather than about any one API's details.

## What latency and a timeout are

**Latency** is how long a request takes, usually in milliseconds. A request that takes 100 ms is fast; one that takes 5 seconds feels broken. A **timeout** is a limit you set: "if no response arrives within 2 seconds, stop waiting and tell me". A timeout does not mean the server failed — it means you stopped waiting, and the server may have finished the work anyway. That gap between "I don't know" and "it failed" is one of the most important ideas in the foundations page.

## A complete exchange, with your own computer

You can watch a real request and response with Python's standard library, no internet needed — this tiny script starts a server on your own computer and speaks HTTP to it:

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
    def log_message(self, *args):  # keep the output clean
        pass

server = HTTPServer(("127.0.0.1", 0), Handler)  # port 0 = pick a free one
threading.Thread(target=server.serve_forever, daemon=True).start()
port = server.server_address[1]

# A real HTTP request, to your own computer — no internet needed.
with urllib.request.urlopen(f"http://127.0.0.1:{port}/orders?limit=2", timeout=10) as resp:
    print(resp.status)            # 200
    data = json.loads(resp.read())
    print(data["args"])           # {'limit': '2'}
server.shutdown()
```

If that prints `200` and `{'limit': '2'}`, you have made a real HTTP request: a `GET` went out, a `200` came back, and the body was JSON you could parse. Everything in the foundations page is about making exchanges like this one correct when they happen thousands of times, unattended.

## Where to go next

- [HTTP, APIs, databases and async I/O](../foundations/02-http.md) — the full reading; everything here is assumed from the first section on.
- [MDN: An overview of HTTP](https://developer.mozilla.org/en-US/docs/Web/HTTP/Overview) — a gentle, illustrated introduction if this page felt too fast.
