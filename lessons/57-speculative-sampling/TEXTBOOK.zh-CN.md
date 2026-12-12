# 推测解码：草稿可以不准，为什么仍能保持目标分布

[English](TEXTBOOK.md) · [基础讲义](README.zh-CN.md) · [进阶研读](DEEP_DIVE.zh-CN.md) · [零基础入口](../../textbook/START.zh-CN.md)

**第一遍：读 1–4 节，做一个小改动。第二遍：读 5–7 节，做完整研究实验。**

## 1. 先理解问题

小草稿模型可更快提议 token，但直接接受会改变大目标模型分布。推测采样用修正。先从两面硬币开始，精确展示接受与拒绝质量如何相加。

![理论接受率](../../docs/diagrams/textbook/57-concept.zh-CN.svg)

**图 57.1.** 草稿偏离目标时修正仍保持目标分布。

## 2. 纸笔预测

p=[.8,.2]、q=[.5,.5]，提议0必接受，1 接受 .4；接受质量 .5/.2，拒绝 .3 全给0，最终 .8/.2；不修正仍 .5/.5。

![理论接受率](../../docs/diagrams/textbook/57-worked.zh-CN.svg)

**图 57.2.** p=[.8,.2]、q=[.5,.5]，拒绝 .3 全给 token 0。

## 3. 从零运行

无需 API Key 或 GPU。在仓库根目录运行：

```bash
python lessons/57-speculative-sampling/research.py
```

也可以 [在 Colab 运行 Notebook](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/57-speculative-sampling/research.ipynb)。先运行原版，保存输出；改变一个变量，再比较。以下是完整教学代码：

```python
import random,math

def draw(weights,rng):
    total=sum(weights)
    if total<=0:raise ValueError("zero mass")
    x=rng.random()*total
    acc=0.
    for i,w in enumerate(weights):
        acc+=w
        if x<acc:return i
    return max(i for i,w in enumerate(weights) if w>0)

def sample(p,q,rng):
    x=draw(q,rng)
    if rng.random()<min(1,p[x]/q[x]):
        return x,True
    return draw([max(a-b,0) for a,b in zip(p,q)],rng),False

def experiment():
    rng=random.Random(42)
    p=[.8,.2]
    rows=[]
    n=20000
    for q in ([.8,.2],[.5,.5],[.2,.8],[0,1]):
        zeros=accepted=0
        for _ in range(n):
            x,ok=sample(p,q,rng)
            zeros+=x==0
            accepted+=ok
        rows.append({"draft":q,"observed_p0":zeros/n,"observed_accept":accepted/n,
                     "expected_accept":sum(min(a,b) for a,b in zip(p,q))})
    return {"target":p,"trials":n,"rows":rows}

def verify():
    for r in experiment()["rows"]:
        assert abs(r["observed_p0"]-.8)<.02
        assert abs(r["observed_accept"]-r["expected_accept"])<.02
    assert sample([1,0],[0,1],random.Random(1))==(0,False)
verify()
print(experiment())
```

![理论接受率](../../docs/diagrams/textbook/57-quantitative.zh-CN.svg)

**图 57.3.** 接受率等于 sum min(p,q)=1−TV，不是硬件加速。

## 4. 逐段解释代码

draw 用均匀数映射累计质量区间，权不必归一；sample 算提议 token 接受率，因 draw 选中 q[x]>0；拒时残差未归一由 draw 隐式归一；bool 记录接受而非正确，任意 token 无正确标签。

## 5. 深入数学与工程原理

目标 p、草稿 q。从 q 采 x，以 min(1,p/q) 接受，q>0 时接受质量 min(p,q)，q=0 不提议。拒绝 R=1−Σmin=总变差。拒时按 max(p−q,0)/R 抽 y，最终质量 min+max(p−q,0)=p。R=0 无拒绝。多 token 版本按接受前缀条件化、块验证及 bonus token；单 token 隔离证明。

## 6. 三层练习

**入门：** 不看输出，先手算第 2 节；运行代码并用自己的话解释每个输出字段。

**进阶：** 扫草稿目标差对照 1−TV；朴素草稿基线画分布误差；两步条件树对照穷举与经验序列频率。速度需明确成本模型或引擎实测，非接受率本身。

**专家：** 提交带种子、配置、基线、结果表、反例和限制的实验报告；解释该方法何时会失效，以及生产中需要哪些观测与回退机制。模拟数据不代表生产实测。

### 习题参考答案与验收方法

<details><summary>入门：解释手算例子及图表</summary>

p=[.8,.2]、q=[.5,.5]，拒绝 .3 全给 token 0。 接受率等于 sum min(p,q)=1−TV，不是硬件加速。

</details>

<details><summary>进阶与专家：参考推导、实现方向和实验设计</summary>

q=[0,1] 提议 1 接受 .2，拒绝必抽 0，所以 p₀=.8。两步按接受前缀条件化两模型，对照精确序列概率乘积。延迟需草稿、目标成本与批处理。

原始编程练习的完整实现见 [solution.py](solution.py)，研究实验的可运行参考见 [research.py](research.py)。开放研究题提供参考设计，不声称所有扩展代码或实测均已完成。

</details>

## 7. 自测与下一步

能说明输入、状态、输出和终止条件吗？能解释第 2 节反例为何发生吗？能写一条新的断言，并展示它在错误实现下失败吗？继续完成 [原始实验](exercise.py) 并阅读 [参考实现](solution.py)，再回到 [进阶讲义](DEEP_DIVE.zh-CN.md)。
