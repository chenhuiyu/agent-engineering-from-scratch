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
