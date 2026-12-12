# HTTP、API、数据库与异步基础

[English](02-http.md) · [基础导航](README.zh-CN.md)

## 从请求到响应
HTTP 请求含方法、URL、header 和可选 body。GET 读取，POST 常创建，PUT 通常替换，DELETE 删除；幂等指重复执行意图具有同样效果，不表示响应完全相同。TLS 保护传输，但不能替代鉴权。401 认证不足、403 权限拒绝、429 限流、5xx 服务故障。

## 分页与数据一致性
offset 易跳页，但数据插入/删除时可能漏读。cursor 由服务端生成，不解析其内部结构。用 visited 集合防环、页数上限防无穷迭代，并处理空页继续。API 是否提供稳定快照须阅读契约。

## 数据库与事务
主键唯一标识记录，索引减少查询扫描但增加写入开销。SQL 参数化隔离数据与语句。ACID 中原子性要求提交全部或全部不提交；事务隔离级别决定可见性。SQLite 本地事务不能覆盖远程工具副作用。

```python
import sqlite3
with sqlite3.connect(':memory:') as db:
    db.execute('CREATE TABLE facts(user TEXT, value TEXT)')
    db.execute('INSERT INTO facts VALUES (?,?)', ('alice','zh'))
    assert db.execute('SELECT value FROM facts WHERE user=?', ('alice',)).fetchone()[0]=='zh'
```

## 并发、限流与超时
协程在 await 时让出事件循环；信号量限制并发，有界队列限制积压。单调时钟控制 deadline。退避加 jitter 降低重试风暴，写入超时则需要对账而非默认失败。练习：用 3 个 worker 处理 20 条假请求，验证最大并发与取消；模拟 429。

资料：https://developer.mozilla.org/zh-CN/docs/Web/HTTP · https://docs.python.org/zh-cn/3/library/asyncio-task.html
