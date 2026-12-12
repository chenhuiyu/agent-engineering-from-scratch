# HTTP、REST API 与游标分页

[English](README.md) · [课程主页](../../README.zh-CN.md)

## 1. 原理与基础知识

HTTP 请求由方法、URL、headers 和 body 组成。401 代表缺少有效认证，403 是拒绝授权，429 是限流，5xx 是服务端错误。Offset 在数据插入时可能漏读或重复，Cursor 是服务端生成的不透明继续标记。

## 2. 工程案例与运行机制

第一页有记录，第二页为空但 cursor 非空，第三页结束。不能遇到空页就停止；记录访问过的 cursor 并设置最大页数。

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

## 6. 延伸学习


- [MDN HTTP overview](https://developer.mozilla.org/en-US/docs/Web/HTTP/Overview)
- [GitHub API pagination](https://docs.github.com/en/rest/using-the-rest-api/using-pagination-in-the-rest-api)
- [HTTP semantics RFC 9110](https://www.rfc-editor.org/rfc/rfc9110)
