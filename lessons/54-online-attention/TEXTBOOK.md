# Online attention: calculate a weighted average without overflow

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**First pass: sections 1–4 and one small change. Second pass: sections 5–7 and a full research experiment.**

## 1. Start with the problem

Attention lets a query combine information from several values. A score tells us how relevant each value is, and softmax turns scores into weights that sum to one. Imagine choosing how much to listen to each source. We will use a single query and scalar values first, then derive the state used in tiled attention.

![Normalized softmax weights](../../docs/diagrams/textbook/54-concept.svg)

**Figure 54.1.** Subtract maximum; shared exponential factor cancels.

## 2. Predict on paper

Scores [1000,999], values [2,4]. Direct exp(1000) overflows. Shift to [0,−1], weights proportional [1,.3679], output=(2+4×.3679)/(1+.3679)≈2.538. Splitting the two values into separate blocks should produce exactly the same answer within floating-point tolerance.

![Normalized softmax weights](../../docs/diagrams/textbook/54-worked.svg)

**Figure 54.2.** Values 2,4 with stable weights 1,exp(−1) produce 2.538.

## 3. Run from scratch

No API key or GPU is needed. From the repository root:

```bash
python lessons/54-online-attention/research.py
```

Or [run the notebook in Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/54-online-attention/research.ipynb). Run the original, save output, change one variable and compare. Here is the complete teaching code:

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

![Normalized softmax weights](../../docs/diagrams/textbook/54-quantitative.svg)

**Figure 54.3.** Analytic two-token weights, not GPU speed or memory measurements.

## 4. Walk through the code

state computes a stable local maximum, denominator and numerator. merge moves two blocks onto the same exponential scale; no exponent is positive. tiled accumulates one block at a time; the input list and slicing still consume memory, so this is a scalar recurrence experiment, not an optimized memory benchmark.

## 5. Mathematics and engineering depth

For scores s_i and values v_i, output=Σexp(s_i)v_i/Σexp(s_i). Subtract m=max(s) from every exponent; numerator and denominator share exp(m), which cancels. A block stores (m,l,u), where l=Σexp(s−m),u=Σexp(s−m)v. Merge with m'=max(mA,mB), rescale each l and u by exp(m_block−m'), then add. This reconstructs the same sums in exact arithmetic and permits tree or sequential merge; floating point order may change roundoff. The state is O(value dimension), not O(number of scores); actual FlashAttention uses GPU-aware tiling and more details.

## 6. Three levels of practice

**Beginner:** Calculate the example before looking at output, then explain every output field in your own words.

**Intermediate:** Extend state to vector values and verify with full stable attention. Compare sequential, reverse and balanced tree reduction, report maximum error over random seeds. Define all-masked behavior separately. If using GPU, use a pinned framework, synchronize and report shape, dtype, warm-up and measured memory rather than inferring speed from this notebook.

**Expert:** Submit an experiment report containing seeds, configuration, baseline, results table, counterexample and limitations. Explain failure modes, production observability and fallback; synthetic results are not production measurements.

### Worked answers and acceptance criteria

<details><summary>Beginner: explain the example and figure</summary>

Values 2,4 with stable weights 1,exp(−1) produce 2.538. Analytic two-token weights, not GPU speed or memory measurements.

</details>

<details><summary>Intermediate and expert: reference derivation and experimental design</summary>

Replace scalar u with vector weighted sums; rescale every component. Compare full stable reference with sequential/reverse/tree merges using dtype tolerance. Define all-masked policy; GPU timing requires warm-up, synchronization and measured buffers.

The original coding answer is [solution.py](solution.py); [research.py](research.py) provides the executable research baseline. Open research tasks have reference designs, not a claim that every extension was implemented or measured.

</details>

## 7. Self-check and next step

Can you explain inputs, state, outputs and termination? Can you explain the worked counterexample? Can you add a new assertion and show it fails on an incorrect implementation? Complete the [original exercise](exercise.py), review the [reference](solution.py) and return to the [deep dive](DEEP_DIVE.md).
