# Context windows as a packing problem

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**First pass: sections 1–4 and one small change. Second pass: sections 5–7 and a full research experiment.**

## 1. Start with the problem

A token is a unit of text processed by a model. Its context window is a finite budget for instructions, conversation, evidence and output. More text is not automatically more useful. Start with a suitcase: items have sizes and usefulness, and some must be packed together.

![Teaching utility](../../docs/diagrams/textbook/08-concept.svg)

**Figure 8.1.** Subtract mandatory input and output reserve before ranking optional evidence.

## 2. Predict on paper

Budget10, A costs6 and gives12, B and C each cost5 and give9. Greedy chooses A first because 12/6>9/5, leaving four units unusable. Exact search chooses B+C for value18. This is a numerical counterexample, not a claim that a particular LLM will answer 50% better.

![Teaching utility](../../docs/diagrams/textbook/08-worked.svg)

**Figure 8.2.** Budget 10: greedy picks A, exact chooses B+C. Descending DP prevents item reuse.

## 3. Run from scratch

No API key or GPU is needed. From the repository root:

```bash
python lessons/08-context-engineering/research.py
```

Or [run the notebook in Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/08-context-engineering/research.ipynb). Run the original, save output, change one variable and compare. Here is the complete teaching code:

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

![Teaching utility](../../docs/diagrams/textbook/08-quantitative.svg)

**Figure 8.3.** Artificial utility under an identical budget, not model answer accuracy.

## 4. Walk through the code

The greedy sort ranks usefulness per cost. dp[b] stores best value and names for capacity b. The descending loop is essential: ascending order would allow the same item to be chosen repeatedly. For example one item with cost2/value3 and capacity4 must have value3, not6. The experiment uses generated additive utilities, not measured model usefulness.

## 5. Mathematics and engineering depth

For each optional item i with cost c_i and utility v_i, choose x_i in {0,1} to maximize Σv_i x_i subject to Σc_i x_i≤B. Mandatory instructions and output reserve must be subtracted from the total first. Dynamic programming D[i,b]=max(D[i−1,b],v_i+D[i−1,b−c_i]) when feasible gives exact 0/1 knapsack in O(nB) time and space with reconstruction. A greedy value/cost ratio is faster but not generally optimal. Real utility is unknown and may be non-additive because evidence is complementary.

## 6. Three levels of practice

**Beginner:** Calculate the example before looking at output, then explain every output field in your own words.

**Intermediate:** Change the token budget and compare gaps. Add a mandatory instruction cost and reserved output; reject if either cannot fit. Then add a dependency B requires D, and compare with lesson 94. Estimate actual tokens using a pinned tokenizer in an optional extension; evaluate answer accuracy separately.

**Expert:** Submit an experiment report containing seeds, configuration, baseline, results table, counterexample and limitations. Explain failure modes, production observability and fallback; synthetic results are not production measurements.

### Worked answers and acceptance criteria

<details><summary>Beginner: explain the example and figure</summary>

Budget 10: greedy picks A, exact chooses B+C. Descending DP prevents item reuse. Artificial utility under an identical budget, not model answer accuracy.

</details>

<details><summary>Intermediate and expert: reference derivation and experimental design</summary>

Budget 11 permits A+B=21; budget 4 fits none. If total is 16, mandatory 4 and output 2, optional budget is 10. For B requiring D, charge D once and reject if D is unauthorized. Compare exhaustive oracle on small sets, answer quality separately.

The original coding answer is [solution.py](solution.py); [research.py](research.py) provides the executable research baseline. Open research tasks have reference designs, not a claim that every extension was implemented or measured.

</details>

## 7. Self-check and next step

Can you explain inputs, state, outputs and termination? Can you explain the worked counterexample? Can you add a new assertion and show it fails on an incorrect implementation? Complete the [original exercise](exercise.py), review the [reference](solution.py) and return to the [deep dive](DEEP_DIVE.md).
