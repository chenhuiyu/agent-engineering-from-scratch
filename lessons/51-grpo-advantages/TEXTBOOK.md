# GRPO: learn from the relative quality of answers

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**First pass: sections 1–4 and one small change. Second pass: sections 5–7 and a full research experiment.**

## 1. Start with the problem

Ask the same math question four times. Three answers are wrong and one is correct. Instead of needing a separate value model to estimate expected reward, group-relative methods can compare the answers against their own group. A reward is a number from a verifier; advantage tells the optimizer how good an answer was relative to peers.

![Zero-signal groups (%)](../../docs/diagrams/textbook/51-concept.svg)

**Figure 51.1.** Group normalization compares peers rather than absolute quality.

## 2. Predict on paper

For [0,0,0,1], μ=.25 and σ=sqrt(.1875)≈.433. Wrong answers have −.577; correct answer has 1.732. For [1,1,1,1], all advantages are zero even though absolute task success is perfect. This is why learning signal and task quality are distinct.

![Zero-signal groups (%)](../../docs/diagrams/textbook/51-worked.svg)

**Figure 51.2.** All-correct and all-wrong groups both have zero relative advantages.

## 3. Run from scratch

No API key or GPU is needed. From the repository root:

```bash
python lessons/51-grpo-advantages/research.py
```

Or [run the notebook in Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/51-grpo-advantages/research.ipynb). Run the original, save output, change one variable and compare. Here is the complete teaching code:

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

![Zero-signal groups (%)](../../docs/diagrams/textbook/51-quantitative.svg)

**Figure 51.3.** Analytic p^G+(1−p)^G under independent Bernoulli rewards, not LLM training uplift.

## 4. Walk through the code

statistics.pstdev divides by G, not G−1. rng.random gives a uniform draw, threshold p makes a Bernoulli outcome. min==max detects all-equal groups without floating-point variance. The experiment counts them and compares to the exact independent formula; it does not simulate a real LLM learning trajectory.

## 5. Mathematics and engineering depth

For rewards r_i, mean μ=Σr_i/G and population variance σ²=Σ(r_i−μ)²/G. Normalize A_i=(r_i−μ)/(σ+ε), so ΣA_i≈0. If all rewards equal, σ=0 and advantages are zero. For iid Bernoulli rewards with success p, probability of an uninformative group is p^G+(1−p)^G. Increasing G decreases this probability for 0<p<1 but increases rollout cost. This experiment covers advantage normalization only; full GRPO also includes a policy objective, masking, clipping and reference regularization.

## 6. Three levels of practice

**Beginner:** Calculate the example before looking at output, then explain every output field in your own words.

**Intermediate:** Try p=.01 and fixed total rollout budget. Compare increasing group size versus more independent prompts. Introduce a shared latent reward outcome to make completions correlated, and show formula failure. Implement RLOO and compare frozen-policy gradient estimates using lesson 52; separate prompt-level and token-level weights.

**Expert:** Submit an experiment report containing seeds, configuration, baseline, results table, counterexample and limitations. Explain failure modes, production observability and fallback; synthetic results are not production measurements.

### Worked answers and acceptance criteria

<details><summary>Beginner: explain the example and figure</summary>

All-correct and all-wrong groups both have zero relative advantages. Analytic p^G+(1−p)^G under independent Bernoulli rewards, not LLM training uplift.

</details>

<details><summary>Intermediate and expert: reference derivation and experimental design</summary>

p=.01,G=16 gives about .8515 zero-signal probability. Fixed rollout budget B yields B/G groups. Shared latent outcome forcing agreement gives probability 1. RLOO subtracts mean of other G−1 rewards, scaling centered numerator by G/(G−1).

The original coding answer is [solution.py](solution.py); [research.py](research.py) provides the executable research baseline. Open research tasks have reference designs, not a claim that every extension was implemented or measured.

</details>

## 7. Self-check and next step

Can you explain inputs, state, outputs and termination? Can you explain the worked counterexample? Can you add a new assertion and show it fails on an incorrect implementation? Complete the [original exercise](exercise.py), review the [reference](solution.py) and return to the [deep dive](DEEP_DIVE.md).
