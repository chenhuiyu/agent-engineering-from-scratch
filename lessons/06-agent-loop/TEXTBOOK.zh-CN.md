# 先造一个 Agent，再学 Agent 框架

[English](TEXTBOOK.md) · [基础讲义](README.zh-CN.md) · [进阶研读](DEEP_DIVE.zh-CN.md) · [零基础入口](../../textbook/START.zh-CN.md)

**第一遍：读 1–4 节，做一个小改动。第二遍：读 5–7 节，做完整研究实验。**

## 1. 先理解问题

普通程序执行你写好的步骤。Agent Runtime 反复问策略下一步做什么，校验提议，执行允许动作，记录观察，然后继续或停止。学习时策略可以只是几行 Python 函数，换成模型也不改变安全边界。

![六步订单查询轨迹](../../docs/diagrams/textbook/06-loop-trace.zh-CN.svg)

**图 6.1.** 按 1→6 阅读：查询订单用两次模型决策与一次工具调用。紫色为模型、蓝色为工具、青色为任务与观察、绿色为成功终态。

## 2. 纸笔预测

假服务返回 pending、pending、ready。只检测动作重复会第二次停止；进展检测允许两次同观察，但连续三对一致时停止卡死服务。假服务确定性；真实工具错误及不确定副作用需显式恢复，不隐式重试。

![并列轮询时间线](../../docs/diagrams/textbook/06-failure.zh-CN.svg)

**图 6.2.** 对齐三次轮询：A 的第三次观察变为 ready，B 一直 pending。终态以进展检测器与足够的剩余决策为前提；阈值仍可能误停更慢的任务。

## 3. 从零运行

无需 API Key 或 GPU。在仓库根目录运行：

```bash
python lessons/06-agent-loop/research.py
```

也可以 [在 Colab 运行 Notebook](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/06-agent-loop/research.ipynb)。先运行原版，保存输出；改变一个变量，再比较。以下是完整教学代码：

```python
def run(observations, detector="progress", limit=8):
    history=[]
    previous=None
    repeated=0
    for step in range(limit):
        if history and history[-1][1]=="ready":
            return {"status":"success","calls":len(history)}
        action="poll"
        result=observations[min(step,len(observations)-1)]
        pair=(action,result) if detector=="progress" else action
        repeated=repeated+1 if pair==previous else 1
        history.append((action,result))
        previous=pair
        if (detector=="action" and repeated>=2) or (detector=="progress" and repeated>=3):
            return {"status":"stuck","calls":len(history)}
    return {"status":"budget","calls":len(history)}

def experiment():
    return {d:{case:run(obs,d) for case,obs in {
        "eventually_ready":["pending","pending","ready"],
        "never_ready":["pending"]}.items()}
        for d in ("none","action","progress")}

def verify():
    r=experiment()
    assert r["none"]["never_ready"]["calls"]==8
    assert r["action"]["eventually_ready"]["status"]=="stuck"
    assert r["progress"]["eventually_ready"]["status"]=="success"
    assert r["progress"]["never_ready"]["calls"]==3
verify()
print(experiment())
```

![三种检测器的实际合成实验柱状图](../../docs/diagrams/textbook/06-detectors.zh-CN.svg)

**图 6.3.** research.py 在相同两个确定性样例上的实际工具调用次数和终态。A 最终就绪，B 始终等待。无检测器仍受 8 步预算限制；仅动作检测会误停 A；动作+观察检测在本例中保留 A 并提前停止 B。条长是调用次数，不是真实模型 Benchmark。

## 4. 逐段解释代码

history 为动作结果元组列表；for 计决策次数含结束决策；min 让假服务在最后观察停住；repeated 数连续相同键而非历史总出现。返回结构化终态而非打印成功。

## 5. 深入数学与工程原理

状态 s=(目标,历史,预算)，策略 π 提议动作，运行时做校验转移到 s'；Final 直接终止不执行工具。H 步预算约束不结束的策略。只看动作重复不够，状态变化的轮询合法。检测规范动作+观察重复，可设置阈值，仍可能误停有效重试。

### 5.1 多步可靠性

假设每个必要步骤独立地以概率 p 正确，连续 H 个步骤全部正确的概率是 p^H。p=0.95、H=20 时约为 35.8%；真实错误可能相关、有些步骤可恢复，因此曲线不是实际 Agent 成功率。

![多步可靠性随步数衰减的坐标曲线](../../docs/diagrams/textbook/06-reliability.zh-CN.svg)

**图 6.4.** 解析曲线 p^H，取 p=0.90、0.95、0.99。横轴为步数，纵轴为全部步骤正确概率。独立且每步必要是教学假设。

### 5.2 历史复制成本

若每步追加一个大小为 b 的事件，并在每轮决策前复制已有历史，H 轮累计复制量为 b·H(H−1)/2，而末尾保留约 bH。H=20 时对应累计 190 个事件副本、最终 20 个事件；曲线按事件数计算，而非实际耗时。

![历史复制成本与存储量曲线](../../docs/diagrams/textbook/06-copy-cost.zh-CN.svg)

**图 6.5.** 解析比较：累计复制事件数与最终存储事件数，分别按二次和线性增长。固定事件大小、每步追加一次；不表示真实内存峰值或 API 成本。

## 6. 三层练习

**入门：** 不看输出，先手算第 2 节；运行代码并用自己的话解释每个输出字段。

**进阶：** 加入 pending 三次再 ready，展示误停；改阈值，在样例套件比成功、调用与误停率；基础课扩展 deadline 和未知工具，保证终态后无动作。先画状态机再编码。

**专家：** 提交带种子、配置、基线、结果表、反例和限制的实验报告；解释该方法何时会失效，以及生产中需要哪些观测与回退机制。模拟数据不代表生产实测。

### 习题参考答案与验收方法

pending,pending,ready 时进展检测器调用 3 次成功，动作检测器 2 次误停；pending 三次再 ready 会被阈值 3 误停。阈值提高可减少误停但增加停滞消耗，固定样例比较成功率、误停率和工具调用；使用共享 deadline、预算和终态保护。

主讲义含五道完整习题解析：[习题与代码答案](README.zh-CN.md)。研究基线：[research.py](research.py)。开放设计题按不变量、失败测试、指标和局限验收。

## 7. 自测与下一步

能说明输入、状态、输出和终止条件吗？能解释第 2 节反例为何发生吗？能写一条新的断言，并展示它在错误实现下失败吗？继续完成 [原始实验](exercise.py) 并阅读 [参考实现](solution.py)，再回到 [进阶讲义](DEEP_DIVE.zh-CN.md)。
