# HTTP、REST API 与游标分页

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/02-http-pagination/notebook.ipynb)

[English](README.md) · [课程主页](../../README.zh-CN.md)

## 1. 原理与基础知识

HTTP 请求由方法、URL、headers 和 body 组成。401 代表缺少有效认证，403 是拒绝授权，429 是限流，5xx 是服务端错误。Offset 在数据插入时可能漏读或重复，Cursor 是服务端生成的不透明继续标记。

图：按游标逐页拉取——空页不是终点，重复游标才停止。

![HTTP、REST API 与游标分页 — 图表](../../docs/diagrams/mermaid/02-http-pagination.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Fetch page"] --> B["Cursor present?"]
    B -->|"no"| C["Done"]
    B -->|"yes"| D["Cursor seen before?"]
    D -->|"yes"| E["Stop, repeated cursor"]
    D -->|"no"| F["Dedupe records"]
    F --> G["Fetch next page"]
    G --> B
```
</details>

## 2. 工程案例与运行机制

第一页有记录，第二页为空但 cursor 非空，第三页结束。不能遇到空页就停止；记录访问过的 cursor 并设置最大页数。

图：401 需要认证，403 不要重试，429 遵守 Retry-After，5xx 在有界预算内重试。

![HTTP 状态码：各自的含义 — 图表](../../docs/diagrams/mermaid/02-http-pagination-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["HTTP response"] --> B["Status code"]
    B -->|"401"| C["Auth required: add credentials"]
    B -->|"403"| D["Forbidden: do not retry"]
    B -->|"429"| E["Rate limited: honor Retry-After"]
    B -->|"5xx"| F["Server failure: bounded retry"]
    B -->|"2xx"| G["Success: read body"]
    E --> H["Backoff with a bounded budget"]
    F --> H
```
</details>

## 3. 动手实验

实现 collect(fetch, max_pages=100)。fetch(cursor) 返回 (items, next_cursor)，None 表示结束，重复 cursor 或超出页数抛 RuntimeError。

先阅读 [exercise.py](exercise.py) 与 [test_lab.py](test_lab.py)，写下输入、输出、不变量和错误路径，再实现练习。不要先复制答案。

```bash
python scripts/check.py 02-http-pagination --exercise
```

完成后对照 [solution.py](solution.py)，解释每个分支存在的原因。

## 4. 进阶作业

模拟两次 429 后成功，支持 Retry-After 和整体 deadline；分析快照一致性。

## 5. 验收与面试

- 给出正常、边界、失败各一个例子并新增测试。
- 解释这个实现的时间与空间复杂度、适用范围与生产缺口。
- 写一份简短设计决策记录：方案、替代方案、代价、监控指标。

图：偏移分页能跳到任意页，但在并发写入下不稳定；游标分页稳定且不透明，但只能顺序走。

![偏移分页 vs 游标分页 — 图表](../../docs/diagrams/mermaid/02-http-pagination-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Offset pagination"] --> B["Jump to any page"]
    A --> C["Unstable under concurrent writes"]
    A --> D["Duplicates or gaps possible"]
    E["Cursor pagination"] --> F["Opaque server token"]
    E --> G["Stable order"]
    E --> H["Sequential only"]
    I["Lesson rule"] --> J["Treat cursor as opaque"]
    I --> K["Empty page is not the end"]
```
</details>

## 6. 延伸学习


- [MDN HTTP overview](https://developer.mozilla.org/en-US/docs/Web/HTTP/Overview)
- [GitHub API pagination](https://docs.github.com/en/rest/using-the-rest-api/using-pagination-in-the-rest-api)
- [HTTP semantics RFC 9110](https://www.rfc-editor.org/rfc/rfc9110)

## 运行

两种运行方式：在仓库根目录用 `python scripts/check.py 02-http-pagination` 本地运行，或点击顶部的 **Open in Colab** 徽章直接在浏览器里运行交互式笔记本，无需配置。笔记本会画出随时间变化的已抓取页数与已收集记录数，以及指数退避重试时间表。
