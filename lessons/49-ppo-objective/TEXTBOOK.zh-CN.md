# PPO：为什么裁剪取决于动作是好是坏

[English](TEXTBOOK.md) · [基础讲义](README.zh-CN.md) · [进阶研读](DEEP_DIVE.zh-CN.md) · [零基础入口](../../textbook/START.zh-CN.md)

**第一遍：读 1–4 节，做一个小改动。第二遍：读 5–7 节，做完整研究实验。**

## 1. 先理解问题

策略就是动作的概率分布；优势是动作相对参考期望好或坏多少的带符号估计。训练提高有益动作概率、降低有害动作概率。PPO 限制一次更新改变概率过多的激励，不是硬性禁止一切大变化。

![替代目标](../../docs/diagrams/textbook/49-concept.zh-CN.svg)

**图 49.1.** 裁剪改变激励而非参数硬约束。

## 2. 纸笔预测

ε=.2、r=1.5、A=2，朴素3裁剪2.4；A=−2 时 −3 小于 −2.4，目标仍−3；r=.5,A=−2 时−1.6。运行前手算四种符号与边界。

![替代目标](../../docs/diagrams/textbook/49-worked.zh-CN.svg)

**图 49.2.** 乘负优势翻转不等号，min 取保守目标。

## 3. 从零运行

无需 API Key 或 GPU。在仓库根目录运行：

```bash
python lessons/49-ppo-objective/research.py
```

也可以 [在 Colab 运行 Notebook](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/49-ppo-objective/research.ipynb)。先运行原版，保存输出；改变一个变量，再比较。以下是完整教学代码：

```python
import math

def objective(r,a,eps):
    return min(r*a,max(1-eps,min(1+eps,r))*a)

def derivative(r,a,eps,h=1e-5):
    return (objective(r+h,a,eps)-objective(r-h,a,eps))/(2*h)

def experiment():
    grid=[i/10 for i in range(1,21)]
    return {"curves":[{"r":r,"positive":objective(r,1,.2),
              "negative":objective(r,-1,.2)} for r in grid],
            "slopes":{"good_far":derivative(1.5,1,.2),
                      "bad_far":derivative(.5,-1,.2),
                      "good_near":derivative(1,1,.2),
                      "bad_near":derivative(1,-1,.2)}}

def verify():
    assert math.isclose(objective(1.5,2,.2),2.4)
    assert math.isclose(objective(.5,-2,.2),-1.6)
    assert math.isclose(objective(1.5,-2,.2),-3)
    r=experiment()["slopes"]
    assert abs(r["good_far"])<1e-9 and abs(r["bad_far"])<1e-9
    assert math.isclose(r["good_near"],1,abs_tol=1e-8)
    assert math.isclose(r["bad_near"],-1,abs_tol=1e-8)
verify()
print(experiment())
```

![替代目标](../../docs/diagrams/textbook/49-quantitative.zh-CN.svg)

**图 49.3.** ε=.2、A=±1 的解析曲线，非训练实验。

## 4. 逐段解释代码

max/min 实现裁剪；derivative 两邻点近似斜率，折点无唯一导数。曲线保存 r 及双符号目标，可选绘图。单样本平台不代表全部模型参数停止变化。

## 5. 深入数学与工程原理

r=π_new/π_old。A>0 时目标 min(rA,clip(r)A) 在 1+ε 下为 rA、上为平台；A<0 时在 1−ε 下为平台、上为 rA。乘负 A 翻不等号，min 关键。目标最大化，优化器最小化需取负。对 r 分段线性，边界不可微，非 KL 硬界。完整 PPO 还含 rollout、旧 log 概率、价值和熵。

## 6. 三层练习

**入门：** 不看输出，先手算第 2 节；运行代码并用自己的话解释每个输出字段。

**进阶：** 改 ε=.1/.4 预测平台起点；比率改 exp(new_logp−old_logp)，测稳定及旧概率零假设；玩具 Bernoulli 更新比较多 epoch 奖励、KL、裁剪比例，未含 rollout/value/优化不称完整 PPO。

**专家：** 提交带种子、配置、基线、结果表、反例和限制的实验报告；解释该方法何时会失效，以及生产中需要哪些观测与回退机制。模拟数据不代表生产实测。

### 习题参考答案与验收方法

<details><summary>入门：解释手算例子及图表</summary>

乘负优势翻转不等号，min 取保守目标。 ε=.2、A=±1 的解析曲线，非训练实验。

</details>

<details><summary>进阶与专家：参考推导、实现方向和实验设计</summary>

ε=.1 阈值 .9/1.1，ε=.4 为 .6/1.4。旧概率正时用 exp(new_logp−old_logp)。单样本平台不限制 KL。冻结 rollout 旧 log 概率，比回报、KL、裁剪比例；缺 rollout/value/优化器非完整 PPO。

原始编程练习的完整实现见 [solution.py](solution.py)，研究实验的可运行参考见 [research.py](research.py)。开放研究题提供参考设计，不声称所有扩展代码或实测均已完成。

</details>

## 7. 自测与下一步

能说明输入、状态、输出和终止条件吗？能解释第 2 节反例为何发生吗？能写一条新的断言，并展示它在错误实现下失败吗？继续完成 [原始实验](exercise.py) 并阅读 [参考实现](solution.py)，再回到 [进阶讲义](DEEP_DIVE.zh-CN.md)。
