# 记忆：记住正确的事实，而不是所有事实

[English](TEXTBOOK.md) · [基础讲义](README.zh-CN.md) · [进阶研读](DEEP_DIVE.zh-CN.md) · [零基础入口](../../textbook/START.zh-CN.md)

**第一遍：读 1–4 节，做一个小改动。第二遍：读 5–7 节，做研究实验。**

## 1. 先理解问题

聊天机器人可能在会话结束后忘记内容。Memory 是决定保存什么及以后取什么的明确系统，不是每次粘贴巨量历史。偏好可能长期、临时、更正或删除，含义不同。

![样例准确率](../../docs/diagrams/textbook/10-concept.zh-CN.svg)

**图 10.1.** 作用域与删除是资格规则而非排序分数。

## 2. 纸笔预测

t1 用户长期设英文，t2 仅本会话中文，t3 新会话默认仍英文，t4 明确长期改中文，t5 删除后不应使用保存偏好。简单最新记录把会话覆盖误当永久事实。

![样例准确率](../../docs/diagrams/textbook/10-worked.zh-CN.svg)

**图 10.2.** 会话覆盖不修改长期偏好；删除排除旧值。

## 3. 从零运行

```bash
python lessons/10-memory/research.py
```

无需 API Key/GPU。也可 [在 Colab 运行](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/10-memory/research.ipynb)。完整代码：

```python
EVENTS=[("permanent","en",None),("session","zh","s1"),
        ("permanent","zh",None),("delete",None,None)]
QUERIES=[(1,"s1","en"),(2,"s1","zh"),(2,"s2","en"),
         (3,"s2","zh"),(4,"s2",None)]

def retrieve(events,session,policy):
    if policy=="latest":
        return events[-1][1] if events else None
    permanent=None
    overrides={}
    for kind,value,scope in events:
        if kind=="permanent":permanent=value
        elif kind=="session":overrides[scope]=value
        elif kind=="delete":
            permanent=None
            overrides.clear()
    return overrides.get(session,permanent)

def experiment():
    out={}
    for policy in ("latest","scoped"):
        rows=[{"prefix":n,"session":s,"expected":y,"prediction":retrieve(EVENTS[:n],s,policy)}
              for n,s,y in QUERIES]
        out[policy]={"accuracy":sum(r["expected"]==r["prediction"] for r in rows)/len(rows),"rows":rows}
    return out

def verify():
    r=experiment()
    assert r["latest"]["accuracy"]==.8
    assert r["scoped"]["accuracy"]==1
    assert retrieve(EVENTS,"s1","scoped") is None
verify()
print(experiment())
```

![样例准确率](../../docs/diagrams/textbook/10-quantitative.zh-CN.svg)

**图 10.3.** 五个确定性查询，非真实模型记忆评测。

## 4. 逐段解释代码

EVENTS 为顺序变化，前缀模拟各时刻已知观察；latest 忽略范围，scoped 存永久值及会话覆盖映射；clear 清玩具逻辑值。与小显式 Oracle 比，不测真实记忆抽取准确。

## 5. 深入数学与工程原理

事件含键、值、范围、版本、类型。Reducer 按版本应用；检索先过滤范围与墓碑，再取合格最新。会话覆盖优先却不改永久态，分离一致性与相关排序。删除源需派生摘要索引血缘失效；本样例仅单进程逻辑排除非物理清除备份。

## 6. 三层练习

**入门：** 先预测结果再运行；解释每个输出字段，并修改一条输入。

**进阶：** 加入乱序更正、重叠用户 ID、限时覆盖；决定版本/观察时间控制事件，测试删除后陈旧复制。生成多会话比较最新、范围、版本策略，分别测陈旧使用、错误记忆及删除覆盖。

**专家：** 提交包含种子、版本、基线、反例、结果和限制的实验报告；列出生产不变量与故障恢复策略。合成实验不代表生产实测。

### 习题参考答案与验收方法

<details><summary>入门：解释手算例子及图表</summary>

会话覆盖不修改长期偏好；删除排除旧值。 五个确定性查询，非真实模型记忆评测。

</details>

<details><summary>进阶与专家：参考推导、实现方向和实验设计</summary>

用 tenant,user,key,revision 标识，删除后拒旧版本。存过期和会话范围、维护墓碑、按血缘让摘要失效。样例仅逻辑排除。

原始编程练习的完整实现见 [solution.py](solution.py)，研究实验的可运行参考见 [research.py](research.py)。开放研究题提供参考设计，不声称所有扩展代码或实测均已完成。

</details>

## 7. 自测

独立解释基础机制，写一个错误实现可触发的失败测试。完成 [原始练习](exercise.py)，对照 [参考实现](solution.py)，再阅读进阶讲义。
