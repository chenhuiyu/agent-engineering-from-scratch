# Routing: send each task to the cheapest model that can do it

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** L5 · **Suggested time:** 60–120 minutes · **Prerequisites:** Lessons 06 and 32, especially the agent loop and budgets

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have a working Pareto frontier and a concrete sense of what "cheapest model that can do it" actually costs. Second pass: Sections 5–9, then sweep a threshold on paper and change one variable at a time.

The mathematics in Sections 6 and 8 is the reason the engineering in Sections 4 and 5 exists. Read them in that order and the formulas will feel earned rather than imposed.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A bill that needs a router](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the frontier](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: what does a cascade actually cost?](#chapter-section-6)
- [7. From code to geometry](#chapter-section-7)
- [8. The mathematics of thresholds](#chapter-section-8)
- [9. The cost of checking everything](#chapter-section-9)
- [10. Cascade, router, and direct routing](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A bill that needs a router

A small model costs 2; a large one costs 8. If 80% of calls escalate after trying small, is the cascade cheaper than always using large?

![Three-panel example: Try small, then escalate — 2 + 0.8 × 8 = 8.4 — A cheap first step can cost more / Always use large — 8 — Saves 0.4 versus this cascade / Break-even point — 75% escalation — Below 75%, the cascade costs less](../../docs/diagrams/textbook/36-mobile-example.svg)
**Figure 36.1.** Below 75%, the cascade costs less.

Imagine you run a customer-support agent. Every incoming question goes to your strongest model. It answers well. It also costs 8 units per question, and you get ten thousand questions a day. That is 80,000 units a day, and the bill arrives every month like a second rent payment.

Then someone on the team notices something. Most questions are easy. "Where is my order?" "How do I reset my password?" "What is the return window?" A small model answers those correctly, and it costs 1 unit instead of 8. Only a minority of questions are hard: the angry customer with a three-paragraph story, the refund that needs three policies at once, the edge case nobody documented.

So the team tries the obvious fix. Send everything to the small model first. If it is unsure, escalate to the large model. The bill falls. Then a support ticket comes in from a customer who was told the wrong return window — confidently, in perfect English, by the small model. The small model was not unsure. It was wrong and certain. The refund cost more than a month of saved model calls.

This is the chapter's problem in one scene. **Routing is not about using the cheapest model. It is about knowing, for each task, which model is cheap enough and good enough — and knowing what to do when that judgment itself is wrong.**

> **Key idea.** A router trades three things at once: quality, cost, and latency. Improving one usually costs one of the others. The honest question is never "which model is best?" It is "which trade-off am I willing to pay for, on this task, right now?"

That is the whole idea. The rest of this chapter is the engineering that makes the trade-off explicit: how to compare options fairly, how to price a cascade, how to calibrate the confidence that decides the escalation, and how to tell a genuinely good routing decision from a lucky one.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any formula, any code, or any threshold, there are five words. Learn them properly and the rest of the chapter is variations on a theme. Rush past them and every later section will feel mysterious.

### router

A router chooses which model handles a task, using the task's features and the system's constraints. It can be a rule, a threshold on a confidence score, or a small model of its own.

### cascade

A cascade tries the cheap model first and escalates to a stronger model only when a condition is met — usually low confidence, or a task the cheap model is known to fail. Every task pays the cheap cost; only some tasks pay the expensive one too.

### escalation

Escalation is the act of handing a task from the cheap model to the stronger one. The escalation rate $e$ is the fraction of tasks that get escalated, a number between $0$ and $1$. If $e = 0.2$, then 20 out of every 100 tasks escalate.

### dominance

One option dominates another when it is no worse on every objective and strictly better on at least one. If model X beats model Y on quality, cost, and latency all at once, Y is dominated, and no rational routing decision ever picks Y.

### Pareto frontier

The Pareto frontier is the set of options that no other option dominates. Every option on the frontier is the best at something: the cheapest, the fastest, the highest quality, or the best compromise between two of them. Everything off the frontier can be discarded without losing anything.

Notice what is missing from these definitions. There is no mention of a particular model, a particular vendor, or a particular price list. That is deliberate. Routing is a decision problem, not a shopping problem. You can understand all of it with four made-up options and a five-line function, no API key, no account, no bill. That is exactly what this chapter does.

One more distinction, because it prevents a common confusion later: a **router** picks one model per task, while a **cascade** always starts cheap and escalates. A cascade is one kind of router, but not every router is a cascade. A router can also send a task straight to the large model when the task is known to be hard, skipping the cheap attempt entirely — and that is sometimes the right call, because a doomed cheap attempt costs money and adds latency for nothing. Section 10 returns to when each one is the right tool.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us watch a single routing decision go through the lab's function. Four models are on the table. Each has three numbers: quality (higher is better), cost (lower is better), and latency in milliseconds (lower is better).

| Model | Quality | Cost | Latency (ms) |
|---|---|---|---:|
| small | 0.80 | 1 | 120 |
| medium | 0.88 | 3 | 400 |
| large | 0.93 | 8 | 1500 |
| waste | 0.85 | 5 | 900 |

Read the table slowly, because every later section refers back to these four rows.

The small model is the cheapest and the fastest, but its quality is the lowest at $0.80$. The large model has the best quality at $0.93$, but it costs eight times as much as the small one and takes more than twelve times as long: $1500 / 120 = 12.5$. The medium model sits in between on all three numbers. And then there is `waste`: quality $0.85$, cost $5$, latency $900$ ms.

Now ask the dominance question for `waste`. Compare it with `medium`. Medium has higher quality ($0.88 > 0.85$), lower cost ($3 < 5$), and lower latency ($400 < 900$). Medium is better on all three objectives at once. So medium dominates waste, and waste leaves the frontier. There is no task, no budget, no deadline for which `waste` is the right choice while `medium` exists — medium does the job better, cheaper, and faster.

Check the other three against each other. Does small dominate medium? No: medium has higher quality, so small is not better-or-equal on every objective. Does medium dominate large? No: large has higher quality. Does large dominate small? No: small is cheaper and faster. None of the three dominates another, so all three stay. The frontier is `['large', 'medium', 'small']` — sorted alphabetically, which is how the lab returns it — and that is the real output of the code:

```python
frontier([
    {'id': 'small', 'quality': .80, 'cost': 1, 'latency': 120},
    {'id': 'medium', 'quality': .88, 'cost': 3, 'latency': 400},
    {'id': 'large', 'quality': .93, 'cost': 8, 'latency': 1500},
    {'id': 'waste', 'quality': .85, 'cost': 5, 'latency': 900},
])
# ['large', 'medium', 'small']
```

Three things in this run deserve attention.

First, **the frontier is a set of trade-offs, not a ranking**. It does not tell you which model to use. It tells you which models are worth considering. Small is the right choice when cost matters most; large is the right choice when quality matters most; medium is the compromise. The frontier removes the options that are wrong for everyone. Choosing among the survivors is a business decision, not a mathematical one.

Second, **dominance needs all three comparisons**. An option that is cheaper but worse is not dominated — it is a trade-off. An option that is better on quality and cost but slower is not dominated either. Only an option that loses on every axis, or ties on some and loses on the rest, is dominated. That strictness is the point: the frontier is conservative, and it should be, because discarding an option is irreversible in the decision.

Third, **quality per unit of cost is not the frontier**. Compute it anyway, because the numbers are instructive: small gives $0.80 / 1 = 0.80$ quality per cost unit, medium gives $0.88 / 3 \approx 0.293$, large gives $0.93 / 8 \approx 0.116$, and waste gives $0.85 / 5 = 0.17$.

Small wins that ratio by a wide margin. But the ratio alone would pick small for everything, including the tasks where its $0.80$ quality is not good enough. A ratio collapses three objectives into one number, and the collapse hides exactly the trade-off you are trying to see. Keep the three numbers separate until the decision is made.

![Four model cards; medium beats waste on all three numbers, waste crossed out, the other three circled as the frontier](../../docs/diagrams/textbook/36-routing-cards.svg)

**Figure 36.2.** Four models, three numbers each: medium beats waste on quality, cost, and latency at once, so waste leaves the frontier and the other three stay.

Now consider the unhappy version of the same run. Suppose the quality numbers are wrong. The small model's $0.80$ was measured on easy questions, but the live traffic is harder, and its real quality is $0.60$. The frontier does not know that. It trusts the numbers it is given. A frontier computed from stale or unrepresentative measurements is a confident-looking wrong answer, and Section 5 is entirely about these failures.

<a name="chapter-section-4"></a>

## 4. Building the frontier

Here is the complete function. It is five lines long, and you should read every one of them, because there is nothing else hiding behind it — no framework, no hidden state, no magic.

```python
def frontier(options):
    def dominates(a,b):
        return a['quality']>=b['quality'] and a['cost']<=b['cost'] and a['latency']<=b['latency'] and (a['quality']>b['quality'] or a['cost']<b['cost'] or a['latency']<b['latency'])
    return sorted(a['id'] for a in options if not any(dominates(b,a) for b in options))
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

`def dominates(a, b)` defines the dominance test as a nested helper. It answers one question: does option `a` dominate option `b`? The helper takes two options and returns a boolean, and nothing else in the function needs to know how the test works. That separation is worth noticing, because it is the whole design: one small predicate, applied many times.

The body of `dominates` is a single boolean expression with four parts joined by `and`. The first three parts are the "no worse" conditions: `a['quality'] >= b['quality']` (a is at least as good), `a['cost'] <= b['cost']` (a is at most as expensive), and `a['latency'] <= b['latency']` (a is at most as slow).

Note the direction of each comparison carefully, because it flips with the objective: quality uses `>=` since higher is better, while cost and latency use `<=` since lower is better. Getting one comparison backwards is the single most common bug in this lab, and the tests catch it immediately.

The fourth part is the "strictly better on at least one" condition: `(a['quality'] > b['quality'] or a['cost'] < b['cost'] or a['latency'] < b['latency'])`. This is the clause that stops identical options from dominating each other. Without it, an option would dominate its own twin, and a list of two identical options would return an empty frontier — which is wrong, because both twins are equally good and both belong on it. The test suite checks exactly this case: two options with identical numbers return both ids, `['a', 'd']`.

The last line does the work: `sorted(a['id'] for a in options if not any(dominates(b, a) for b in options))`. Read it from the inside out. For each option `a`, check every other option `b` — including `a` itself, which is harmless because an option never dominates itself — and ask whether any `b` dominates `a`.

If none does, `a` is on the frontier, and its `id` is kept. The `sorted(...)` at the outside makes the output deterministic: the same input always returns the same order, regardless of the order the options were listed in. Determinism is a contract, not a courtesy — a frontier that shuffles its output on every run cannot be tested, logged, or compared.

### Trying it with the test cases

The test suite in [test_lab.py](test_lab.py) checks three cases, and each one pins down a different part of the contract. Run them with `python scripts/check.py 36-model-routing`.

```python
a = {'id': 'a', 'quality': .8, 'cost': 1, 'latency': 1}
b = {'id': 'b', 'quality': .9, 'cost': 2, 'latency': 2}
c = {'id': 'c', 'quality': .7, 'cost': 3, 'latency': 3}
assert frontier([a, b, c]) == ['a', 'b']
assert frontier([]) == []
assert frontier([a, dict(a, id='d')]) == ['a', 'd']
```

Trace the first assertion by hand before you run it. Option `b` dominates `c`: quality $0.9 > 0.7$, cost $2 < 3$, latency $2 < 3$ — better on all three. Option `a` dominates `c` too: quality $0.8 > 0.7$, cost $1 < 3$, latency $1 < 3$. But `a` does not dominate `b` (quality $0.8 < 0.9$), and `b` does not dominate `a` (cost $2 > 1$). So `c` drops out and the frontier is `['a', 'b']`. The real output confirms it.

The second assertion is the empty case: no options, no frontier, `[]`. The third is the identical-twin case from above: `a` and `d` have exactly the same numbers, neither dominates the other because the strictness clause fails, and both survive. That is the correct behavior — the frontier keeps every option that is not beaten by anything, and a tie is not a beating.

### What this code is not

This is not a router. It does not look at tasks, it does not score confidence, and it does not decide anything per task. It is a filter that runs before routing: it tells you which options are worth routing between. And this is not a cost model. It takes quality, cost, and latency as given numbers. Where those numbers come from — measurement, benchmarks, vendor price lists — is a separate problem, and Section 5 explains why it is the harder one.

That spareness is the point. When you later build a real router, it will do many things at once: extract task features, score confidence, enforce safety overrides, log decisions. Each of those features will be easier to understand because you have already seen the five lines underneath. The frontier is the part of routing that can be made exact. The rest is judgment, and judgment needs calibration.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A frontier that only works when the numbers are right is a demo. The interesting part of the design is what happens when the numbers lie, because in production they usually do — a little, or a lot, and always in the direction that flatters the cheap model.

**Confidently wrong.** The cascade's whole premise is that the cheap model knows when it is unsure. Sometimes it does not. A small model can answer a hard question with perfect confidence and perfect fluency, and be wrong. The escalation rule never fires, the large model never sees the task, and the user gets a wrong answer that looks right.

This is the failure from Section 1, and no threshold fixes it: the threshold acts on confidence, and confidence is the thing that is broken. The defense is not a better threshold. It is a second signal — a task feature, a safety class, a spot check — that does not depend on the cheap model's self-assessment.

**Stale quality numbers.** The frontier trusts its inputs. If quality was measured on last quarter's traffic and the traffic has changed, the frontier is a museum piece: correct about a world that no longer exists. A model that was Pareto-optimal in January can be dominated in June, because a new model arrived or the task mix shifted. The fix is to re-measure on a schedule, on live traffic, and to treat every frontier as dated the moment it is computed.

**Thresholds tuned on the test set.** A confidence threshold fitted on the same tasks it is evaluated on will look better than it is. The threshold has, in effect, memorized which tasks are hard. On new tasks it will escalate too little or too much, and the cost and quality numbers from the evaluation will not reproduce. Fit thresholds on validation data, evaluate on held-out data, and never let routing decisions read test labels. Section 12, Q4, makes this concrete.

**Latency is a distribution, not a number.** The lab stores one latency per option. Real latency has a tail: the p50 can look fine while the p95 is three times larger, and cascades make it worse, because an escalated task pays both latencies in series. A frontier built on mean latency will approve a cascade that breaches its deadline on one task in twenty. Measure the p95, and price the cascade with it.

**The safety override that routing forgot.** Some tasks must never go to the cheap model, whatever the confidence: medical advice, legal claims, irreversible actions. If the router has no override list, it will eventually send one of those tasks cheap, because the cheap model will eventually sound confident about it. Safety classes belong in the router as hard rules, not as a threshold the model can outvote.

> **Common mistake.** Treating the escalation rate as a property of the model. It is a property of the model *and* the task distribution *and* the threshold. Change the traffic, and the same model with the same threshold escalates at a different rate. Quote the rate with its traffic and its threshold, or do not quote it at all.

One more detail deserves a second look: the frontier returns ids, not options. That is a deliberate contract. The caller keeps the full option records and looks them up by id. If the frontier returned the records themselves, the caller could mistake a frontier entry for a routing decision — and a frontier entry is not a decision, it is a candidate. The id is the smallest honest output.

<a name="chapter-section-6"></a>

## 6. The hard question: what does a cascade actually cost?

So far the frontier has told us which options are worth considering, but it has not told us what a cascade costs. That is the hard question, because the obvious answer is wrong, and the wrong answer is the one that gets quoted in meetings.

The wrong answer is the weighted average. Cheap model costs $c$, expensive model costs $C$, escalation rate $e$: so the expected cost is $(1 - e) \cdot c + e \cdot C$, the cost of the tasks that stay cheap plus the cost of the tasks that escalate. That formula describes a router that picks one model per task. It does not describe a cascade.

A cascade is sequential. Every task starts on the cheap model and pays $c$. Then a fraction $e$ of tasks escalates and pays $C$ *as well*. The cheap attempt is not refunded. The expected cost is therefore:

$$E = c + eC$$

Here $E$ is the expected cascade cost per task, $c$ is the cheap model's cost, $e$ is the escalation rate (a fraction between $0$ and $1$), and $C$ is the expensive model's cost. Read the formula as a story: you always pay $c$, and sometimes you pay $C$ on top.

Work it out for numbers you can feel. Take $c = 1$, $C = 5$, $e = 0.2$. The wrong formula gives $(1 - 0.2) \cdot 1 + 0.2 \cdot 5 = 0.8 + 1.0 = 1.8$. The right formula gives $E = 1 + 0.2 \cdot 5 = 1 + 1.0 = 2.0$.

The difference is $0.2$ per task — the cheap attempts on escalated tasks, which the weighted average silently refunds. At ten thousand tasks a day, that is 2,000 units a day of cost the budget never saw coming.

The deep dive's counterexample makes the same point with different numbers: $c = 1$, $C = 8$, $e = 0.25$ gives $E = 1 + 0.25 \cdot 8 = 1 + 2 = 3$, not $2.75$. The weighted average would say $0.75 \cdot 1 + 0.25 \cdot 8 = 0.75 + 2.0 = 2.75$. Again the gap is exactly the refunded cheap attempts: $e \cdot c = 0.25 \cdot 1 = 0.25$.

![Cost versus escalation rate: cascade line from 1 rising with slope 5, crossing always-large at e = 0.8](../../docs/diagrams/textbook/36-cascade-cost.svg)

**Figure 36.3.** Cascade cost E = 1 + 5e rises from always-cheap and meets always-large at e = 0.8; past that point the cascade costs more than using the large model for everything. Synthetic teaching numbers from Section 6 (c = 1, C = 5), not measurements.
The chart would show the cascade line starting at 1 and rising with slope $C = 5$; it meets always-large when $e = 0.8$.

Now ask when the cascade stops being worth it. The cascade beats always-large when $E < C$, which is $c + eC < C$, which rearranges to $e < 1 - c/C$. Call that breakeven rate $e^*$:

$$e^* = 1 - \frac{c}{C}$$

Here $e^*$ is the highest escalation rate at which the cascade still saves money, $c$ is the cheap cost, and $C$ is the expensive cost. For $c = 1$ and $C = 5$, the breakeven is $e^* = 1 - 1/5 = 0.8$. If more than 80% of tasks escalate, the cascade costs more than just using the large model for everything — you are paying for a cheap attempt on nearly every task and then paying for the large model anyway.

At $e = 1$, the cascade costs $E = 1 + 5 = 6$, which is worse than always-large at $5$. The cascade only saves money when most tasks stay cheap.

Check the other numbers from the lab's examples the same way. With $c = 1$, $C = 5$, $e = 0.3$, the cost is $E = 1 + 0.3 \cdot 5 = 2.5$, against $5$ for always-large — a saving of $2.5$ per task, or 50%. With $c = 2$, $C = 10$, $e = 0.1$, the cost is $E = 2 + 0.1 \cdot 10 = 3.0$.

And the two edge cases pin the line down: at $e = 0$ the cascade costs $E = 1$, exactly always-cheap; at $e = 1$ it costs $E = 6$, worse than always-large. All six numbers were computed from the formula above, not measured from a live system — they are arithmetic, and that is their strength: they hold for any cascade with those parameters.

> **Key idea.** A cascade saves money only when escalation is rare. The breakeven rate $e^* = 1 - c/C$ is the line in the sand. If your measured escalation rate is above it, stop tuning the threshold and stop cascading — send the tasks straight to the large model.

Latency follows the same logic, and it is worse. An escalated task pays both latencies in series: cheap latency plus large latency, plus the routing overhead. With the Section 3 numbers, an escalated task takes $120 + 1500 = 1620$ ms, which is slower than just using the large model at $1500$ ms.

The cascade's average latency can still be lower than always-large, because most tasks never escalate — but its tail latency is always worse. If the task has a deadline, price the cascade at its tail, not its average.

<a name="chapter-section-7"></a>

## 7. From code to geometry

Up to now the frontier has been a list of ids. It is useful to step back and see it as a shape, because the shape makes the trade-off visible — and a visible trade-off can be argued about in a design review.

Put cost on the horizontal axis and quality on the vertical axis. Each option is a point. The frontier is the upper-left staircase: the points that no other point beats on both axes at once. Small sits at the far left and low down: cheapest, lowest quality. Large sits at the far right and high up: most expensive, highest quality.

Medium sits on the step between them. Waste sits below the staircase: medium is up and to the left of it, so waste is inside the dominated region and the staircase passes it by.

The staircase has a slope between each pair of neighboring points, and the slope is the price of quality. From small to medium, quality rises by $0.88 - 0.80 = 0.08$ while cost rises by $3 - 1 = 2$, so the price is $2 / 0.08 = 25$ cost units per unit of quality.

From medium to large, quality rises by $0.93 - 0.88 = 0.05$ while cost rises by $8 - 3 = 5$, so the price is $5 / 0.05 = 100$ cost units per unit of quality. The second step of quality costs four times as much as the first. That is diminishing returns, drawn as a staircase: each step up is steeper than the last.

![Cost-quality scatter with a staircase through small, medium and large; waste below in the dominated region](../../docs/diagrams/textbook/36-staircase.svg)

**Figure 36.4.** Cost against quality: the staircase runs through small, medium, and large, and waste sits below it in the dominated region. The first step costs 25 per unit of quality, the second 100 — quality gets pricier as you climb. Teaching numbers from Section 7.

Latency adds a third axis, and the staircase becomes a surface. The lab's dominance test already works in three dimensions — that is why it checks all three numbers — but a three-dimensional frontier cannot be drawn on a page. The practical way to read it is to fix one axis: for example, list the frontier among options whose latency is under $500$ ms, which in the Section 3 table leaves small and medium only, since large takes $1500$ ms and waste takes $900$ ms. A latency budget is a filter on the frontier, not a fourth objective.

A policy $\pi(m|x)$ describes the probability of choosing model $m$ given task features $x$. Here $\pi$ is the routing policy, $m$ is the chosen model, $x$ is the task, and $|$ reads as "given": $\pi(m|x)$ is the probability of routing task $x$ to model $m$. That notation draws the boundary between the two halves of the system precisely.

The frontier lives in the space of options: it says which models are worth considering at all. The policy lives in the space of tasks: it says which frontier option each task gets. When something goes wrong, that boundary tells you where to look. If the frontier is wrong, fix the measurements. If the routing is wrong, fix the policy.

<a name="chapter-section-8"></a>

## 8. The mathematics of thresholds

Everything so far has been about comparing finished options. Now step back and ask how the escalation threshold itself is chosen, because the threshold is where the cascade's cost and quality are actually decided.

Start with the pieces. Each task has a confidence score $s$ from the cheap model, a number between $0$ and $1$. The cascade escalates when $s$ falls below a threshold $t$: escalate if $s < t$, accept the cheap answer otherwise. The escalation rate $e$ is then a function of the threshold, $e(t)$: raise $t$ and more tasks escalate; lower $t$ and fewer do. The expected cost follows from Section 6:

$$E(t) = c + e(t) \cdot C$$

Here $E(t)$ is the expected cascade cost at threshold $t$, $c$ is the cheap cost, $e(t)$ is the escalation rate at that threshold, and $C$ is the expensive cost. The cost is a function of the threshold only through $e(t)$ — the threshold does not change the prices, it changes how often the expensive price is paid.

Quality works the same way, with one more ingredient. Let $q_{\text{cheap}}$ be the quality of accepted cheap answers and $q_{\text{large}}$ the quality of escalated answers. Then the cascade's overall quality is a mixture:

$$Q(t) = (1 - e(t)) \cdot q_{\text{cheap}}(t) + e(t) \cdot q_{\text{large}}$$

Here $Q(t)$ is the cascade's overall quality at threshold $t$, $e(t)$ is the escalation rate, $q_{\text{cheap}}(t)$ is the quality of the cheap answers that were accepted at this threshold, and $q_{\text{large}}$ is the quality of the escalated answers. Notice that $q_{\text{cheap}}(t)$ depends on $t$ too: raising the threshold removes the least-confident cheap answers from the accepted set, so the ones that remain are better on average.

That is the mechanism by which a threshold buys quality — it does not make the cheap model better, it stops accepting its worst answers.

Now the sweep. Imagine measuring $e(t)$ at three thresholds on a validation set — these are teaching numbers, chosen to show the shape, not measurements from a live system:

| Threshold $t$ | Escalation $e(t)$ | Cost $E(t) = 1 + 5e(t)$ | Accepted cheap quality $q_{\text{cheap}}(t)$ |
|---|---|---|---:|
| 0.5 | 0.10 | 1.50 | 0.82 |
| 0.7 | 0.30 | 2.50 | 0.88 |
| 0.9 | 0.60 | 4.00 | 0.92 |

Read the table as a story. At $t = 0.5$, only 10% of tasks escalate, the cost is $1.50$, and the accepted cheap answers score $0.82$. At $t = 0.9$, 60% escalate, the cost is $4.00$, and the accepted cheap answers score $0.92$ — but the cascade is now barely cheaper than always-large at $5$. Each row is a point on the cost-quality frontier of Section 7, and the threshold is the knob that moves you along it.

Work the overall quality at $t = 0.7$ by hand, assuming escalated answers score $q_{\text{large}} = 0.95$. Then $Q(0.7) = (1 - 0.30) \cdot 0.88 + 0.30 \cdot 0.95 = 0.70 \cdot 0.88 + 0.285 = 0.616 + 0.285 = 0.901$. The cascade scores $0.901$ overall at a cost of $2.50$, against $0.95$ for always-large at $5$ and $0.80$ for always-cheap at $1$ — assuming the always-cheap $0.80$ from the Section 3 table.

That is the trade-off, priced: you give up $0.049$ of quality and save $2.50$ per task. Whether that is a good deal is a business decision, and now it is a decision with numbers attached.

Now the assumptions, because they matter as much as the formulas. The derivation assumed confidence is calibrated — that a score of $0.7$ means the cheap answer is right about 70% of the time. Real confidence scores are often miscalibrated, usually overconfident, which is why Section 5's confidently-wrong failure is the most dangerous one.

It assumed the validation set matches live traffic. And it assumed $q_{\text{large}}$ does not depend on which tasks escalate — but escalated tasks are the hard ones, so the large model's quality on them is probably lower than its quality on average tasks. Treat $Q(t)$ as a planning model, not a measurement.

Its value is what it motivates: sweep the threshold on validation data, price each row, and pick the row you can defend.

<a name="chapter-section-9"></a>

## 9. The cost of checking everything

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what the frontier computation itself costs, and what that cost means for a router with many options.

Look again at the code. For each option `a`, the function checks every option `b` — including `a` itself — and asks whether `b` dominates `a`. With $n$ options, that is $n$ checks per option, and $n$ options, so the total number of dominance checks is $n^2$. Each check compares three numbers and is constant-time work, so the total work is $O(n^2)$, where $n$ is the number of options and $O(n^2)$ means the work grows with the square of the option count.

Work it out for numbers you can feel. With $n = 4$ options, the Section 3 example performs $4^2 = 16$ dominance checks — or 12 ordered pairs between distinct options, since the 4 self-checks are trivially false and cost almost nothing. With $n = 10$ options, that is $100$ checks.

With $n = 100$ options, it is $10{,}000$ checks. With $n = 1{,}000$ options, it is $1{,}000{,}000$ checks. The frontier computation is cheap for the handful of models a team actually runs, and it stays cheap, because nobody routes between a thousand models.

But the quadratic cost has a sharper edge when the options are not models but configurations: every model crossed with every prompt, every temperature, every retrieval setting. A grid of $10$ models $\times$ $10$ prompts $\times$ $10$ temperatures is $1{,}000$ options and $1{,}000{,}000$ checks, and each check is cheap but each option's quality number is expensive — it had to be measured.

The real cost of a large frontier is not the $O(n^2)$ comparison. It is the measurement: every option needs a quality number, and quality numbers come from evaluation runs. Measure fewer options, or measure them cheaply first and precisely later. That is the subject of Lesson 33, paired evaluations: compare options on the same tasks, so that a small quality difference is a real difference and not evaluation noise.

The same quadratic growth appears in a second place, and it is worth naming. A router that scores every task against every model — a learned router with $n$ models — pays $n$ scoring calls per task. With $n = 3$ that is fine. With $n = 30$ it is a tax on every single task, and it can cost more than the cascade it was meant to optimize.

The fix is the same as for the frontier: prune first, route second. Use the frontier to cut the candidate list to a handful, then let the router choose among the survivors.

![A 4 by 4 dot grid labelled 4 options, 16 checks beside a dense grid labelled 1000 options, 1,000,000 checks](../../docs/diagrams/textbook/36-checks-grid.svg)

**Figure 36.5.** Dominance checks grow with n²: 4 options need 16 checks, 1000 options need 1,000,000. Measure less, prune first.

Notice the pattern across Sections 6, 8, and 9. All three are the same kind of argument: a small per-unit cost, repeated across many tasks or many options, becomes a structural problem. The response is also the same in all three cases: do not just try harder. Change the structure — fewer options on the frontier, a threshold chosen on validation data, a cascade that only pays the expensive price when it must. That is what agent engineering is.

<a name="chapter-section-10"></a>

## 10. Cascade, router, and direct routing

Three mechanisms from Section 2 deserve a fuller treatment now that you have seen the frontier and the cost formula working, because choosing between them is the first architectural decision in any routing project, and it is easy to get wrong.

A **cascade** always starts cheap and escalates on low confidence. It is simple, it needs no task features, and its cost formula is one line. Its weakness is the one from Section 6: every escalated task pays for a cheap attempt that was doomed, and its latency tail is the sum of both stages. Use a cascade when the cheap model is right most of the time and the cost gap is large — $c = 1$ against $C = 8$, not $c = 7$ against $C = 8$.

A **direct router** sends each task straight to one model, using task features: length, topic, safety class, user tier. It never pays for a doomed cheap attempt, and its latency is a single model's latency. Its weakness is that it needs features and a policy, and a wrong routing decision has no second chance — there is no escalation to rescue it. Use a direct router when the task's difficulty is visible before any model runs, for example when a safety class or a known-hard topic decides the model.

**Always-large** is the baseline both mechanisms must beat. It has the best quality, the worst cost, and the simplest operational story: one model, one latency, no routing code to maintain. Its weakness is only money. Use it when quality is non-negotiable, when the traffic is small, or when the routing code would cost more to build and maintain than the model calls it saves.

These three compose. A direct router can send easy tasks to a cascade and hard tasks straight to the large model. A cascade can sit inside a router's cheap branch. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Start with always-large and measure the bill. Add a cascade only when the cheap model is right most of the time. Add a direct router only when the task's difficulty is visible before the model runs. Never build all three at once.

The common failure is the reverse: reaching for a learned router with task embeddings to solve a problem that a cascade with a confidence threshold handles cleanly. Each additional mechanism adds cost, latency, and failure surfaces. A support queue does not need a committee. If you find yourself designing a router that needs its own training data for a task you could describe in a paragraph, stop and try the cascade first.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real money.

> **Misunderstanding 1 — "The cheapest model is the cheapest system."** No. A cheap model that escalates often, or that produces wrong answers a human must fix, costs more than the expensive model. Price the cascade with $E = c + eC$, including the escalation rate, and price the rework too.

> **Misunderstanding 2 — "Confidence is accuracy."** No. Confidence is the model's self-assessment, and small models are often confidently wrong. A threshold on an uncalibrated score is a guess with a number attached. Calibrate on held-out data, and add a second signal that does not depend on the model's opinion of itself.

> **Misunderstanding 3 — "The frontier picks the best model."** No. The frontier removes the models that are wrong for everyone. Choosing among the survivors is a decision about what you value — cost, quality, or latency — and the frontier cannot make it for you.

> **Misunderstanding 4 — "A lower escalation rate is always better."** No. A lower rate saves money, but it also means fewer tasks reach the strong model, and quality falls with it. The rate is a knob, not a score. Judge it by the cost-quality row it produces, not by its size.

> **Misunderstanding 5 — "Routing is a model problem."** No. Routing is a measurement problem with a model attached. The frontier, the threshold, and the escalation rate are all only as good as the quality numbers underneath them. If the measurements are stale or unrepresentative, the router will confidently optimize the wrong thing.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of pricing a routing decision by hand before trusting it.

### Q1 · Beginner: read the frontier

**Question.** Four options: A quality $0.9$, cost $4$, latency $800$; B quality $0.8$, cost $1$, latency $100$; C quality $0.85$, cost $2$, latency $300$; D quality $0.85$, cost $3$, latency $300$. Which options are on the frontier, and why?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Check D first. Compare D with C: same quality $0.85$, same latency $300$, but C costs $2$ while D costs $3$. C is no worse on quality and latency and strictly better on cost, so C dominates D. D is out. Check A against C: A has higher quality ($0.9 > 0.85$) but higher cost ($4 > 2$) and higher latency ($800 > 300$), so neither dominates.

Check A against B: A has higher quality, B is cheaper and faster, so neither dominates. Check C against B: C has higher quality, B is cheaper and faster, so neither dominates. The survivors are A, B, and C.

**Answer.** `['a', 'b', 'c']` — D is dominated by C.

**What this teaches.** Dominance needs a strict win on at least one axis. C and D tie on two axes and differ on one, and that one difference is enough. Ties do not protect an option; they only protect it when it ties on *every* axis, as the identical-twin test in Section 4 shows.

</details>

### Q2 · Calculation: price the cascade

**Question.** A cheap model costs $2$, an expensive model costs $10$, and 10% of tasks escalate. What is the expected cascade cost per task? At what escalation rate does the cascade stop saving money versus always-large?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The cascade always pays the cheap cost, then pays the expensive cost on the escalated fraction: $E = c + eC = 2 + 0.10 \cdot 10 = 2 + 1 = 3$. Always-large costs $10$, so the cascade saves $7$ per task. The breakeven rate is $e^* = 1 - c/C = 1 - 2/10 = 0.8$. If more than 80% of tasks escalate, the cascade costs more than always-large.

**Answer.** $E = 3$ per task; breakeven at $e^* = 0.8$.

**What this teaches.** Do not use the weighted average $(1 - e)c + eC$, which would give $0.9 \cdot 2 + 0.1 \cdot 10 = 2.8$ — it refunds the cheap attempts on escalated tasks, and those attempts were paid for. The gap is $e \cdot c = 0.2$ per task, and it is the most commonly mispriced term in routing.

</details>

### Q3 · Coding: implement and test the frontier

**Question.** Add tests for an empty input, identical twins, and a case where the cheapest option is dominated.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The trick to testing "this must not happen" is a case where the naive implementation fails. The cheapest option can still be dominated: take cheap quality $0.5$, cost $1$, latency $100$, and a second option quality $0.6$, cost $1$, latency $90$. The second is better on quality and latency and equal on cost, so it dominates the cheapest option, and the frontier must not contain it. A test that only checks "cheapest is always on the frontier" would be wrong, and this case is what catches it.

```python
assert frontier([]) == []
assert frontier([
    {'id': 'a', 'quality': .8, 'cost': 1, 'latency': 1},
    {'id': 'd', 'quality': .8, 'cost': 1, 'latency': 1},
]) == ['a', 'd']
cheap = {'id': 'cheap', 'quality': .5, 'cost': 1, 'latency': 100}
better = {'id': 'better', 'quality': .6, 'cost': 1, 'latency': 90}
assert frontier([cheap, better]) == ['better']
```

Trace the third assertion: `better` is no worse on cost ($1 = 1$), strictly better on quality ($0.6 > 0.5$) and latency ($90 < 100$), so it dominates `cheap`. The frontier is `['better']`. These three assertions are real runs of the reference code, not predictions.

**What this teaches.** Edge cases are the contract. The empty input, the tie, and the dominated cheapest option each pin down one clause of the dominance test. If you change any comparison direction, one of these three fails first.

</details>

### Q4 · Intermediate: choose a threshold honestly

**Question.** Design a threshold sweep that does not fool itself: how do you pick $t$ without tuning on the test set?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference design.** Start from the runnable minimal answer in [solution.py](solution.py): the frontier over candidate thresholds, where each threshold is an option with measured cost and quality. Freeze a task set and split it into validation and held-out portions before any threshold is examined. For each candidate threshold, run the cheap model on the validation tasks, escalate by the rule $s < t$, and record the escalation rate, the expected cost $E = c + eC$, and the overall quality from Section 8's mixture formula.

Plot the cost-quality rows and pick the threshold whose row you can defend — not the cheapest row, and not the highest-quality row, but the row whose trade-off matches the product's requirement. Then, and only then, evaluate the chosen threshold once on the held-out set and report that number as the result.

Add a safety-class override: tasks in a high-risk class escalate regardless of confidence, and report their escalation rate separately. Measure the p95 latency of escalated tasks, not just the mean, and check it against the deadline. Tune the threshold on frozen fixtures — fast success, slow success, confidently wrong — and measure false non-escalation as well as cost. A threshold tuned only to save money will be tuned to accept wrong answers.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that the new router improves on always-large?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze a task suite that covers easy tasks, hard tasks, confidently-wrong cheap answers, and high-risk safety-class tasks. For each task, record the expected answer quality, the allowed models, and the budgets. Run always-cheap, always-large, and the cascade against the same tasks, the same models, and the same budgets.

Report overall quality, expected cost per task from $E = c + eC$, the escalation rate with its threshold and traffic, the p95 latency of escalated tasks, and the false non-escalation rate — the fraction of wrong cheap answers that were accepted without escalation.

For stochastic models, use paired tasks and record model versions and seeds, so that the comparison measures the router rather than the luck of a particular sample. Prefer always-large when it is sufficient. Enable a cascade when the cheap model is right most of the time. Add a direct router only when the task's difficulty is visible before the model runs.

**Limits.** A frozen suite establishes mechanism behavior, not live-model quality. A threshold that is perfect on validation data can still fail on live traffic with a different task mix or a miscalibrated confidence score. Production requires online evaluation against service-level objectives, continuous re-measurement of quality numbers, and a rollback to always-large when the escalation rate crosses the breakeven $e^*$. State these limits in the report, alongside the results.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

Routing trades quality, cost, and latency at once, and the Pareto frontier is the honest way to compare options: it removes the ones no rational decision would pick and leaves the trade-offs visible. A cascade always pays the cheap cost and sometimes pays the expensive one too, so its expected cost is $E = c + eC$, not a weighted average, and it only saves money while the escalation rate stays below $e^* = 1 - c/C$.

Confidence is the cascade's steering wheel, and an uncalibrated or confidently-wrong cheap model steers it into the wall — so calibrate on held-out data and keep a second signal that does not depend on the model's opinion of itself. Thresholds are knobs that move you along the cost-quality frontier, and the right row is the one you can defend, not the cheapest one.

The frontier computation costs $O(n^2)$ dominance checks, which is cheap for models and expensive for measured configurations, so prune first and route second. And routing is a measurement problem with a model attached: if the quality numbers are stale, the router will confidently optimize the wrong thing.

**Self-check.** Can you explain dominance and the frontier without naming a model? Can you derive $E = c + eC$ and the breakeven $e^* = 1 - c/C$ from the cascade's story, and say why the weighted average is wrong? Can you write a new assertion, add it to the tests, and show it failing on an implementation with a flipped comparison?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 36-model-routing --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into cascade calibration and threshold sweeps. Lesson 37 turns from choosing between models to checking what a model says — the point where routing stops being the whole story and grounding begins.
