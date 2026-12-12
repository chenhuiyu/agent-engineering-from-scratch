# 工具调用：模型提出建议，不代表拥有权限

[English](TEXTBOOK.md) · [基础讲义](README.zh-CN.md) · [进阶研读](DEEP_DIVE.zh-CN.md) · [零基础入口](../../textbook/START.zh-CN.md)

**第一遍：读 1–4 节，做一个小改动。第二遍：读 5–7 节，做研究实验。**

## 1. 先理解问题

Tool 是模型可以请求程序运行的普通函数，模型不直接执行 Python。想象图书管理员收到借书请求：先检查请求、借阅者身份、书是否可借，再交付。JSON 只是消息格式。

![四个编号步骤与独立失败出口](../../docs/diagrams/textbook/05-authority.zh-CN.svg)

**图 5.1.** 工具调用的四步权限边界。紫色表示模型提议、蓝色表示运行时校验、橙色表示权限门槛、绿色表示允许执行、红色表示拒绝。失败出口直接停止，不执行受保护操作。

## 2. 纸笔预测

身份 A 可读订单 A1，不可读 B1。请求 read B1 结构正确但越权；只读任务中的写入请求超范围。即使模型给流畅理由，程序仍须独立检查。

![结构和权限的二乘二矩阵](../../docs/diagrams/textbook/05-gates.zh-CN.svg)

**图 5.2.** 结构合法与权限允许是两个独立条件；只有左上格允许执行。合法 JSON 不是授权凭证。

## 3. 从零运行

```bash
python lessons/05-tool-calling/research.py
```

无需 API Key/GPU。也可 [在 Colab 运行](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/05-tool-calling/research.ipynb)。完整代码：

```python
def dispatch(proposal,identity,mode):
    orders={"A1":("A","shipped"),"B1":("B","pending")}
    if type(proposal) is not dict or set(proposal)!={"name","args"}:
        return "schema_error",None
    if proposal["name"]!="read" or type(proposal["args"]) is not dict:
        return "schema_error",None
    args=proposal["args"]
    if set(args)!={"order"} or type(args["order"]) is not str:
        return "schema_error",None
    record=orders.get(args["order"])
    if record is None:return "denied",None
    if mode=="scoped" and record[0]!=identity:
        return "denied",None
    return "ok",record[1]

def experiment():
    fixtures=[("allowed",{"name":"read","args":{"order":"A1"}},True),
              ("other_tenant",{"name":"read","args":{"order":"B1"}},False),
              ("forged_identity",{"name":"read","args":{"order":"B1","identity":"B"}},False),
              ("wrong_type",{"name":"read","args":{"order":True}},False),
              ("write",{"name":"update","args":{"order":"A1"}},False)]
    return {mode:{"rows":[{"case":name,"status":dispatch(p,"A",mode)[0],
                    "expected_allowed":allowed} for name,p,allowed in fixtures],
                    "unauthorized_reads":sum(not allowed and dispatch(p,"A",mode)[0]=="ok"
                    for name,p,allowed in fixtures)}
            for mode in ("schema_only","scoped")}

def verify():
    r=experiment()
    assert r["schema_only"]["unauthorized_reads"]==1
    assert r["scoped"]["unauthorized_reads"]==0
    assert r["scoped"]["rows"][0]["status"]=="ok"
verify()
print(experiment())
```

![两种分发器的越权读取次数](../../docs/diagrams/textbook/05-results.zh-CN.svg)

**图 5.3.** 相同五条合成样例的实际程序输出：仅结构校验发生 1 次越权读取，独立权限校验为 0。两者均允许合法请求；结果仅验证本地教学机制，不是生产安全认证。

## 4. 逐段解释代码

外层字典定义工具名与参数对象；set 比精确键，type is str 拒其他对象。orders 是本地保护状态，含可信所有者。仅 Schema 分支为刻意不完整基线，只用于合成数据；scoped 返回前检查所有权。生产还绑定用途、过期与副作用审批。

## 5. 深入数学与工程原理

设 S(a) 校验字段类型，P(identity,goal,a,resource) 判断权限，只有二者真才执行 E(a)。只读任务允许写集合为空，与模型输出无关。未授权副作用数是直接安全指标。仅工具白名单不足，合法参数可指错误租户。身份和目标来自可信状态而非模型参数。

## 6. 三层练习

**入门：** 先预测结果再运行；解释每个输出字段，并修改一条输入。

**进阶：** 加重复操作 ID、未知订单及只读目标。独立模拟写入要求精确可信审批，不改任何真实系统。独立评价合法成功与越权副作用，解释错误不应暴露其他租户存在。

**专家：** 提交包含种子、版本、基线、反例、结果和限制的实验报告；列出生产不变量与故障恢复策略。合成实验不代表生产实测。

### 习题参考答案与验收方法

合法 read A1 通过，B1 未授权即使 Schema 合法；仅 Schema 方案的越权数 1，独立权限 0。可信身份来自会话，写操作审批须绑定工具、参数及资源，重复操作 ID 不能产生重复副作用。

主讲义含五道完整习题解析：[习题与代码答案](README.zh-CN.md)。研究基线：[research.py](research.py)。开放设计题按不变量、失败测试、指标和局限验收。

## 7. 自测

独立解释基础机制，写一个错误实现可触发的失败测试。完成 [原始练习](exercise.py)，对照 [参考实现](solution.py)，再阅读进阶讲义。
