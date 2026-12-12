# Speculative decoding: why a draft can be wrong without biasing the target

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**First pass: sections 1–4 and one small change. Second pass: sections 5–7 and a full research experiment.**

## 1. Start with the problem

A small draft model can propose tokens faster than a large target model. Simply accepting its guesses would change the target's distribution. Speculative sampling instead uses a correction step. We start with a two-sided coin and show exactly how accepted and rejected mass add up.

![Theoretical acceptance](../../docs/diagrams/textbook/57-concept.svg)

**Figure 57.1.** Correction preserves target despite draft mismatch.

## 2. Predict on paper

p=[.8,.2],q=[.5,.5]. Token0 always accepted when proposed; token1 accepted with probability .4. Accepted masses .5,.2; rejected mass .3 must go entirely to token0. Final masses .8,.2. Without correction the output stays .5,.5.

![Theoretical acceptance](../../docs/diagrams/textbook/57-worked.svg)

**Figure 57.2.** p=[.8,.2], q=[.5,.5]; all rejected .3 mass goes to token 0.

## 3. Run from scratch

No API key or GPU is needed. From the repository root:

```bash
python lessons/57-speculative-sampling/research.py
```

Or [run the notebook in Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/57-speculative-sampling/research.ipynb). Run the original, save output, change one variable and compare. Here is the complete teaching code:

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

![Theoretical acceptance](../../docs/diagrams/textbook/57-quantitative.svg)

**Figure 57.3.** Acceptance equals sum min(p,q)=1−TV, not hardware speedup.

## 4. Walk through the code

draw maps a uniform number into cumulative mass intervals; weights need not sum to one. sample computes the acceptance probability of the proposed token; q[x] is positive because draw selected it. On rejection the residual is unnormalized and draw normalizes implicitly. The returned bool tracks acceptance separately from correctness, which is not defined for arbitrary tokens.

## 5. Mathematics and engineering depth

Let target p(x), draft q(x). Sample x from q, accept with probability min(1,p(x)/q(x)). For q(x)>0 the accepted probability mass is min(p(x),q(x)); if q=0 no proposal occurs. Total rejection R=1−Σmin(p,q), equal to total variation distance. On rejection draw y from residual max(p(y)−q(y),0)/R. Final mass at y is min(p(y),q(y))+max(p(y)−q(y),0)=p(y). For R=0 rejection never occurs. Multi-token speculative decoding conditions both distributions on the accepted prefix, verifies draft blocks and accounts for the bonus token; our one-token experiment isolates the proof.

## 6. Three levels of practice

**Beginner:** Calculate the example before looking at output, then explain every output field in your own words.

**Intermediate:** Vary the draft-target gap and compare observed acceptance to 1−TV. Implement naive draft sampling as a baseline and plot distribution error. Extend to a two-step conditional probability tree and compare enumeration with empirical sequence frequencies. Estimate speed only with an explicit draft/target cost model or measured engine, not acceptance alone.

**Expert:** Submit an experiment report containing seeds, configuration, baseline, results table, counterexample and limitations. Explain failure modes, production observability and fallback; synthetic results are not production measurements.

### Worked answers and acceptance criteria

<details><summary>Beginner: explain the example and figure</summary>

p=[.8,.2], q=[.5,.5]; all rejected .3 mass goes to token 0. Acceptance equals sum min(p,q)=1−TV, not hardware speedup.

</details>

<details><summary>Intermediate and expert: reference derivation and experimental design</summary>

q=[0,1] proposes token 1 and accepts .2; rejection always yields token 0, so p₀=.8. For two steps condition both models on accepted prefix; compare sequence frequencies to exact product. Include draft/target costs and batching for latency.

The original coding answer is [solution.py](solution.py); [research.py](research.py) provides the executable research baseline. Open research tasks have reference designs, not a claim that every extension was implemented or measured.

</details>

## 7. Self-check and next step

Can you explain inputs, state, outputs and termination? Can you explain the worked counterexample? Can you add a new assertion and show it fails on an incorrect implementation? Complete the [original exercise](exercise.py), review the [reference](solution.py) and return to the [deep dive](DEEP_DIVE.md).
