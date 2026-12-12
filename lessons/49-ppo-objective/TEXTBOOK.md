# PPO: why clipping depends on whether an action was good

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**First pass: sections 1–4 and one small change. Second pass: sections 5–7 and a full research experiment.**

## 1. Start with the problem

A policy is a probability distribution over actions. An advantage is a signed estimate of how much better or worse an action was than a reference expectation. Training raises the probability of helpful actions and lowers harmful ones. PPO limits the incentive for a single update to change probability too far, rather than literally forbidding all large changes.

![Surrogate objective](../../docs/diagrams/textbook/49-concept.svg)

**Figure 49.1.** Clipping changes the incentive, not a hard parameter constraint.

## 2. Predict on paper

With ε=.2, r=1.5 and A=2, ordinary rA=3 but clipped surrogate=2.4. With A=−2, ordinary −3 is smaller than clipped −2.4, so the objective remains −3. At r=.5,A=−2, it is −1.6. Work the four sign/boundary combinations by hand before running.

![Surrogate objective](../../docs/diagrams/textbook/49-worked.svg)

**Figure 49.2.** Multiplication by negative advantage reverses inequalities; min chooses the pessimistic objective.

## 3. Run from scratch

No API key or GPU is needed. From the repository root:

```bash
python lessons/49-ppo-objective/research.py
```

Or [run the notebook in Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/49-ppo-objective/research.ipynb). Run the original, save output, change one variable and compare. Here is the complete teaching code:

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

![Surrogate objective](../../docs/diagrams/textbook/49-quantitative.svg)

**Figure 49.3.** Analytic curves for ε=.2 and A=±1; not a training experiment.

## 4. Walk through the code

max and min implement clipping. derivative approximates slope by two nearby function evaluations; do not compare it to a unique analytic derivative at a kink. The curves store r and both signed objectives; notebook plotting is optional. A flat objective in one sample does not imply all model parameters stop changing.

## 5. Mathematics and engineering depth

Let r=π_new(a)/π_old(a). For A>0, min(rA,clip(r)A) equals rA below 1+ε and (1+ε)A above; for A<0 it equals (1−ε)A below 1−ε and rA above. The min is essential because multiplication by a negative A reverses inequalities. Maximize this objective; minimization code negates it. It is piecewise linear in r, with nondifferentiable boundaries, and is not a hard bound on KL divergence. Full PPO adds rollout collection, old log-probabilities, value and entropy terms.

## 6. Three levels of practice

**Beginner:** Calculate the example before looking at output, then explain every output field in your own words.

**Intermediate:** Change ε to .1/.4 and predict plateau start. Replace ratio with exp(new_logp−old_logp); test stable calculations and zero old probability assumptions. Implement a tiny Bernoulli policy update, comparing reward, KL and clip fraction across epochs. Do not label this full PPO until you implement rollout, value estimation and optimization.

**Expert:** Submit an experiment report containing seeds, configuration, baseline, results table, counterexample and limitations. Explain failure modes, production observability and fallback; synthetic results are not production measurements.

### Worked answers and acceptance criteria

<details><summary>Beginner: explain the example and figure</summary>

Multiplication by negative advantage reverses inequalities; min chooses the pessimistic objective. Analytic curves for ε=.2 and A=±1; not a training experiment.

</details>

<details><summary>Intermediate and expert: reference derivation and experimental design</summary>

ε=.1 thresholds .9/1.1; ε=.4 gives .6/1.4. Use exp(new_logp−old_logp) with positive old probability. Flat per-sample objective does not bound KL. Freeze rollout old log-probs, compare reward, KL and clip fraction; not full PPO without rollout/value/optimizer.

The original coding answer is [solution.py](solution.py); [research.py](research.py) provides the executable research baseline. Open research tasks have reference designs, not a claim that every extension was implemented or measured.

</details>

## 7. Self-check and next step

Can you explain inputs, state, outputs and termination? Can you explain the worked counterexample? Can you add a new assertion and show it fails on an incorrect implementation? Complete the [original exercise](exercise.py), review the [reference](solution.py) and return to the [deep dive](DEEP_DIVE.md).
