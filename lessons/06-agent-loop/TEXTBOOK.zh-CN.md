# 先造一个 Agent，再学 Agent 框架

[English](TEXTBOOK.md) · [基础讲义](README.zh-CN.md) · [进阶研读](DEEP_DIVE.zh-CN.md) · [零基础入口](../../textbook/START.zh-CN.md)

**第一遍：读 1–4 节，做一个小改动。第二遍：读 5–7 节，做完整研究实验。**

## 1. 先理解问题

普通程序执行你写好的步骤。Agent Runtime 反复问策略下一步做什么，校验提议，执行允许动作，记录观察，然后继续或停止。学习时策略可以只是几行 Python 函数，换成模型也不改变安全边界。

## 2. 纸笔预测

假服务返回 pending、pending、ready。只检测动作重复会第二次停止；进展检测允许两次同观察，但连续三对一致时停止卡死服务。假服务确定性；真实工具错误及不确定副作用需显式恢复，不隐式重试。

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

## 4. 逐段解释代码

history 为动作结果元组列表；for 计决策次数含结束决策；min 让假服务在最后观察停住；repeated 数连续相同键而非历史总出现。返回结构化终态而非打印成功。

## 5. 深入数学与工程原理

状态 s=(目标,历史,预算)，策略 π 提议动作，运行时做校验转移到 s'；Final 直接终止不执行工具。H 步预算约束不结束的策略。只看动作重复不够，状态变化的轮询合法。检测规范动作+观察重复，可设置阈值，仍可能误停有效重试。

## 6. 三层练习

**入门：** 不看输出，先手算第 2 节；运行代码并用自己的话解释每个输出字段。

**进阶：** 加入 pending 三次再 ready，展示误停；改阈值，在样例套件比成功、调用与误停率；基础课扩展 deadline 和未知工具，保证终态后无动作。先画状态机再编码。

**专家：** 提交带种子、配置、基线、结果表、反例和限制的实验报告；解释该方法何时会失效，以及生产中需要哪些观测与回退机制。模拟数据不代表生产实测。

## 7. 自测与下一步

能说明输入、状态、输出和终止条件吗？能解释第 2 节反例为何发生吗？能写一条新的断言，并展示它在错误实现下失败吗？继续完成 [原始实验](exercise.py) 并阅读 [参考实现](solution.py)，再回到 [进阶讲义](DEEP_DIVE.zh-CN.md)。
