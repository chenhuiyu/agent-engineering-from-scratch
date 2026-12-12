# GRPO: learn from the relative quality of answers

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Core · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lessons 48–49, especially advantage estimation (Lesson 48) and the PPO objective (Lesson 49)

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have computed group-relative advantages by hand and in code, and you will know exactly when a group teaches the policy nothing at all. Second pass: Sections 5–9, then run the research experiment in [research.py](research.py) and change one variable at a time.

The mathematics in Sections 6 and 8 is the reason the code in Section 4 divides by the standard deviation. Read them in that order and the normalization will feel earned rather than arbitrary.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A question with four answers](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the advantages](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: why divide by the spread at all?](#chapter-section-6)
- [7. From code to geometry](#chapter-section-7)
- [8. The mathematics of group-relative advantages](#chapter-section-8)
- [9. The cost of bigger groups](#chapter-section-9)
- [10. GRPO, PPO, and RLOO](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A question with four answers

Three answers to one prompt all score 1. Why does this perfect group supply no relative learning signal?

![Three-panel example: All correct — Rewards: 1, 1, 1 — Each reward equals the group mean / All wrong — Rewards: 0, 0, 0 — Relative advantages are again zero / Mixed rewards — Rewards: 1, 0, 0 — The correct answer has positive advantage](../../docs/diagrams/textbook/51-mobile-example.svg)
**Figure 51.1.** The correct answer has positive advantage.

Imagine you are a math tutor, and a student hands you four attempts at the same problem. Three are wrong and one is right. You want the student to do more of whatever produced the right attempt and less of whatever produced the wrong ones. That is the whole training problem, stated without any machinery.

The standard machinery for it is a value model — a second network, called a **critic**, that estimates how good an answer is expected to be before seeing the result. The advantage of an answer is then its reward minus the critic's estimate. That works, but it has a cost: the critic is another network to train, another network to keep in memory, and another source of estimation error. If the critic is wrong, the advantages are wrong, and Lesson 49 already said that clipping cannot fix a wrong advantage.

GRPO asks a simpler question: if you already have four attempts at the *same* problem, why do you need a separate model to tell you what "average" means? The four attempts are their own baseline. The average of their rewards is the expectation, and the spread of their rewards is the scale. Compare each answer against its own group, and the critic disappears.

> **Key idea.** A group of answers is its own baseline. The group's mean reward says what was expected, the group's spread says what counts as a big difference, and each answer's advantage is how far it stands from its own peers. If you remember one sentence from this chapter, remember that one.

The mechanism is three lines of arithmetic — a mean, a standard deviation, and a division — and it fits in a single function. But those three lines hide two traps that confuse almost everyone the first time they meet them: a group where every answer is equally good teaches nothing at all, and dividing by the spread makes the advantages blind to how big the reward differences actually were. That is the whole chapter, stated in advance.

![Three-step pipeline from sampled responses to relative advantages](../../docs/diagrams/textbook/51-concept.svg)

**Figure 51.2.** Sample several responses to the same prompt, compute the group's mean and standard deviation, and normalize each reward into a relative advantage. The figure shows the pipeline; the group, not a separate value model, supplies the baseline.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any formula, there are five ideas. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and the division by the standard deviation will look like a typo.

### group

A group is a set of $G$ completions sampled from the same prompt. Here $G$ is the group size — the number of completions in the group — and a completion is one full answer the policy produced for that prompt. The group in this chapter's running example has $G = 4$ completions. Every quantity in this chapter is computed *within* one group, never across different prompts.

### reward

A reward, written $r_i$, is a number scoring completion $i$. Here $r_i$ is the reward of the $i$-th completion in the group, and $i$ runs from $1$ to $G$. The reward comes from a verifier or a reward model — for a math problem it might be $1$ for a correct final answer and $0$ for a wrong one; for an open-ended task it might be a continuous score.

This chapter takes the rewards as given. How to build a good reward function is a separate problem, and a bad reward function will teach the policy bad behavior no matter how the advantages are computed.

### group mean

The group mean, written $\mu$, is the average reward in the group. In symbols, $\mu = \frac{1}{G}\sum_{i=1}^{G} r_i$, where $G$ is the group size, $r_i$ is the reward of completion $i$, and $\sum_{i=1}^{G}$ means "add up over all $G$ completions". The mean is the group's own expectation: it says what an average answer to this prompt scored.

### group standard deviation

The group standard deviation, written $\sigma$, measures how spread out the rewards are around the mean. In symbols, $\sigma = \sqrt{\frac{1}{G}\sum_{i=1}^{G}(r_i - \mu)^2}$, where $G$ is the group size, $r_i$ is the reward of completion $i$, $\mu$ is the group mean, and $\sqrt{\phantom{x}}$ is the square root. The quantity inside the square root is the population variance: the average squared distance from the mean, dividing by $G$ rather than $G - 1$. If all rewards are equal, the spread is zero and $\sigma = 0$.

### group-relative advantage

The group-relative advantage, written $A_i$, is how much better or worse completion $i$ was than its own group, measured in units of the group's spread. In symbols, $A_i = \frac{r_i - \mu}{\sigma + \varepsilon}$, where $r_i$ is the reward of completion $i$, $\mu$ is the group mean, $\sigma$ is the group standard deviation, and $\varepsilon$ (epsilon) is a tiny positive number, $10^{-8}$ in the lab code, that keeps the division safe when $\sigma = 0$. A positive $A_i$ means completion $i$ beat its group; a negative $A_i$ means it fell short.

Notice what is missing from these definitions. There is no value network, no critic, no baseline estimated from other prompts. That is deliberate. This chapter isolates one component — group-relative advantage normalization — and studies it until it is boring. Full GRPO training adds the other pieces around it, and Section 10 says exactly which pieces those are.

One more distinction, because it prevents a common confusion later: an advantage of zero does not mean the answer was bad. It means the answer was *average for its group*. A group of four perfect answers has four advantages of zero, and a group of four terrible answers also has four advantages of zero. The advantage measures relative quality inside the group, not absolute quality. Section 3 makes this concrete.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us compute the advantages by hand for one group. Take four completions of the same math problem, with rewards $[0, 0, 0, 1]$. Here the rewards are binary: $0$ means the final answer was wrong, $1$ means it was right, and the list has $G = 4$ entries. Three attempts are wrong and one is right. Take each step slowly, because every later section refers back to this example.

![Three worked facts about the group 0, 0, 0, 1](../../docs/diagrams/textbook/51-worked.svg)

**Figure 51.3.** Three facts about the running example: the rewards, the mean and standard deviation, and the one positive advantage. The numbers below are computed by hand, not quoted from the figure.

**Step 1 — the mean.** Add the rewards and divide by the group size: $\mu = \frac{0 + 0 + 0 + 1}{4} = \frac{1}{4} = 0.25$. Here $\mu$ is the group mean, $G = 4$ is the group size, and the rewards are $0, 0, 0, 1$. The mean says an average attempt at this prompt scored $0.25$.

**Step 2 — the spread.** Subtract the mean from each reward, square the differences, average them, and take the square root. The differences are $0 - 0.25 = -0.25$ three times and $1 - 0.25 = 0.75$ once. The squared differences are $(-0.25)^2 = 0.0625$ three times and $0.75^2 = 0.5625$ once.

The population variance is $\sigma^2 = \frac{0.0625 + 0.0625 + 0.0625 + 0.5625}{4} = \frac{0.75}{4} = 0.1875$. Here $\sigma^2$ is the population variance, the average squared distance from the mean, dividing by $G = 4$. The standard deviation is $\sigma = \sqrt{0.1875} \approx 0.433$. Here $\sigma$ is the group standard deviation and $\sqrt{\phantom{x}}$ is the square root.

**Step 3 — the advantages.** Divide each centered reward by the spread (plus the tiny $\varepsilon$, which changes nothing at this scale). For each wrong answer: $A_i = \frac{0 - 0.25}{0.433 + 10^{-8}} \approx \frac{-0.25}{0.433} \approx -0.577$. For the right answer: $A_i = \frac{1 - 0.25}{0.433 + 10^{-8}} \approx \frac{0.75}{0.433} \approx 1.732$.

Here $A_i$ is the group-relative advantage of completion $i$, $r_i$ is its reward, $\mu = 0.25$ is the group mean, $\sigma \approx 0.433$ is the group standard deviation, and $\varepsilon = 10^{-8}$ is the safety constant. The three wrong answers each get $-0.577$ and the right answer gets $1.732$.

| Completion | $r_i$ | $r_i - \mu$ | $A_i$ |
|---|---|---|---|
| 1. Wrong | 0 | $-0.25$ | $-0.577$ |
| 2. Wrong | 0 | $-0.25$ | $-0.577$ |
| 3. Wrong | 0 | $-0.25$ | $-0.577$ |
| 4. Right | 1 | $0.75$ | $1.732$ |

Three things in this table deserve attention.

First, the advantages sum to (approximately) zero: $3 \times (-0.577) + 1.732 = -1.731 + 1.732 \approx 0$. That is not a coincidence. The centered rewards $r_i - \mu$ always sum to exactly zero, because the mean was subtracted from each one, and dividing them all by the same number $(\sigma + \varepsilon)$ keeps the sum at zero.

In symbols, $\sum_{i=1}^{G} A_i \approx 0$, where $G$ is the group size and $A_i$ is the advantage of completion $i$. The "approximately" is only because of the tiny $\varepsilon$ in the denominator; with $\varepsilon = 0$ the sum would be exactly zero. Every group pushes some answers up and others down by exactly balancing amounts.

Second, the right answer's advantage is three times as large in magnitude as each wrong answer's: $1.732$ against $0.577$. That is because there is one right answer and three wrong ones. The single success has to balance three failures, so it gets three times the weight. The asymmetry is the arithmetic of the group, not a judgment about the answers.

Third, notice what the advantages do not say. They do not say the right answer was good in any absolute sense — they say it was better than its three peers. They do not say the wrong answers were equally bad — they say all three were equally far below the group mean. Relative quality is all this chapter's formula can see, and Section 6 shows what that blindness costs.

Now consider the unhappy version of the same run. Suppose all four attempts are right: rewards $[1, 1, 1, 1]$. The mean is $\mu = 1$, the spread is $\sigma = 0$, and every advantage is $A_i = \frac{1 - 1}{0 + 10^{-8}} = 0$. Four perfect answers, and the group teaches the policy nothing.

Suppose all four are wrong: rewards $[0, 0, 0, 0]$. The mean is $\mu = 0$, the spread is $\sigma = 0$, and every advantage is again $0$. Four terrible answers, and the group again teaches nothing. Learning signal and task quality are different things, and a group can have perfect task quality with zero learning signal — or terrible task quality with zero learning signal. Section 7 measures exactly how often that happens.

<a name="chapter-section-4"></a>

## 4. Building the advantages

Here is the complete teaching implementation. It is seven lines long, and you should read every one of them, because there is nothing else hiding behind it — no training loop, no value network, no hidden state.

```python
def advantages(rewards, eps=1e-8):
    import math, statistics
    r = list(rewards)
    if not r or not all(math.isfinite(x) for x in r) or not math.isfinite(eps) or eps <= 0:
        raise ValueError("invalid rewards")
    mean = statistics.mean(r)
    std = statistics.pstdev(r)
    return [(x - mean) / (std + eps) for x in r]
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

The guard clause checks the inputs before any arithmetic happens. The list must be nonempty: an empty group has no mean and no spread, so there is nothing to compute. Every reward must be finite — `math.isfinite(x)` rejects infinities and `NaN` — because a single non-finite reward would silently poison every advantage in the group.

The safety constant must satisfy $\varepsilon > 0$: here $\varepsilon$ is the tiny number added to the standard deviation in the denominator, and $\varepsilon \leq 0$ would remove the protection against division by zero. Anything failing these checks raises `ValueError("invalid rewards")` before a number is ever returned.

The next two lines are the group's statistics. `mean = statistics.mean(r)` computes $\mu = \frac{1}{G}\sum_{i=1}^{G} r_i$, where $G$ is the group size and $r_i$ is the reward of completion $i$. `std = statistics.pstdev(r)` computes the population standard deviation $\sigma = \sqrt{\frac{1}{G}\sum_{i=1}^{G}(r_i - \mu)^2}$, where $\mu$ is the group mean. The function is `pstdev`, not `stdev`, and that one letter matters: `pstdev` divides by $G$, the population variance, while `stdev` divides by $G - 1$, the sample variance. Section 5 returns to the difference, because it changes the scale of every advantage.

The last line is the normalization: `[(x - mean) / (std + eps) for x in r]`. For each reward $x$, subtract the mean $\mu$ and divide by the spread plus the safety constant, $\sigma + \varepsilon$. Here $x$ is one completion's reward, $\mu$ is the group mean, $\sigma$ is the population standard deviation, and $\varepsilon = 10^{-8}$ by default. The result is a list of advantages $A_i$, one per completion, in the same order as the input rewards.

### Trying it with the worked example

Run the example from Section 3 through the function and check that the answers match your hand computation:

```python
a = advantages([0, 0, 0, 1])
assert [round(x, 3) for x in a] == [-0.577, -0.577, -0.577, 1.732]
assert advantages([1, 1, 1, 1]) == [0, 0, 0, 0]                     # all equal, zero signal
assert abs(sum(advantages([0, 0, 0, 1]))) < 1e-8                     # advantages sum to zero
```

The exact values from the research code are $[-0.5773502558562927, -0.5773502558562927, -0.5773502558562927, 1.7320507675688783]$. Here each number is one completion's group-relative advantage $A_i$. The tiny differences from the hand computation ($-0.577$ and $1.732$) are rounding, plus the $10^{-8}$ in the denominator. These assertions are the contract, written as checks. Run them with `python scripts/check.py 51-grpo-advantages --exercise`.

### The research experiment: how often does a group teach nothing?

Values for one group do not show how often groups are silent. The research code in [research.py](research.py) simulates thousands of groups with binary rewards and counts how many of them have all-equal rewards — the zero-signal groups from Section 3:

```python
def experiment():
    rng = random.Random(42)
    rows = []
    for p in (.1, .5, .9):
        for g in (2, 4, 8, 16):
            zero = 0
            trials = 4000
            for _ in range(trials):
                r = [int(rng.random() < p) for _ in range(g)]
                zero += int(min(r) == max(r))
            rows.append({"p": p, "group": g, "observed_zero": zero / trials,
                         "expected_zero": p**g + (1 - p)**g, "rollouts": trials * g})
    return {"example": advantages([0, 0, 0, 1]), "rows": rows}
```

Here $p$ is the probability that one sampled completion earns reward $1$, $g$ is the group size (called $G$ in the formulas), `trials` is $4000$ simulated groups per setting, and `rollouts` is the total number of sampled completions, `trials` times `g`. Each completion's reward is a Bernoulli draw: `rng.random() < p` is true with probability $p$, and `int(...)` turns it into $1$ or $0$.

A group is zero-signal when `min(r) == max(r)` — when the smallest and largest rewards are equal, which for binary rewards means all $0$s or all $1$s. The expected fraction comes from the formula in Section 8: $p^G + (1-p)^G$, where $p$ is the per-completion success probability and $G$ is the group size.

The experiment uses a fixed seed, `random.Random(42)`, so the numbers are reproducible: run it twice and you get the same counts. Run the whole experiment yourself:

```bash
python lessons/51-grpo-advantages/research.py
```

Or [run the notebook in Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/51-grpo-advantages/research.ipynb). Run the original, save the output, change one variable, and compare. The `verify()` function in the file asserts that the advantages sum to zero, that all-equal groups give exactly $[0, 0, 0, 0]$, and that every observed zero-signal fraction is within $0.04$ of the expected value; if it passes, your mental model and the code agree.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A normalization that only works when the group has spread is a demo. The interesting part of the design is the failure modes, because a training loop meets far more silent groups in production than mixed ones. There are four failure modes in this chapter, and one silent danger outside the code.

**All-equal groups.** When every reward in the group is the same, the spread is $\sigma = 0$ and every advantage is $0$. Here $\sigma$ is the group standard deviation and $A_i = 0$ means completion $i$ gets no learning signal. The group is not an error — the code returns zeros quite happily — but it is wasted computation: $G$ rollouts were sampled, scored, and fed to the optimizer, and the optimizer learned nothing from any of them.

The test in [test_lab.py](test_lab.py) checks this: `advantages([3, 3])` must equal `[0, 0]`. Note the rewards are $3$, not $1$: all-equal groups give zero advantages regardless of the reward value, which is exactly the point of Section 3 — absolute quality is invisible to this formula.

**A group of one.** With $G = 1$, the mean equals the single reward, the spread is $\sigma = 0$, and the single advantage is $0$. Here $G$ is the group size. A group of one can never produce a learning signal, because there is nothing to compare against. Group-relative learning needs at least $G = 2$, and the benefit of larger $G$ is the subject of Sections 7 and 9.

If your sampling code ever produces groups of size one — for example, when a prompt has only one valid completion — those groups are pure overhead.

**Invalid inputs.** An empty reward list, a non-finite reward, or a non-positive $\varepsilon$ all raise `ValueError` before any arithmetic. Here $\varepsilon$ is the safety constant in the denominator, and $\varepsilon \leq 0$ would remove the protection against division by zero. The test in [test_lab.py](test_lab.py) checks one of these: `advantages([])` must raise `ValueError`. The guard clause exists so that a broken caller fails loudly at the normalization, instead of quietly training on garbage.

**Population versus sample standard deviation.** The lab code uses `statistics.pstdev`, which divides the variance by $G$. The alternative, `statistics.stdev`, divides by $G - 1$. For the running example $[0, 0, 0, 1]$, the population standard deviation is $\sigma = \sqrt{0.1875} \approx 0.433$ and the sample standard deviation is $s = \sqrt{\frac{0.75}{3}} = \sqrt{0.25} = 0.5$.

Here $\sigma$ is the population standard deviation, $s$ is the sample standard deviation, and $0.75$ is the sum of squared distances from the mean. The advantages change with the choice: with the population $\sigma$ they are $[-0.577, -0.577, -0.577, 1.732]$, and with the sample $s$ they are $[-0.5, -0.5, -0.5, 1.5]$.

Neither choice is wrong in itself — but the choice changes the scale of every gradient, and it changes with $G$: the two agree more as $G$ grows, because $\frac{G}{G-1}$ approaches $1$. If you compare results across papers or implementations, check which one they used first. A scale difference of $\sqrt{\frac{G}{G-1}}$ — about $1.15$ at $G = 4$ — is easy to mistake for a real effect.

> **Common mistake.** Treating the epsilon in the denominator as a rounding detail and setting it to zero. With $\varepsilon = 0$ and an all-equal group, the code computes $\frac{0}{0}$, which is undefined — in Python it raises `ZeroDivisionError`, and in a tensor library it silently produces `NaN`, which then poisons the whole batch. The $\varepsilon = 10^{-8}$ in the lab code is not there for numerical elegance. It is the only thing standing between an all-equal group and a crashed or corrupted training step. Keep it, and keep it small: an $\varepsilon$ large enough to matter — say $0.1$ — would shrink every advantage in groups with small spread, which is exactly the groups where the signal is most delicate.

**The silent danger: the reward is the truth.** Nothing in this chapter's code checks whether the rewards mean anything. If the verifier is wrong — if it marks correct answers wrong, or rewards a formatting quirk instead of correctness — then the group-relative advantages will faithfully push the policy toward the wrong answers, and the normalization will not save it.

Group comparison removes the critic; it does not remove the need for a reward worth comparing. A broken reward function is a training problem, not a normalization problem, and it is the first thing to check when GRPO training goes wrong.

<a name="chapter-section-6"></a>

## 6. The hard question: why divide by the spread at all?

So far we have used the formula. Now let us ask why it has a denominator, because the denominator is where the method's power and its blindness both live.

The group-relative advantage is:

$$A_i = \frac{r_i - \mu}{\sigma + \varepsilon}$$

Here $A_i$ is the advantage of completion $i$, $r_i$ is its reward, $\mu$ is the group mean, $\sigma$ is the group standard deviation, and $\varepsilon = 10^{-8}$ is the safety constant. The numerator, $r_i - \mu$, says how far completion $i$ stands from its group. The denominator, $\sigma + \varepsilon$, says what counts as "far" for this group.

Start with what the division buys. It makes the advantages scale-invariant: multiply every reward by the same positive number and the advantages do not change at all. Verify it by hand. Take the running example $[0, 0, 0, 1]$ and double every reward to $[0, 0, 0, 2]$. The mean doubles from $0.25$ to $0.5$.

The standard deviation doubles from $\sqrt{0.1875} \approx 0.433$ to $\sqrt{0.75} \approx 0.866$. The numerator for the right answer doubles from $0.75$ to $1.5$, and the denominator doubles too — so the advantage stays at $A_i \approx 1.732$, and the wrong answers stay at $-0.577$. The code confirms it exactly: `advantages([0, 0, 0, 2])` returns the same values as `advantages([0, 0, 0, 1])`, to four decimal places.

It is not just doubling. Take $[0, 1, 2, 3]$ and $[0, 10, 20, 30]$ — the second is ten times the first, plus a shift of the reward scale. Both give advantages $[-1.342, -0.447, 0.447, 1.342]$. Here the numbers are the group-relative advantages $A_i$ for the four completions, and the two reward lists differ by a factor of ten.

The standardization erases the scale entirely. That is the point: prompts differ in how their rewards are scaled — one verifier scores $0$ to $1$, another scores $0$ to $100$ — and without the division, the prompts with the larger scale would dominate every gradient. With the division, each prompt contributes on the same scale.

Now the cost. The same erasure that protects against scale differences also erases real differences in how much better one answer was than another. Consider two groups. Group one has rewards $[0, 0, 0, 1]$: one right answer, three wrong ones, advantages $[-0.577, -0.577, -0.577, 1.732]$. Group two has rewards $[0, 0, 0, 0.01]$: one answer that is barely better than the others, by one hundredth of a point.

Its mean is $\mu = 0.0025$, its standard deviation is $\sigma \approx 0.00433$, and its advantages are $[-0.577, -0.577, -0.577, 1.732]$ — identical to group one's. Here $\mu$ is the group mean, $\sigma$ is the group standard deviation, and the advantages $A_i$ are the same in both groups. A one-point improvement and a one-hundredth-of-a-point improvement produce exactly the same learning signal. The normalization cannot tell a decisive victory from a rounding error.

Put both halves together and the pattern is one sentence:

> **Key idea.** Dividing by the spread makes every prompt count the same, and makes every within-group difference count the same too. The group's mean sets the baseline, the group's spread sets the unit, and the absolute size of the reward gap disappears. That is the bargain of group-relative learning: comparability across prompts, paid for with blindness to magnitude within a prompt.

![Two race lanes: a win by a mile and a win by a nose get the same gold star](../../docs/diagrams/textbook/51-same-star.svg)

**Figure 51.4.** One runner wins by a mile, another by a nose, and both receive the same giant gold star: after standardization, a 1-point win and a 0.01-point win produce identical advantages.

The standardized advantages have one more property worth knowing, because it explains why the gradients stay well-behaved. The advantages in a group always have (approximately) standard deviation $1$: $\text{std}(A) \approx 1$, where $A$ is the list of advantages and $\text{std}$ is the standard deviation. That follows directly from the construction — dividing centered rewards by their own standard deviation produces values whose spread is $1$ by definition.

For the running example, `statistics.pstdev(advantages([0, 0, 0, 1]))` returns $0.9999999769059899$, which is $1$ up to the tiny $\varepsilon$. This is not a coincidence to be surprised by. It is the reason the method is used: every group, easy or hard, contributes advantages on the same scale, with the same spread, and the optimizer never sees a group whose advantages are a hundred times larger than another group's.

<a name="chapter-section-7"></a>

## 7. From code to geometry

The research experiment from Section 4 produces a table, and the table is worth reading as a picture. For each success probability $p$ and each group size $G$, it reports the fraction of groups that are zero-signal — all rewards equal — observed over $4000$ simulated groups and expected from the formula in Section 8. Here $p$ is the probability that one sampled completion earns reward $1$, and $G$ is the number of completions in the group.

![Zero-signal group fraction against group size](../../docs/diagrams/textbook/51-quantitative.svg)

**Figure 51.5.** Analytic $p^G+(1-p)^G$ under independent Bernoulli rewards, not LLM training uplift. Here $p$ is the probability that one sampled completion earns reward $1$, and $G$ is the number of completions in the group. The two curves are the formula's values: for $p = 0.5$ the zero-signal fraction falls fast with $G$, while for $p = 0.1$ or $p = 0.9$ it falls slowly, because most groups are all wrong or all right.

Read the figure and the table together, and notice three things.

First, the observed and expected numbers agree everywhere. At $p = 0.1$, $G = 2$, the observed zero-signal fraction is $0.82125$ against an expected $0.82$. At $p = 0.5$, $G = 4$, it is $0.1285$ against $0.125$. At $p = 0.9$, $G = 8$, it is $0.437$ against $0.4305$. The largest gap in the whole table is $0.01875$ — at $p = 0.5$, $G = 2$, observed $0.48125$ against an expected $0.5$ — still well inside the $0.04$ tolerance the `verify()` function allows.

That agreement is the evidence that the simulation and the formula describe the same process — and that the formula, not the simulation, is the thing to reason with.

Second, the difficulty of the prompt decides everything. At $p = 0.5$ — a prompt the policy gets right half the time — a group of $G = 8$ is zero-signal only $0.7\%$ of the time (observed $0.007$, expected $0.0078125$), and a group of $G = 16$ is zero-signal in none of the $4000$ simulated groups (expected $0.0000305$).

At $p = 0.1$ or $p = 0.9$ — a prompt the policy almost always gets wrong, or almost always gets right — a group of $G = 16$ is still zero-signal about $18\%$ of the time (observed $0.18075$ and $0.1815$, expected $0.1853$). The same group size, the same cost, and the informative fraction differs by a factor of six hundred. Easy prompts and hard prompts waste rollouts; medium prompts use them.

Third, the numbers at the extremes show why group size alone cannot fix the problem. At $p = 0.01$ — a prompt the policy almost never solves — the expected zero-signal fraction for $G = 16$ is $0.01^{16} + 0.99^{16} \approx 0.8515$. Here $p = 0.01$ is the per-completion success probability and $G = 16$ is the group size.

More than five out of six groups of sixteen are all wrong, and each one teaches nothing. Doubling the group again would help a little and cost twice as much. The fix for a prompt like that is not a bigger group. It is an easier prompt, a better policy, or a reward that gives partial credit instead of a binary $0$ or $1$.

| $p$ | $G = 2$ | $G = 4$ | $G = 8$ | $G = 16$ |
|---|---|---|---|---|
| 0.1 | 0.821 (exp. 0.820) | 0.647 (exp. 0.656) | 0.433 (exp. 0.430) | 0.181 (exp. 0.185) |
| 0.5 | 0.481 (exp. 0.500) | 0.129 (exp. 0.125) | 0.007 (exp. 0.0078) | 0.000 (exp. 0.00003) |
| 0.9 | 0.810 (exp. 0.820) | 0.657 (exp. 0.656) | 0.437 (exp. 0.430) | 0.182 (exp. 0.185) |

Each cell shows the observed zero-signal fraction over $4000$ simulated groups, with the expected value from the formula in parentheses. Here $p$ is the per-completion success probability and $G$ is the group size. Read down a column to see the effect of difficulty, and across a row to see the effect of group size.

<a name="chapter-section-8"></a>

## 8. The mathematics of group-relative advantages

Everything so far has been about one group and one simulation. Now step back and derive the formulas from the beginning, because the derivation shows where each property comes from — and where the assumptions stop.

Start with the definitions. For rewards $r_1, r_2, \ldots, r_G$ in a group of size $G$, the mean is:

$$\mu = \frac{1}{G}\sum_{i=1}^{G} r_i$$

Here $\mu$ is the group mean, $G$ is the number of completions in the group, $r_i$ is the reward of completion $i$, and $\sum_{i=1}^{G}$ means "add up over all $G$ completions". The population variance is:

$$\sigma^2 = \frac{1}{G}\sum_{i=1}^{G}(r_i - \mu)^2$$

Here $\sigma^2$ is the population variance, $G$ is the group size, $r_i$ is the reward of completion $i$, and $\mu$ is the group mean. The standard deviation is the square root, $\sigma = \sqrt{\sigma^2}$. And the advantage is the standardized reward:

$$A_i = \frac{r_i - \mu}{\sigma + \varepsilon}$$

Here $A_i$ is the group-relative advantage of completion $i$, $r_i$ is its reward, $\mu$ is the group mean, $\sigma$ is the group standard deviation, and $\varepsilon = 10^{-8}$ is the safety constant. The teaching variant in this chapter divides by the population standard deviation; the original GRPO paper's variant divides by the standard deviation without the $\varepsilon$ and handles the zero-spread case separately. The difference is bookkeeping, not substance — but state which one you are using, because the numbers differ.

Now derive the two properties from Section 3. First, the advantages sum to approximately zero:

$$\sum_{i=1}^{G} A_i = \frac{1}{\sigma + \varepsilon}\sum_{i=1}^{G}(r_i - \mu) = \frac{1}{\sigma + \varepsilon}\left(\sum_{i=1}^{G} r_i - G\mu\right) = 0$$

Here $G$ is the group size, $A_i$ is the advantage of completion $i$, $r_i$ is its reward, $\mu$ is the group mean, $\sigma$ is the group standard deviation, and $\varepsilon$ is the safety constant. The last step uses the definition of the mean: $\sum_{i=1}^{G} r_i = G\mu$, so the bracket is $G\mu - G\mu = 0$.

The "approximately" is only the $\varepsilon$: with $\varepsilon = 0$ the sum would be exactly zero, and with $\varepsilon = 10^{-8}$ it is zero to within $10^{-8}$, which is why `verify()` allows a tolerance of $10^{-8}$. Every group pushes some answers up and others down by exactly balancing amounts. There is no free lunch in a group: the total upward push always equals the total downward push.

Second, the advantages have (approximately) unit standard deviation, $\text{std}(A) \approx 1$, where $A$ is the list of advantages and $\text{std}$ is the standard deviation. That follows from the same algebra: the variance of the centered rewards is $\sigma^2$ by definition, so dividing by $\sigma$ scales the variance to $1$. This is the property Section 6 used to explain why every group contributes on the same scale.

Next, derive the zero-signal probability. Suppose each completion independently earns reward $1$ with probability $p$ and reward $0$ with probability $1 - p$. Here $p$ is the per-completion success probability and the completions are independent Bernoulli draws — each completion succeeds or fails on its own, unaffected by the others. A group is zero-signal when all rewards are equal: either all $G$ completions succeed, which happens with probability $p^G$, or all $G$ fail, which happens with probability $(1-p)^G$. The two cases cannot both happen, so the probabilities add:

$$P(\text{zero signal}) = p^G + (1-p)^G$$

Here $P(\text{zero signal})$ is the probability that a group has all-equal rewards and therefore zero advantages, $p$ is the probability that one sampled completion earns reward $1$, and $G$ is the number of completions in the group. The derivation takes three lines, but it deserves a slow reading, because the exponent is where the behavior lives.

For $0 < p < 1$, both terms shrink as $G$ grows, so larger groups are less likely to be zero-signal — but the rate depends entirely on $p$. At $p = 0.5$ the probability collapses: $0.5^2 + 0.5^2 = 0.5$ at $G = 2$, $0.125$ at $G = 4$, $0.0078$ at $G = 8$.

At $p = 0.1$ it crawls: $0.82$ at $G = 2$, $0.656$ at $G = 4$, $0.430$ at $G = 8$, $0.185$ at $G = 16$. The same group size buys six hundred times more signal on a medium prompt than on an easy or hard one.

Now the assumptions, because they matter as much as the formula. The derivation assumed the completions are independent, that each one succeeds with the same probability $p$, and that rewards are binary. Real completions violate all three. Completions from the same policy on the same prompt are correlated: they share the policy's systematic mistakes, so if one fails for a reason the policy does not understand, the others are likely to fail the same way.

Different completions can have different success probabilities — a near-miss and a wild guess are not the same draw. And real rewards are often continuous, not binary, in which case exact ties are rare but near-ties can still make the advantages tiny. So $p^G + (1-p)^G$ is not a prediction of a real training run's wasted fraction.

Treat anyone who quotes it as one with suspicion. It is a teaching model, and its value is what it motivates: bigger groups for mixed prompts, better prompts for extreme ones, and partial-credit rewards where binary rewards waste rollouts.

The honest summary of the mathematics is one paragraph: the mean $\mu$ is the group's own baseline, the standard deviation $\sigma$ is the group's own unit, the advantage $A_i$ is the standardized distance from the baseline, the advantages sum to zero and have unit spread by construction, and the zero-signal probability $p^G + (1-p)^G$ says how often a group teaches nothing under independent binary rewards.

Everything else — the sampling cost, the critic that was removed, the objective that uses these advantages — is engineering around this core, and Sections 9 and 10 list it.

<a name="chapter-section-9"></a>

## 9. The cost of bigger groups

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what a bigger group costs — and what it buys — when the total rollout budget is fixed.

Fix the budget at $B = 64000$ rollouts. Here $B$ is the total number of sampled completions you can afford, and a rollout is one sampled completion. With group size $G$, the number of groups you can afford is $\frac{B}{G}$: with $G = 2$ you get $32000$ groups, and with $G = 16$ you get $4000$ groups.

Here $G$ is the number of completions per group. Bigger groups mean fewer prompts covered. That is the trade, stated in one line: group size buys signal per group and pays for it in prompts.

Work it out for the medium prompt, $p = 0.5$, where $p$ is the per-completion success probability. With $G = 2$, the zero-signal probability is $p^G + (1-p)^G = 0.5$, so half the groups are informative: $32000 \times 0.5 = 16000$ informative groups. With $G = 16$, the zero-signal probability is about $0.00003$, so nearly all groups are informative: $4000 \times 0.99997 \approx 4000$ informative groups.

The bigger group has a far higher informative fraction — $99.997\%$ against $50\%$ — and yet it produces four times *fewer* informative groups, because it spent the whole budget on sixteen completions per prompt instead of two. The informative fraction is not the thing to maximize. The number of informative groups is.

Now the same arithmetic for the hard prompt, $p = 0.1$. With $G = 2$, the zero-signal probability is $0.82$, so $32000 \times 0.18 = 5760$ informative groups. With $G = 16$, the zero-signal probability is $0.185$, so $4000 \times 0.815 = 3260$ informative groups. The bigger group still loses on count — and it loses by less, because the informative fraction improved so much.

The trade-off tilts with difficulty: on medium prompts, small groups win on count by a lot; on extreme prompts, big groups lose by less, but they still lose. There is no group size that wins on both the fraction and the count, because the count is the fraction times $\frac{B}{G}$, and $\frac{B}{G}$ always falls as $G$ grows.

![One pie cut two ways: many small slices earn six stars, a few big slices earn two](../../docs/diagrams/textbook/51-pie-slices.svg)

**Figure 51.6.** The same pie cut two ways: many small slices earn six stars, a few big slices earn two, where each star marks a slice that teaches something. With a fixed budget, small groups produce more informative groups.

The practical conclusion is not "always use small groups" or "always use large groups". It is that group size is a budget allocation decision, and it should be made with both numbers in front of you: the informative fraction $1 - p^G - (1-p)^G$ and the group count $\frac{B}{G}$. Here $p$ is the per-completion success probability, $G$ is the group size, and $B$ is the total rollout budget.

Report both, for your actual $p$ — measured on your prompts, not assumed — and let the task owner decide the trade-off. A group size chosen from the fraction alone will overspend on rollouts. A group size chosen from the count alone will drown in zero-signal groups.

Notice the pattern across Sections 8 and 9. Both are the same kind of argument: a mechanism that looks like a free win — standardization, bigger groups — turns out to have a cost, and the cost is managed by measurement rather than by faith. That is what GRPO engineering is: the group gives you a baseline for free, and the budget tells you how much of it you can afford.

<a name="chapter-section-10"></a>

## 10. GRPO, PPO, and RLOO

Three methods sit on the same spectrum, and choosing between them is easier once you have seen the group-relative advantage working. They differ in one thing: where the baseline comes from.

**PPO** uses a learned critic. The advantage is $A = r - V(s)$, where $r$ is the observed return, $V(s)$ is the critic's estimate of the expected return in state $s$, and $s$ is the state. The critic is trained alongside the policy, it generalizes across prompts — it can say a prompt is hard before any completion is sampled — and it costs a second network: memory, compute, and its own estimation error.

When the critic is wrong, the advantages are wrong. Use PPO when prompts vary widely in difficulty and you can afford the critic.

**GRPO** uses the group. The advantage is $A_i = \frac{r_i - \mu}{\sigma + \varepsilon}$, where $r_i$ is the reward of completion $i$, $\mu$ is the group mean, $\sigma$ is the group standard deviation, and $\varepsilon = 10^{-8}$ is the safety constant. There is no critic to train, no second network in memory, and no baseline error that comes from a different prompt.

The price is the one this chapter has measured twice: the baseline only exists inside a group, so all-equal groups teach nothing, and the standardization erases the magnitude of reward differences. Use GRPO when you can sample several completions per prompt cheaply and your rewards are verifiable — math, code, and other tasks with a right answer are the natural home.

**RLOO** — leave-one-out — is the middle ground, and it is worth knowing because it fixes one specific flaw of the group mean. Its advantage is:

$$A_i^{\text{RLOO}} = r_i - \frac{1}{G-1}\sum_{j \ne i} r_j$$

Here $A_i^{\text{RLOO}}$ is the leave-one-out advantage of completion $i$, $r_i$ is its reward, $G$ is the group size, and $\sum_{j \ne i} r_j$ is the sum of the rewards of all completions *except* $i$. The baseline for completion $i$ is the mean of the other $G - 1$ completions, not including itself.

That matters because the group mean includes completion $i$'s own reward, so the baseline moves with the thing it is judging — a form of self-dependence that can bias the gradient. RLOO removes it. For the running example $[0, 0, 0, 1]$, the RLOO advantages are $[-0.333, -0.333, -0.333, 1]$: each wrong answer scores $0 - \frac{1}{3} = -\frac{1}{3}$, and the right answer scores $1 - 0 = 1$.

Here the numbers are the leave-one-out advantages $A_i^{\text{RLOO}}$. Compare with the GRPO numerators, $r_i - \mu$: for the right answer the GRPO numerator is $0.75$ and the RLOO value is $1$, which is $0.75 \times \frac{4}{3}$ — the factor $\frac{G}{G-1}$ that corrects for the self-inclusion. RLOO is unstandardized — it has no division by $\sigma$ — so it keeps the magnitude information that GRPO erases, at the cost of losing GRPO's cross-prompt comparability.

These three compose in practice, not in code: GRPO replaced the critic with the group in settings where sampling is cheap, RLOO is the variant you reach for when you suspect the self-inclusion bias matters, and PPO is the method you fall back to when groups are impractical. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Start with the group when you can sample several completions per prompt and verify the answers. Reach for RLOO when the group mean's self-dependence worries you. Fall back to a learned critic when you cannot afford multiple samples per prompt, or when prompts vary so much in difficulty that a per-group baseline cannot compare them.

One more thing the comparison must not hide: the advantages in this chapter are not the whole of GRPO. The full GRPO objective also includes the likelihood ratio and clipping from Lesson 49, a reference-model KL term that keeps the policy near a reference policy, and token-level masking that decides which tokens the advantage applies to. This chapter computes advantages only. An implementation with only the advantages is a component, not a trainer — the same warning Lesson 49 gave about the clipped objective.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real training runs.

> **Misunderstanding 1 — "Removing the critic removes the baseline."** No. Removing the critic replaces a learned baseline with a sampled one. The group mean $\mu$ is the baseline, and it is estimated from the same $G$ completions it judges. The baseline did not disappear. It moved inside the group.

> **Misunderstanding 2 — "Zero advantage means a bad answer."** No. Zero advantage means an average answer *for its group*. Four perfect answers have four advantages of zero, and four terrible answers also have four advantages of zero. The advantage measures relative quality, not absolute quality.

> **Misunderstanding 3 — "Bigger groups are always better."** No. Bigger groups raise the informative fraction and lower the number of groups a fixed budget can afford. At $p = 0.5$ and $B = 64000$ rollouts, $G = 2$ produces $16000$ informative groups and $G = 16$ produces about $4000$. Report both the fraction and the count before choosing.

> **Misunderstanding 4 — "Standardization preserves how much better an answer was."** No. Standardization erases magnitude. Rewards $[0, 0, 0, 1]$ and $[0, 0, 0, 0.01]$ give identical advantages, $[-0.577, -0.577, -0.577, 1.732]$. A decisive victory and a rounding error produce the same learning signal.

> **Misunderstanding 5 — "Group-relative advantages are the whole of GRPO."** No. The advantages are one component. Full GRPO also needs a policy objective with clipping, a reference KL term, and token masking. An implementation with only the advantages is a component, not a trainer.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of computing the advantages by hand before trusting code.

### Q1 · Beginner: compute the running example

**Question.** For rewards $[0, 0, 0, 1]$, compute the mean $\mu$, the population standard deviation $\sigma$, and the advantages $A_i$. Here $\mu$ is the group mean, $\sigma$ is the group standard deviation, $A_i$ is the advantage of completion $i$, and the group size is $G = 4$. Ignore the tiny $\varepsilon$.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The mean is $\mu = \frac{0 + 0 + 0 + 1}{4} = 0.25$. The squared distances from the mean are $0.0625$ three times and $0.5625$ once, so the population variance is $\sigma^2 = \frac{0.75}{4} = 0.1875$ and the standard deviation is $\sigma = \sqrt{0.1875} \approx 0.433$. Each wrong answer gets $A_i = \frac{-0.25}{0.433} \approx -0.577$ and the right answer gets $A_i = \frac{0.75}{0.433} \approx 1.732$.

**Answer.** $\mu = 0.25$, $\sigma \approx 0.433$, advantages $\approx [-0.577, -0.577, -0.577, 1.732]$.

**What this teaches.** The mean is the baseline, the standard deviation is the unit, and the advantages sum to zero. If you got the standard deviation wrong, check whether you divided by $G = 4$ (population) or by $G - 1 = 3$ (sample): the sample version gives $\sigma = 0.5$ and advantages $[-0.5, -0.5, -0.5, 1.5]$.

</details>

### Q2 · Calculation: the zero-signal probability

**Question.** For independent binary rewards with success probability $p = 0.5$ and group size $G = 4$, what fraction of groups is zero-signal? What about $p = 0.01$ and $G = 16$? Here $p$ is the probability that one sampled completion earns reward $1$, and $G$ is the number of completions in the group.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The formula is $P(\text{zero signal}) = p^G + (1-p)^G$. For $p = 0.5$, $G = 4$: $0.5^4 + 0.5^4 = 0.0625 + 0.0625 = 0.125$, or $12.5\%$. The research code observed $0.1285$ over $4000$ groups, within $0.04$ of the expected value. For $p = 0.01$, $G = 16$: $0.01^{16} + 0.99^{16} \approx 0 + 0.8515 = 0.8515$, or about $85\%$.

The first term is negligible — sixteen successes in a row at $1\%$ each is essentially impossible — and the second term dominates: the group is almost always all wrong.

**Answer.** $12.5\%$ for $p = 0.5$, $G = 4$; about $85.2\%$ for $p = 0.01$, $G = 16$.

**What this teaches.** The zero-signal probability is governed by the exponent $G$ and the difficulty $p$ together. A group of sixteen is nearly always informative on a medium prompt and usually silent on a very hard one. Group size cannot fix a prompt the policy almost never solves.

</details>

### Q3 · Coding: implement and test the advantages

**Question.** Implement `advantages(rewards, eps=1e-8)` and add tests for the running example, an all-equal group, and one invalid input.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The reference implementation is in [solution.py](solution.py): validate the inputs, compute the mean and the population standard deviation, return the standardized rewards. The tests in [test_lab.py](test_lab.py) check the group $[0, 2]$ — mean $1$, population standard deviation $1$, advantages $[-1, 1]$ — and the all-equal group $[3, 3]$, which must give $[0, 0]$, plus the invalid input `advantages([])`, which must raise `ValueError`. Add a test of your own for the running example:

```python
def test_running_example(self):
    a = advantages([0, 0, 0, 1])
    self.assertAlmostEqual(a[0], -0.577350269, places=6)
    self.assertAlmostEqual(a[3], 1.732050808, places=6)
    self.assertAlmostEqual(sum(a), 0, places=8)
```

**What this teaches.** The sum-to-zero check is the most valuable test in this chapter: it catches any implementation that centers by the wrong quantity, because only subtracting the true group mean makes the sum vanish. The all-equal test catches any implementation that forgets the $\varepsilon$ — without it, $[3, 3]$ divides zero by zero.

</details>

### Q4 · Intermediate: population versus sample standard deviation

**Question.** For rewards $[0, 0, 0, 1]$, compute the advantages with the population standard deviation and with the sample standard deviation. By what factor do they differ, and what happens to that factor as $G$ grows? Here $G$ is the group size.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The population standard deviation divides by $G = 4$: $\sigma = \sqrt{0.1875} \approx 0.433$, giving advantages $[-0.577, -0.577, -0.577, 1.732]$. The sample standard deviation divides by $G - 1 = 3$: $s = \sqrt{\frac{0.75}{3}} = \sqrt{0.25} = 0.5$, giving advantages $[-0.5, -0.5, -0.5, 1.5]$. The ratio is $\frac{0.5}{0.433} \approx 1.155$, which is $\sqrt{\frac{G}{G-1}} = \sqrt{\frac{4}{3}} \approx 1.155$.

Here $G$ is the group size. As $G$ grows, $\frac{G}{G-1}$ approaches $1$, so the two choices agree more: at $G = 16$ the factor is $\sqrt{\frac{16}{15}} \approx 1.033$, and at $G = 100$ it is about $1.005$.

**Answer.** Population: $[-0.577, -0.577, -0.577, 1.732]$. Sample: $[-0.5, -0.5, -0.5, 1.5]$. They differ by $\sqrt{\frac{G}{G-1}}$, which tends to $1$ as $G$ grows.

**What this teaches.** The population-versus-sample choice is a scale factor, not a different method — but a scale factor of $1.155$ at $G = 4$ is large enough to mistake for a real effect when comparing implementations. State which one you used, and check which one the paper you are reading used.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that group-relative advantages actually help, rather than merely changing the numbers?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze a policy and a set of prompts with verifiable rewards — math problems with checkable answers are the natural choice. Run two training procedures that differ only in the advantage computation: one with group-relative advantages $A_i = \frac{r_i - \mu}{\sigma + \varepsilon}$ and one with leave-one-out advantages $A_i^{\text{RLOO}} = r_i - \frac{1}{G-1}\sum_{j \ne i} r_j$.

Here $r_i$ is the reward of completion $i$, $\mu$ is the group mean, $\sigma$ is the group standard deviation, $\varepsilon = 10^{-8}$ is the safety constant, and $G$ is the group size. Use the same group size, the same learning rate, the same prompts, and the same seed. After each epoch, record the mean reward on a held-out prompt set, the fraction of zero-signal groups, and the gradient norm.

Then repeat with a fixed total rollout budget $B$, comparing $G = 2$ against $G = 16$: the small-group run should show more informative groups in total, and the large-group run should show a higher informative fraction. If the results do not show that pattern, say so in the report rather than assuming the textbook is right.

Finally, add correlated completions — sample all $G$ completions with a shared latent mistake — and show that the independent formula $p^G + (1-p)^G$ no longer predicts the zero-signal fraction.

**Limits.** A frozen-policy comparison establishes mechanism behavior, not production performance. It has no critic error to compare against, no distribution shift across epochs, and no reward-model error. A real GRPO run has all three, and any of them can dominate the effect of the advantage formula. State these limits in the report, alongside the results, and do not present frozen-policy numbers as evidence about LLM training.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

A group is $G$ completions of the same prompt, each with a reward $r_i$, and the group's own mean $\mu = \frac{1}{G}\sum_{i=1}^{G} r_i$ is the baseline that replaces the critic. The group-relative advantage $A_i = \frac{r_i - \mu}{\sigma + \varepsilon}$ measures each completion against its peers in units of the group's spread $\sigma$, and the advantages in a group always sum to approximately zero with approximately unit standard deviation.

All-equal groups have $\sigma = 0$ and zero advantages — they teach nothing — and under independent binary rewards with success probability $p$, a group is zero-signal with probability $p^G + (1-p)^G$. Dividing by the spread makes every prompt count the same and erases the magnitude of within-group differences, so a one-point win and a one-hundredth-of-a-point win give identical advantages.

And bigger groups raise the informative fraction but lower the number of groups a fixed budget affords, so group size is a budget decision to be made with both numbers in front of you.

**Self-check.** Can you compute the mean, the population standard deviation, and the advantages for $[0, 0, 0, 1]$ without looking at the table? Can you derive the zero-signal probability $p^G + (1-p)^G$ from the independence assumption, and name the assumption that fails first on real completions? Can you explain why $[0, 0, 0, 1]$ and $[0, 0, 0, 0.01]$ give identical advantages, and what that implies about the rewards you feed GRPO?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 51-grpo-advantages --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into a comparison of group normalization, RLOO, and token-level weighting. Lesson 52 turns the advantages into a full GRPO update, and the capstone puts the clipped objective and the group baseline together.
