# Order statistics and verifier selection bias

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

If candidates are independent and each correct with probability p, oracle success with N candidates is 1−(1−p)^N. A real verifier selects by noisy score, not oracle labels. Selection increases the maximum observed score even when true quality does not improve; the winner's curse grows with noise and N. Report verifier regret relative to oracle, not just sampled reward. The model's own confidence can share its errors.

## 2. Worked counterexample

p=.3,N=4: oracle=.7599, but a verifier always selecting first remains .3. A verifier that scores verbosity can prefer long incorrect answers even when concise correct candidates exist.

## 3. Layered experiment and research

Simulate binary labels and noisy verifier scores at fixed candidate pools; compare first, random, majority and best-of-N with oracle upper bound. Sweep noise and N; report verified accuracy, regret, generated tokens and selection overhead. Fit verifier only on dev, retain test pool frozen.

Complete the original [exercise](exercise.py) with `python scripts/check.py 76-best-of-n --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.
