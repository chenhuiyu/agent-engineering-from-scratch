# GRPO：从一组答案的相对好坏学习

[English](TEXTBOOK.md) · [基础讲义](README.zh-CN.md) · [进阶研读](DEEP_DIVE.zh-CN.md) · [零基础入口](../../textbook/START.zh-CN.md)

**第一遍：读 1–4 节，做一个小改动。第二遍：读 5–7 节，做完整研究实验。**

## 1. 先理解问题

同一数学题问四次，三错一对。组相对方法可以让回答和同组对比，而不是先用单独价值模型估计期望奖励。Reward 是验证器给的数，Advantage 表示相对同伴好多少。

![零信号组比例 (%)](../../docs/diagrams/textbook/51-concept.zh-CN.svg)

**图 51.1.** 组归一化比较同伴而非绝对质量。

## 2. 纸笔预测

[0,0,0,1] 的 μ=.25、σ=sqrt(.1875)≈.433，错答−.577、对答1.732。[1,1,1,1] 全零优势但任务全对，因此学习信号与质量不同。

![零信号组比例 (%)](../../docs/diagrams/textbook/51-worked.zh-CN.svg)

**图 51.2.** 全对或全错组的相对优势均为零。

## 3. 从零运行

无需 API Key 或 GPU。在仓库根目录运行：

```bash
python lessons/51-grpo-advantages/research.py
```

也可以 [在 Colab 运行 Notebook](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/51-grpo-advantages/research.ipynb)。先运行原版，保存输出；改变一个变量，再比较。以下是完整教学代码：

```python
import random,statistics,math

def advantages(rewards):
    m=statistics.mean(rewards)
    s=statistics.pstdev(rewards)
    return [(r-m)/(s+1e-8) for r in rewards]

def experiment():
    rng=random.Random(42)
    rows=[]
    for p in (.1,.5,.9):
        for g in (2,4,8,16):
            zero=0
            trials=4000
            for _ in range(trials):
                r=[int(rng.random()<p) for _ in range(g)]
                zero+=int(min(r)==max(r))
            rows.append({"p":p,"group":g,"observed_zero":zero/trials,
                         "expected_zero":p**g+(1-p)**g,"rollouts":trials*g})
    return {"example":advantages([0,0,0,1]),"rows":rows}

def verify():
    assert abs(sum(advantages([0,0,0,1])))<1e-8
    assert advantages([1,1,1,1])==[0,0,0,0]
    for row in experiment()["rows"]:
        assert abs(row["observed_zero"]-row["expected_zero"])<.04
verify()
print(experiment())
```

![零信号组比例 (%)](../../docs/diagrams/textbook/51-quantitative.zh-CN.svg)

**图 51.3.** 独立 Bernoulli 奖励下解析 p^G+(1−p)^G，非 LLM 训练收益。

## 4. 逐段解释代码

pstdev 除 G 非 G−1；随机均匀数小于 p 形成 Bernoulli；min==max 无需浮点方差检测全同。比较计数和独立公式，不模拟真实 LLM 学习轨迹。

## 5. 深入数学与工程原理

奖励均值 μ=Σr_i/G，总体方差 σ²=Σ(r_i−μ)²/G，A_i=(r_i−μ)/(σ+ε)，优势和约零。全同奖励 σ=0，优势零。独立 Bernoulli 成功 p 时无信息组概率 p^G+(1−p)^G。0<p<1 增 G 降该概率但增 rollout 成本。这里只研究优势，完整 GRPO 含策略目标、Mask、裁剪及参考正则。

## 6. 三层练习

**入门：** 不看输出，先手算第 2 节；运行代码并用自己的话解释每个输出字段。

**进阶：** 试 p=.01 与固定总 rollout；比较组变大与更多独立 Prompt。加共享潜变量令回答相关，展示公式失效。实现 RLOO，结合52课比较冻结策略梯度，区分 Prompt/Token 权重。

**专家：** 提交带种子、配置、基线、结果表、反例和限制的实验报告；解释该方法何时会失效，以及生产中需要哪些观测与回退机制。模拟数据不代表生产实测。

### 习题参考答案与验收方法

<details><summary>入门：解释手算例子及图表</summary>

全对或全错组的相对优势均为零。 独立 Bernoulli 奖励下解析 p^G+(1−p)^G，非 LLM 训练收益。

</details>

<details><summary>进阶与专家：参考推导、实现方向和实验设计</summary>

p=.01,G=16 零信号约 .8515。固定预算 B 有 B/G 组。共享潜变量令结果完全一致时概率为 1。RLOO 减其他 G−1 奖励均值，中心分子乘 G/(G−1)。

原始编程练习的完整实现见 [solution.py](solution.py)，研究实验的可运行参考见 [research.py](research.py)。开放研究题提供参考设计，不声称所有扩展代码或实测均已完成。

</details>

## 7. 自测与下一步

能说明输入、状态、输出和终止条件吗？能解释第 2 节反例为何发生吗？能写一条新的断言，并展示它在错误实现下失败吗？继续完成 [原始实验](exercise.py) 并阅读 [参考实现](solution.py)，再回到 [进阶讲义](DEEP_DIVE.zh-CN.md)。
