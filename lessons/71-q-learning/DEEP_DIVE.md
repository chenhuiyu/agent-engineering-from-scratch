# Off-policy TD targets and exploration

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

Q-learning update Q←Q+α[r+γ max_a Q(s',a)−Q]; SARSA uses sampled next action under behavior policy. Off-policy Q target differs from exploratory behavior. Convergence in tabular stationary MDP needs sufficient visits and suitable step sizes; max over noisy estimates can overestimate, motivating Double Q. True terminal zeroes continuation; truncation may bootstrap.

## 2. Worked counterexample

Q=2, r=1,γ=.9,max next=4,α=.5 ⇒ target4.6,new3.3. Terminal target1,new1.5. Using exploratory next Q=0 gives SARSA target1.

## 3. Layered experiment and research

Train tabular Q and SARSA in small stochastic grid with same exploration schedules/seeds. Report reward, visits, Q error vs known optimal and unsafe-path frequency in simulated environment. Add Double Q on noisy zero-mean actions to inspect max bias.

Complete the original [exercise](exercise.py) with `python scripts/check.py 71-q-learning --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** Q(s,a)=2, reward1, maxQnext=4, γ=.9, α=.5. New Q? If terminal?

<details><summary>Reference answer</summary>

Target=1+3.6=4.6, update=2+.5×2.6=3.3. Terminal target=1, Q=1.5. Bootstrapping across terminal leaks rewards from another episode. Exploration affects data coverage.

</details>

**Reference research design**

Use small gridworld with value-iteration oracle. Sweep learning rate, ε-greedy and seeds; record visits, return and Q error, terminal masking and stochastic rewards. Separate exploration policy from greedy evaluation, compare fixed vs decaying schedules, and avoid claiming general neural RL convergence.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
