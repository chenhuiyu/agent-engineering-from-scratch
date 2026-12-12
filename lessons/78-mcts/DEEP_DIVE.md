# UCT exploration and delayed reward backup

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

MCTS iterates selection, expansion, rollout and backup. UCT score Q(s,a)+c sqrt(log N(s)/N(s,a)) balances empirical return and exploration. Unvisited children require expansion; backup stores visit counts and return sums on the selected path, not every rollout node. A deterministic single-player tree is simpler than stochastic/adversarial state dynamics. Cycles, terminal rewards and perspective changes need explicit modeling.

## 2. Worked counterexample

At parent N=100, child A mean .8,n=90 and B .6,n=10, with c=√2 indices≈1.120 and1.560, explore B. A branch with poor immediate reward can conceal high terminal reward; greedy misses it.

## 3. Layered experiment and research

Build balanced and deceptive trees with exact terminal-optimal branch; compare random rollout, greedy heuristic and UCT at equal simulated environment calls. Sweep c and budget across seeds; report root visit distribution, reward, oracle gap and memory. Add stochastic terminal samples and explain uncertainty.

Complete the original [exercise](exercise.py) with `python scripts/check.py 78-mcts --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** Parent N=100, A mean .8,n90, B mean .6,n10. UCT bonus sqrt(2ln100/n), which selected?

<details><summary>Reference answer</summary>

A≈1.12, B≈1.56, so B. Lower empirical mean can be worth exploring. A deterministic terminal tree needs only one perspective; zero-sum adversarial backup must handle whose turn/value is represented.

</details>

**Reference research design**

Create deceptive finite trees with exact optimal terminal branch. Compare random rollout, greedy and UCT at equal simulated calls over seeds. Sweep exploration constant, report reward, oracle gap and visits. Add stochastic terminal rewards and distinguish planning simulation from actual model reasoning.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
