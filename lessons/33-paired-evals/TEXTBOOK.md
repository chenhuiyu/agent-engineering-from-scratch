# How to tell whether an agent actually improved

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**First pass: sections 1–4 and one small change. Second pass: sections 5–7 and a full research experiment.**

## 1. Start with the problem

You changed a prompt and the new agent solves 82 out of 100 questions, while the old one solves 80. Is it better? Not necessarily. We need to know whether the same questions improved, how noisy the estimate is and whether the tasks represent future use. A confidence interval is a statement about an estimation procedure under assumptions, not a guarantee for one deployment.

## 2. Predict on paper

Old [1,1,0,0], new [1,0,1,1] gives differences [0,-1,1,1] and mean .25. One old success regressed, two old failures improved. A report only saying +25 points would conceal the regression. The next experiment uses 100 artificial tasks with correlated results.

## 3. Run from scratch

No API key or GPU is needed. From the repository root:

```bash
python lessons/33-paired-evals/research.py
```

Or [run the notebook in Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/33-paired-evals/research.ipynb). Run the original, save output, change one variable and compare. Here is the complete teaching code:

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

## 4. Walk through the code

rng.choices samples indices with replacement; duplicates are expected. The paired branch reuses the same index list for old and new. Each bootstrap trial measures a mean, then sorting approximates the interval. The independent branch is deliberately a wrong comparison for paired tasks. We report both to show why the choice matters.

## 5. Mathematics and engineering depth

For paired scores, d_i=b_i−a_i. The mean delta is Σd_i/n. Its variance is Var(B−A)=Var(B)+Var(A)−2Cov(A,B) at the independent-task level. A paired bootstrap resamples the indices of both scores together; an independent bootstrap breaks this covariance. The percentile interval takes empirical 2.5th and 97.5th percentiles of bootstrap means. Grouped tasks require resampling independent groups; small samples and rare events need extra caution.

## 6. Three levels of practice

**Beginner:** Calculate the example before looking at output, then explain every output field in your own words.

**Intermediate:** Change overlap while holding both marginal accuracies fixed. Compare interval width. Add user IDs, simulate five paraphrases per user and bootstrap users rather than rows. For an actual benchmark freeze prompt, model, evaluator, task IDs and minimum meaningful improvement before evaluating. Do not interpret an interval containing zero as proof of equivalence.

**Expert:** Submit an experiment report containing seeds, configuration, baseline, results table, counterexample and limitations. Explain failure modes, production observability and fallback; synthetic results are not production measurements.

## 7. Self-check and next step

Can you explain inputs, state, outputs and termination? Can you explain the worked counterexample? Can you add a new assertion and show it fails on an incorrect implementation? Complete the [original exercise](exercise.py), review the [reference](solution.py) and return to the [deep dive](DEEP_DIVE.md).
