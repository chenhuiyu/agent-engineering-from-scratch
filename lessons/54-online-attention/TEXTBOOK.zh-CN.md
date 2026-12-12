# 在线 Attention：不溢出的加权平均

[English](TEXTBOOK.md) · [基础讲义](README.zh-CN.md) · [进阶研读](DEEP_DIVE.zh-CN.md) · [零基础入口](../../textbook/START.zh-CN.md)

**第一遍：读 1–4 节，做一个小改动。第二遍：读 5–7 节，做完整研究实验。**

## 1. 先理解问题

Attention 让一个查询组合多个 Value。Score 表示相关程度，Softmax 把分数转成和为1的权重。想象分配对多个来源的注意力。先用单 Query、标量 Value，再推分块状态。

## 2. 纸笔预测

分数 [1000,999]、值 [2,4]，直接 exp(1000) 溢出；平移 [0,−1]，权比例 [1,.3679]，输出约2.538。分两块应在浮点容差内同结果。

## 3. 从零运行

无需 API Key 或 GPU。在仓库根目录运行：

```bash
python lessons/54-online-attention/research.py
```

也可以 [在 Colab 运行 Notebook](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/54-online-attention/research.ipynb)。先运行原版，保存输出；改变一个变量，再比较。以下是完整教学代码：

```python
import math,random

def state(block):
    m=max(s for s,v in block)
    return m,sum(math.exp(s-m) for s,v in block),sum(math.exp(s-m)*v for s,v in block)

def merge(a,b):
    ma,la,ua=a
    mb,lb,ub=b
    m=max(ma,mb)
    x,y=math.exp(ma-m),math.exp(mb-m)
    return m,x*la+y*lb,x*ua+y*ub

def tiled(pairs,size):
    acc=None
    for i in range(0,len(pairs),size):
        local=state(pairs[i:i+size])
        acc=local if acc is None else merge(acc,local)
    return acc[2]/acc[1]

def experiment():
    rng=random.Random(42)
    pairs=[(rng.uniform(-1000,1000),rng.uniform(-10,10)) for _ in range(1024)]
    ref=state(pairs)
    reference=ref[2]/ref[1]
    return {"worked":tiled([(1000,2),(999,4)],1),
            "reference":reference,"blocks":[{"size":b,"error":abs(tiled(pairs,b)-reference)}
            for b in (1,4,16,64,256,1024)]}

def verify():
    r=experiment()
    assert abs(r["worked"]-2.53788284273999)<1e-10
    assert all(x["error"]<1e-10 for x in r["blocks"])
    a,b,c=state([(100,2)]),state([(99,4)]),state([(101,3)])
    x,y=merge(merge(a,b),c),merge(a,merge(b,c))
    assert math.isclose(x[2]/x[1],y[2]/y[1],abs_tol=1e-12)
verify()
print(experiment())
```

## 4. 逐段解释代码

state 算局部最大、分母分子；merge 统一指数尺度，无正指数；tiled 逐块累加，输入列表和切片仍占内存，所以是标量递推实验非优化内存 Benchmark。

## 5. 深入数学与工程原理

输出=Σexp(s_i)v_i/Σexp(s_i)。每指数减 m=max(s)，分子分母共同 exp(m) 抵消。块存 (m,l,u)，l=Σexp(s−m)、u=Σexp(s−m)v。合并 m'=max(mA,mB)，各 l/u 乘 exp(m_block−m') 后相加。精确算术重构同和，可树或串合并；浮点顺序有舍入。状态 O(Value 维) 非 O(分数数)，FlashAttention 另含 GPU 分块细节。

## 6. 三层练习

**入门：** 不看输出，先手算第 2 节；运行代码并用自己的话解释每个输出字段。

**进阶：** 扩向量 Value 对照全稳定 Attention；串行、逆序、平衡树多种子最大误差。定义全 Mask；GPU 需固定框架、同步、shape/dtype/warmup 和实测内存，不从 Notebook 推速度。

**专家：** 提交带种子、配置、基线、结果表、反例和限制的实验报告；解释该方法何时会失效，以及生产中需要哪些观测与回退机制。模拟数据不代表生产实测。

## 7. 自测与下一步

能说明输入、状态、输出和终止条件吗？能解释第 2 节反例为何发生吗？能写一条新的断言，并展示它在错误实现下失败吗？继续完成 [原始实验](exercise.py) 并阅读 [参考实现](solution.py)，再回到 [进阶讲义](DEEP_DIVE.zh-CN.md)。
