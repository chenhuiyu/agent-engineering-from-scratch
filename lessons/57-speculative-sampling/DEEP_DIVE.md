# Distribution-preserving draft verification

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

Draft samples x~q, target distribution p. Accept with min(1,p(x)/q(x)); accepted mass at x=min(p,q). Rejection probability R=1−Σmin(p,q)=TV(p,q). Draw replacement from normalized positive residual (p−q)+/R if rejected; total mass becomes min(p,q)+(p−q)+=p. Autoregressive blocks need conditional distributions for each accepted prefix; acceptance is not automatically speedup.

## 2. Worked counterexample

p=[.8,.2],q=[.5,.5]: accepted mass [.5,.2], R=.3; residual mass [.3,0], replacement always token0; final [.8,.2]. If q=p, R=0 and residual sampling is never used.

## 3. Layered experiment and research

Monte Carlo compare corrected and naive draft distributions at various TV distances, report empirical frequency error and acceptance with seeds. Extend to small conditional tree and check exact output sequence law. Build cost model including draft and verify overhead; only actual engine timing supports speed claims.

Complete the original [exercise](exercise.py) with `python scripts/check.py 57-speculative-sampling --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.
