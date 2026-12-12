# 上下文窗口：把有限空间分给有用信息

[English](TEXTBOOK.md) · [基础讲义](README.zh-CN.md) · [进阶研读](DEEP_DIVE.zh-CN.md) · [零基础入口](../../textbook/START.zh-CN.md)

**第一遍：读 1–4 节，做一个小改动。第二遍：读 5–7 节，做完整研究实验。**

## 1. 先理解问题

Token 是模型处理文本的单位，上下文窗口给指令、历史、证据和输出一个有限预算。文字多不等于有用。先想象行李箱：物品有体积和价值，有些必须一起装。

![教学效用](../../docs/diagrams/textbook/08-concept.zh-CN.svg)

**图 8.1.** 可选证据排序前扣除必要输入及输出预留。

## 2. 纸笔预测

预算10，A 成本6效用12，B/C 各成本5效用9。比率 12/6>9/5，贪心先 A 剩4装不下；精确选 B+C 得18。数值反例不代表某 LLM 回答好50%。

![教学效用](../../docs/diagrams/textbook/08-worked.zh-CN.svg)

**图 8.2.** 预算 10：贪心选 A，精确算法选 B+C。DP 倒序避免重复选择。

## 3. 从零运行

无需 API Key 或 GPU。在仓库根目录运行：

```bash
python lessons/08-context-engineering/research.py
```

也可以 [在 Colab 运行 Notebook](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/08-context-engineering/research.ipynb)。先运行原版，保存输出；改变一个变量，再比较。以下是完整教学代码：

```python
import itertools,random,statistics

def greedy(items,budget):
    selected=[]
    for name,c,v in sorted(items,key=lambda x:(-x[2]/x[1],x[0])):
        if c<=budget:
            selected.append((name,c,v))
            budget-=c
    return sum(x[2] for x in selected),[x[0] for x in selected]

def exact(items,budget):
    dp=[(0,()) for _ in range(budget+1)]
    for name,c,v in items:
        for b in range(budget,c-1,-1):
            candidate=(dp[b-c][0]+v,dp[b-c][1]+(name,))
            if candidate[0]>dp[b][0]:dp[b]=candidate
    return dp[budget][0],list(dp[budget][1])

def experiment():
    example=[("A",6,12),("B",5,9),("C",5,9)]
    rng=random.Random(42)
    gaps=[]
    for _ in range(100):
        items=[(str(i),rng.randint(1,10),rng.randint(1,20)) for i in range(12)]
        g=greedy(items,20)[0]
        e=exact(items,20)[0]
        gaps.append(e-g)
    return {"example_greedy":greedy(example,10),
            "example_exact":exact(example,10),
            "mean_utility_gap":statistics.mean(gaps),"nonoptimal_cases":sum(g>0 for g in gaps)}

def verify():
    r=experiment()
    assert r["example_greedy"][0]==12 and r["example_exact"][0]==18
    items=[("x",2,3),("y",3,5),("z",4,7)]
    for b in range(10):
        brute=max(sum(x[2] for x in group) for k in range(4)
                  for group in itertools.combinations(items,k) if sum(x[1] for x in group)<=b)
        assert exact(items,b)[0]==brute
verify()
print(experiment())
```

![教学效用](../../docs/diagrams/textbook/08-quantitative.zh-CN.svg)

**图 8.3.** 相同预算下的人工效用，非模型准确率。

## 4. 逐段解释代码

贪心按单位成本效用排序；dp[b] 存容量 b 最优价值和名字。逆序是关键，正序会重复选同物；成本2效用3单项、容量4 必须3而非6。实验生成可加效用，不是模型实测效用。

## 5. 深入数学与工程原理

可选 i 成本 c_i、效用 v_i，选 x_i∈{0,1} 最大化 Σv_i x_i，限制 Σc_i x_i≤B。总预算先减必要指令、输出预留。DP D[i,b]=max(D[i−1,b],v_i+D[i−1,b−c_i])（可行时）给精确 0/1 背包，带回溯 O(nB) 时间空间。效用/成本贪心快却不保证最优。真实效用未知且互补证据可能非可加。

## 6. 三层练习

**入门：** 不看输出，先手算第 2 节；运行代码并用自己的话解释每个输出字段。

**进阶：** 改预算比较差距；加必选指令及输出预留，装不下拒绝。加入 B 依 D 对照94课；可选固定 tokenizer 计实际 token，独立评价答案准确。

**专家：** 提交带种子、配置、基线、结果表、反例和限制的实验报告；解释该方法何时会失效，以及生产中需要哪些观测与回退机制。模拟数据不代表生产实测。

### 习题参考答案与验收方法

<details><summary>入门：解释手算例子及图表</summary>

预算 10：贪心选 A，精确算法选 B+C。DP 倒序避免重复选择。 相同预算下的人工效用，非模型准确率。

</details>

<details><summary>进阶与专家：参考推导、实现方向和实验设计</summary>

预算 11 可选 A+B=21；预算 4 无项可装。总 16 减必选 4、输出 2 剩 10。B 依赖 D 时 D 仅计一次且越权则拒。小样本穷举作 oracle，回答质量独立测。

原始编程练习的完整实现见 [solution.py](solution.py)，研究实验的可运行参考见 [research.py](research.py)。开放研究题提供参考设计，不声称所有扩展代码或实测均已完成。

</details>

## 7. 自测与下一步

能说明输入、状态、输出和终止条件吗？能解释第 2 节反例为何发生吗？能写一条新的断言，并展示它在错误实现下失败吗？继续完成 [原始实验](exercise.py) 并阅读 [参考实现](solution.py)，再回到 [进阶讲义](DEEP_DIVE.zh-CN.md)。
