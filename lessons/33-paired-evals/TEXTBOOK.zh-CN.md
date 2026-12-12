# 怎么知道 Agent 真的变好了

[English](TEXTBOOK.md) · [基础讲义](README.zh-CN.md) · [进阶研读](DEEP_DIVE.zh-CN.md) · [零基础入口](../../textbook/START.zh-CN.md)

**第一遍：读 1–4 节，做一个小改动。第二遍：读 5–7 节，做完整研究实验。**

## 1. 先理解问题

改 Prompt 后新 Agent 做对82/100，旧80/100，真的更好吗？不一定。要知道相同题哪些改善、估计多噪、任务是否代表未来。置信区间描述假设下估计程序的性质，不保证一次部署。

![准确率比例](../../docs/diagrams/textbook/33-concept.zh-CN.svg)

**图 33.1.** 配对评估保留同题结果的相关性。

## 2. 纸笔预测

旧 [1,1,0,0]、新 [1,0,1,1] 得差 [0,-1,1,1]、均 .25；一项退步，两项改善，仅报+25点隐藏退步。实验使用100个相关结果人工任务。

![准确率比例](../../docs/diagrams/textbook/33-worked.zh-CN.svg)

**图 33.2.** 差值=(5−3)/100=.02，边际均值掩盖退步。

## 3. 从零运行

无需 API Key 或 GPU。在仓库根目录运行：

```bash
python lessons/33-paired-evals/research.py
```

也可以 [在 Colab 运行 Notebook](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/33-paired-evals/research.ipynb)。先运行原版，保存输出；改变一个变量，再比较。以下是完整教学代码：

```python
import random,statistics

def interval(old,new,paired,draws=2000):
    if len(old)!=len(new) or not old:raise ValueError("unpaired")
    rng=random.Random(42)
    n=len(old)
    values=[]
    for _ in range(draws):
        i=rng.choices(range(n),k=n)
        j=i if paired else rng.choices(range(n),k=n)
        values.append(statistics.mean(new[b]-old[a] for a,b in zip(i,j)))
    values.sort()
    return [values[int(.025*draws)],values[min(draws-1,int(.975*draws))]]

def experiment():
    old=[1]*80+[0]*20
    new=[1]*77+[0]*3+[1]*5+[0]*15
    d=[b-a for a,b in zip(old,new)]
    return {"delta":statistics.mean(d),"wins":d.count(1),"losses":d.count(-1),
            "paired_ci":interval(old,new,True),"independent_ci":interval(old,new,False)}

def verify():
    r=experiment()
    assert abs(r["delta"]-.02)<1e-12
    assert r["wins"]==5 and r["losses"]==3
    assert interval([1,0],[1,0],True)==[0,0]
verify()
print(experiment())
```

![准确率比例](../../docs/diagrams/textbook/33-quantitative.zh-CN.svg)

**图 33.3.** 样例准确率，不代表显著性。

## 4. 逐段解释代码

rng.choices 有放回抽索引，重复正常；配对分支复用索引，每轮均差后排序近似区间；独立分支刻意展示配对任务错误处理，比较为何重要。

## 5. 深入数学与工程原理

配对分数 d_i=b_i−a_i，均差 Σd_i/n。独立任务层 Var(B−A)=Var(B)+Var(A)−2Cov(A,B)。配对 Bootstrap 同索引抽两分数；独立抽破协方差。百分位区间取重复均差的 2.5/97.5 分位。聚类题需独立组抽样，小样本稀有事件谨慎。

## 6. 三层练习

**入门：** 不看输出，先手算第 2 节；运行代码并用自己的话解释每个输出字段。

**进阶：** 保持边际准确改重叠，比较区间宽。加入用户 ID 每人5改写，按用户非行 Bootstrap。真实 Benchmark 先冻结 Prompt、模型、评价器、任务 ID、最小有意义改善；包含零不证明等价。

**专家：** 提交带种子、配置、基线、结果表、反例和限制的实验报告；解释该方法何时会失效，以及生产中需要哪些观测与回退机制。模拟数据不代表生产实测。

### 习题参考答案与验收方法

<details><summary>入门：解释手算例子及图表</summary>

差值=(5−3)/100=.02，边际均值掩盖退步。 样例准确率，不代表显著性。

</details>

<details><summary>进阶与专家：参考推导、实现方向和实验设计</summary>

逐题完全相同则重采样差恒零。固定边际时不一致越多差值方差越大。每用户五改写按用户簇抽样。预定最小效应并报区间和退步；含零非等价。

原始编程练习的完整实现见 [solution.py](solution.py)，研究实验的可运行参考见 [research.py](research.py)。开放研究题提供参考设计，不声称所有扩展代码或实测均已完成。

</details>

## 7. 自测与下一步

能说明输入、状态、输出和终止条件吗？能解释第 2 节反例为何发生吗？能写一条新的断言，并展示它在错误实现下失败吗？继续完成 [原始实验](exercise.py) 并阅读 [参考实现](solution.py)，再回到 [进阶讲义](DEEP_DIVE.zh-CN.md)。
