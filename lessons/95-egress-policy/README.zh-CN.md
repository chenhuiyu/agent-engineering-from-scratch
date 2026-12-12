# 工具网络出口白名单策略

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../42-authority-boundaries/README.zh-CN.md)

**L4 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学或工程契约

工具提出的 URL 不可信。白名单应比较解析后的 scheme、规范主机名与允许端口，而非子串匹配。拒绝嵌入凭证及畸形 URL。这里只是 URL 语法门槛：DNS 重绑定、重定向、IP 解析和连接时执行需可信网络代理。

![Strict network egress policy for tools](../../docs/diagrams/mermaid/95-egress-policy-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Untrusted URL"] -->
    B["Parse exact origin"] -->
    C["Scheme/host/port checks"] -->
    D["Allow or deny"]
```
</details>

## 2. 手算或故障案例

https://api.example.com/v1 精确匹配通过，api.example.com.evil.test 与 user@host 拒绝。

## 3. 动手实验

allowed 仅接受 HTTPS、精确 ASCII 小写主机白名单、默认/443 端口、无凭证或控制字符；非法拒绝。

阅读[测试](test_lab.py)，独立实现[练习](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 95-egress-policy --exercise
python scripts/check.py 95-egress-policy
```

## 4. 消融与研究作业

设计重定向重校验及连接时 IP 策略；只在本地受控环境测试，不探测真实内部服务。

比较前固定数据/负载、种子、版本、评价协议与预算。记录全部失败与不确定性，不将离线模拟器冒充生产或真实模型结果。

## 5. 验收

通过测试，推导核心公式或不变量，补一个原创边界反例，说明时间/空间复杂度及生产局限。

## 6. 延伸阅读

- https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

出口白名单约束外目的，Origin 为 Scheme/规范 host/port，解析精确比非文本前缀。URL 语法无法约束实际连接/重定向/DNS 变化，可信代理网络在连接时执行。

### 先预测，再看答案

**问题：** 允许 https://api.example.com，https://api.example.com.evil.test 可？重定向另 Origin？

<details><summary>完整参考解析</summary>

均不自动允许。精确主机不同，重定向另授权；按契约拒凭证歧义，连接执行考虑解析目的。仅合成/本地样例。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def allowed(url,hosts):
    from urllib.parse import urlsplit
    if not isinstance(url,str) or not url.isascii() or any(ord(c)<=32 or ord(c)==127 for c in url) or "\\" in url:return False
    try:
        u=urlsplit(url)
        return u.scheme=="https" and u.hostname in hosts and u.username is None and u.password is None and u.port in (None,443) and "%" not in u.netloc
    except ValueError:return False
```

</details>

```bash
python scripts/check.py 95-egress-policy
python scripts/check.py 95-egress-policy --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

纯解析样例 scheme/host/port 畸形重定向，模拟解析器/连接策略，比语法与连接执行；不真实内部探测，记代理及重定向复验。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
