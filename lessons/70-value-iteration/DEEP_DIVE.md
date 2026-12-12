# Bellman contraction and stopping criteria

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

For finite discounted MDP, T(V)(s)=max_a ΣP(s'|s,a)[r+γV(s')]. Max and expectation imply sup-norm contraction ||T(V)−T(W)||∞≤γ||V−W||∞ for γ<1; fixed-point iteration converges. Residual δ=||T(V)−V||∞ bounds value error by δ/(1−γ). Policy extraction requires action values and tie policy; terminals have explicit zero continuation.

## 2. Worked counterexample

One state self-loop reward1,γ=.9: V*=10; V_0=0,V_k=10(1−.9^k). At k10≈6.513, residual≈.349, bound≈3.487. Near γ=1 convergence slows.

## 3. Layered experiment and research

Compare synchronous and in-place updates on known chain/grid MDP, verify residual bound against exact solution. Sweep γ and stopping tolerances; report iterations, Bellman backups, policy agreement. Test terminal and unreachable states; explain undiscounted case requires different conditions.

Complete the original [exercise](exercise.py) with `python scripts/check.py 70-value-iteration --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.
