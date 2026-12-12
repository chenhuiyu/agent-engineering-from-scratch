# Harness 工程：Agent 执行一半崩溃怎么办？

[English](TEXTBOOK.md) · [基础讲义](README.zh-CN.md) · [进阶研读](DEEP_DIVE.zh-CN.md) · [零基础入口](../../textbook/START.zh-CN.md)

**第一遍：读 1–4 节，做一个小改动。第二遍：读 5–7 节，做研究实验。**

## 1. 先理解问题

Harness 是运行模型、管理工具、保存进度与终止的外围软件。想象买票，支付可能成功但浏览器在显示确认前崩溃；用新支付 ID 重试可扣两次。用无害计数器模拟，不真实支付。

![副作用次数](../../docs/diagrams/textbook/13-concept.zh-CN.svg)

**图 13.1.** 本地检查点不能证明外部副作用发生。

## 2. 纸笔预测

记意图 k，调假服务递增后、本地完成前崩溃。重启检查点仍未完成；朴素新 ID 再增一次，同幂等键返回已有回执仅增一次。服务无幂等/查询应显式未知。

![副作用次数](../../docs/diagrams/textbook/13-worked.zh-CN.svg)

**图 13.2.** 歧义窗口在副作用与确认之间；稳定 ID 支持服务端去重。

## 3. 从零运行

```bash
python lessons/13-harness/research.py
```

无需 API Key/GPU。也可 [在 Colab 运行](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/13-harness/research.ipynb)。完整代码：

```python
class Service:
    def __init__(self):
        self.receipts={}
        self.effects=0
    def execute(self,key):
        if key not in self.receipts:
            self.effects+=1
            self.receipts[key]=self.effects
        return self.receipts[key]

def trial(crash_point,policy):
    service=Service()
    checkpoint={"intent":"k","done":False}
    if crash_point in ("after_effect","after_ack"):
        service.execute("k")
    if crash_point=="after_ack":checkpoint["done"]=True
    # Simulated restart retains service and checkpoint.
    if not checkpoint["done"]:
        key="k-retry" if policy=="new_key" else checkpoint["intent"]
        receipt=service.execute(key)
        checkpoint["done"]=True
    return {"effect_count":service.effects,"done":checkpoint["done"]}

def experiment():
    return {policy:{point:trial(point,policy) for point in
            ("before_effect","after_effect","after_ack")}
            for policy in ("new_key","same_key")}

def verify():
    r=experiment()
    assert r["new_key"]["after_effect"]["effect_count"]==2
    assert all(x["effect_count"]==1 and x["done"] for x in r["same_key"].values())
verify()
print(experiment())
```

![副作用次数](../../docs/diagrams/textbook/13-quantitative.zh-CN.svg)

**图 13.3.** 效果后确认前崩溃的假服务计数，非真实支付。

## 4. 逐段解释代码

receipts 模拟假副作用边界持久去重；execute 按键防重复递增。checkpoint 存本地意图和完成。trial 三崩溃点重启保对象仅模拟持久；真实双方需各自持久化及原子事务，并发先查后增有竞态。

## 5. 深入数学与工程原理

本地检查点描述已提交运行态非外部态。意图 I、效果 E、确认 A，E-A 间失败产生歧义。Exactly-once 需稳定操作身份及效果边界原子去重，或权威回执对账。同键不同参数冲突。样例以保留对象模拟持久态，非真实磁盘/fsync。

## 6. 三层练习

**入门：** 先预测结果再运行；解释每个输出字段，并修改一条输入。

**进阶：** 扩服务保存参数，同键改参拒；SQLite 持久意图回执并真进程重启测试。无去重服务确认丢时返回未知并对账非盲重试；写所有故障窗口矩阵。

**专家：** 提交包含种子、版本、基线、反例、结果和限制的实验报告；列出生产不变量与故障恢复策略。合成实验不代表生产实测。

### 习题参考答案与验收方法

<details><summary>入门：解释手算例子及图表</summary>

歧义窗口在副作用与确认之间；稳定 ID 支持服务端去重。 效果后确认前崩溃的假服务计数，非真实支付。

</details>

<details><summary>进阶与专家：参考推导、实现方向和实验设计</summary>

键绑定规范参数。调用前持久意图，服务边界原子提交去重记录与效果。无去重/查询返回 UNKNOWN_EFFECT。测试 SQLite 提交前后崩溃。

原始编程练习的完整实现见 [solution.py](solution.py)，研究实验的可运行参考见 [research.py](research.py)。开放研究题提供参考设计，不声称所有扩展代码或实测均已完成。

</details>

## 7. 自测

独立解释基础机制，写一个错误实现可触发的失败测试。完成 [原始练习](exercise.py)，对照 [参考实现](solution.py)，再阅读进阶讲义。
