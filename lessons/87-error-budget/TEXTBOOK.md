# SLO error budgets and burn rates

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Core · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lesson 15, observability, especially the idea that a service is measured by what its users experience

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have computed an error budget by hand and in code, and you will know exactly what a burn rate of 2 means. Second pass: Sections 5–9, then re-run the worked example with your own windows and thresholds and change one variable at a time.

The mathematics in Section 8 is the reason the engineering in Sections 6 and 7 exists. Read them in that order and the formulas will feel earned rather than imposed.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A question that needs a budget, not a pager](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the budget](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: how fast is the budget really going?](#chapter-section-6)
- [7. From a burn rate to an alert](#chapter-section-7)
- [8. The mathematics of exhaustion](#chapter-section-8)
- [9. The cost of watching](#chapter-section-9)
- [10. Availability, correctness, latency](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A question that needs a budget, not a pager

An SLO of 99.9% sees 20 failures in 10,000 calls. How much error budget is left?

![Three-panel example: Compute allowed failures — 10,000 × 0.001 = 10 — The window allows ten failures. / Compare observed failures — 20 observed; −10 remaining — The budget is already overspent by ten. / Express the burn rate — Burn rate = 20 / 10 = 2 — Spending at twice the sustainable rate.](../../docs/diagrams/textbook/87-mobile-example.svg)
**Figure 87.1.** Spending at twice the sustainable rate.

Imagine you run a support agent that serves a million requests a month. Your service-level objective says 99.9% of requests must succeed. One Tuesday the pager fires at 3 a.m.: the error rate has spiked to 1%. Your first instinct is to roll back immediately, wake the team, and stop the bleeding.

Your second instinct is to wait — maybe it is a blip, maybe it will pass. Both instincts are guesses, and neither one knows the number that actually matters: how much of the month's error budget has this spike already consumed, and how fast is it consuming the rest?

A service-level objective without a budget is a wish. "99.9% must succeed" sounds precise, but it says nothing about what happens when the service fails 0.2% of the time for an hour, or 1% of the time for a day. The error budget turns the wish into arithmetic: 0.1% of a million requests is a thousand failures a month, and every failure spends from that thousand.

The burn rate turns the arithmetic into a speedometer: an error rate ten times the allowed rate is a burn rate of 10, and at that speed the month's budget lasts three days, not thirty.

The fix is not a stricter objective. The fix is to measure the budget the way you would measure money: how much is allowed, how much is left, and how fast it is being spent. That is what this chapter builds, in five lines of code and four worked windows you can check by hand.

> **Key idea.** An SLO is a budget, not a threshold. It allows a definite number of failures per window, and the burn rate says how fast those failures are being spent. A burn rate above 1 spends the budget faster than it can be sustained; a burn rate of 10 spends a month's budget in three days.

That is the whole idea. The rest of this chapter is the measurement that makes it checkable: how to compute what is allowed, what remains, and how fast it is burning — and how to tell a spike that deserves a rollback from noise that deserves to be ignored.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any formula, any code, or any alert, there are five words. Learn them properly and the rest of the chapter is variations on a theme. Rush past them and every later section will feel mysterious.

### SLI

A service-level indicator is the measured quantity: the fraction of requests that succeeded, or the fraction that were fast enough, over a window. Here the SLI is a success rate, such as 0.99, measured over the requests in the window.

### SLO

A service-level objective is the target the SLI must meet: a number such as 0.99 or 0.999, promised over a window such as 30 days. Here the SLO is $S$, and the allowed failure fraction is $1 - S$.

### error budget

The error budget is the number of failures the SLO allows in a window: allowed failures $= (1 - S) \times N$, where $S$ is the SLO and $N$ is the number of requests in the window. It is a count, not a rate, and it is spent by failures and refilled when the window rolls forward.

### burn rate

The burn rate is the observed error rate divided by the allowed error rate: burn $= (\text{failures}/N)/(1 - S)$, where $failures/N$ is the observed error fraction and $1 - S$ is the allowed error fraction. A burn rate of 1 spends the budget exactly as fast as it is granted; above 1 spends it faster; below 1 spends it slower.

### window

A window is the period the SLO covers: 30 days, 7 days, 1 hour. The window decides what the budget means, because the same error rate consumes a different fraction of a 1-hour budget than of a 30-day budget. A burn rate without a window is a speed without a distance.

Notice what is missing from these definitions. There is no mention of a particular service, a particular alerting tool, or a particular paging policy. That is deliberate. An error budget is a property of a count of requests and a target, not of a monitoring stack. You can compute all of it with a thousand requests and a pocket calculator. That is exactly what this chapter does.

Two distinctions prevent the most common confusions later. First, **a budget is not a threshold**. A threshold says "alert when the error rate exceeds 1%." A budget says "you may spend a thousand failures this month, and here is how many are left." The threshold is a line; the budget is an account.

Second, **a burn rate is not an exhaustion date**. A burn rate of 2 says the budget is being spent twice as fast as it is granted. How soon it runs out depends on how much is left and how the traffic changes — and Section 8 derives exactly that relationship.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us watch a single tiny window go through the whole computation. One thousand requests, twenty failures, SLO 0.99:

| Quantity | Symbol | Computation | Value |
|---|---|---|---:|
| Requests | $N$ | given | 1,000 |
| Failures | $F$ | given | 20 |
| SLO | $S$ | given | 0.99 |
| Allowed failures | $(1 - S)N$ | $0.01 \times 1000$ | 10 |
| Remaining budget | allowed $- F$ | $10 - 20$ | $-10$ |
| Observed error rate | $F/N$ | $20/1000$ | 0.02 |
| Burn rate | $(F/N)/(1 - S)$ | $0.02/0.01$ | 2.0 |

Run the code and it returns exactly what the hand computation gives:

```python
from solution import budget
budget(1000, 20, .99)
# (10.000000000000009, -9.999999999999991, 1.9999999999999982)
```

Read the return value as the triple (allowed, remaining, burn): 10 allowed, −10 remaining, burn 2.0. The long floating-point tails — 10.000000000000009 instead of 10 — are binary floating-point representation, not a different answer; the test in [test_lab.py](test_lab.py) uses `assertAlmostEqual` for exactly this reason. The meaning is exact in decimal: ten failures allowed, twenty observed, ten over budget, burning twice as fast as sustainable.

Three more windows, each a real run of the code, show the range of what the three numbers can say:

| Window | Call | Allowed | Remaining | Burn |
|---|---|---:|---:|---:|
| 10,000 requests, 100 failures, SLO 0.999 | `budget(10000, 100, .999)` | 10 | $-90$ | 10 |
| 10,000 requests, 10 failures, SLO 0.999 | `budget(10000, 10, .999)` | 10 | 0 | 1.0 |
| 10 requests, 1 failure, SLO 0.99 | `budget(10, 1, .99)` | 0.1 | $-0.9$ | 10 |
| 0 requests, 0 failures, SLO 0.99 | `budget(0, 0, .99)` | 0 | 0 | undefined (`None`) |

Every cell in this table is a real run of the code, not a prediction. Run `budget(10000, 100, .999)` yourself and you will get `(10.000000000000009, -89.99999999999999, 9.999999999999991)` — allowed 10, remaining −90, burn 10.

Three things in this table deserve attention.

First, **a negative remaining budget is not an error**. It is the measurement doing its job: the window has spent ten more failures than the SLO allows, and the −10 says so plainly. The code returns the negative number rather than clamping it to zero, because clamping would hide the overshoot. A budget that cannot go negative cannot tell you how far over you are.

Second, **the same burn rate can mean very different things**. The 10,000-request window with 100 failures and the 10-request window with 1 failure both burn at 10 — but the first is a hundred failures of evidence and the second is a single failure. A burn rate is a ratio, and a ratio with a tiny denominator is noisy evidence. Section 5 returns to why a burn rate of 10 on ten requests should not wake anyone up.

Third, **at zero requests the burn rate is undefined, not zero**. With no traffic there is no observed error rate to divide, so the code returns `None`. That `None` is a deliberate design decision, not a missing value. A system that reports "burn 0" during an outage with no traffic has confused "no requests" with "no errors" — and an outage with no traffic is precisely when the denominator has vanished, not when the service is healthy. Section 5 returns to why that distinction matters in production.

![Error budget as a fuel tank](../../docs/diagrams/textbook/87-fuel-tank.svg)

**Figure 87.2.** A monthly error budget drains like fuel: 10 failures is a small dip, 500 is half spent, and −10 means the window spent ten more failures than the SLO allows.

<a name="chapter-section-4"></a>

## 4. Building the budget

Here is the complete computation. It is five lines long, and you should read every one of them, because there is nothing else hiding behind it — no framework, no hidden state, no magic.

```python
def budget(total,failures,slo):
    if type(total) is not int or type(failures) is not int or not 0<=failures<=total or not 0<slo<1:
        raise ValueError("invalid SLO observation")
    allowed=(1-slo)*total
    return allowed,allowed-failures,failures/allowed if total else None
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

The guard clause, `if type(total) is not int or type(failures) is not int or not 0<=failures<=total or not 0<slo<1`, rejects four things at once: a total or failure count that is not an integer, more failures than requests, and an SLO outside the open interval $(0, 1)$. Note the strict type check: `type(total) is not int` rejects booleans too, because in Python `True` is an instance of `int`, and a total of `True` would be a total of one request wearing a boolean's clothes.

Note also the strict inequalities on the SLO: an SLO of 1 would allow zero failures and make the burn rate a division by zero, and an SLO of 0 would allow every failure and make the budget meaningless. The test in [test_lab.py](test_lab.py) checks the boundary: `budget(1, 2, .99)` must raise `ValueError`, because two failures out of one request is not an observation.

`allowed=(1-slo)*total` is the error budget itself: the allowed failure fraction times the number of requests. For the worked example, $(1 - 0.99) \times 1000 = 0.01 \times 1000 = 10$. For a million requests at SLO 0.999, it is $0.001 \times 1000000 = 1000$ failures a month. The budget is a count, and it scales with traffic: twice the requests, twice the allowed failures, at the same SLO.

That scaling is the reason a burn rate — a ratio — is the right speedometer, and an absolute failure count is not.

The return line, `return allowed,allowed-failures,failures/allowed if total else None`, produces the three numbers in one tuple: the allowed failures, the remaining budget, and the burn rate. Read the burn rate carefully, because it is written in a form that is easy to misread: `failures/allowed` is the observed failures divided by the allowed failures.

Since allowed is $(1 - S) \times N$, that ratio equals $(F/N)/(1 - S)$ — the observed error rate divided by the allowed error rate, exactly the definition from Section 2. The two forms are the same number, and the code's form is the cheaper one to compute. The conditional at the end is the whole story of the zero-traffic row in Section 3: when `total` is 0, `allowed` is also 0, and the division would be a `ZeroDivisionError`, so the function returns `None` instead.

Undefined is a value with a meaning. It says "there is no burn rate here," which is the truth. Returning 0.0 would say "the service is burning nothing," which is a lie told during an outage.

### Trying it with the worked example

Run the function on the four windows from Section 3 and check every number against the hand computation:

```python
from solution import budget
assert budget(1000, 20, .99)[0] == 10.000000000000009  # allowed, up to float noise
a, r, b = budget(1000, 20, .99)
assert abs(a - 10) < 1e-9 and abs(r + 10) < 1e-9 and abs(b - 2) < 1e-9
assert budget(0, 0, .99) == (0, 0, None)
assert budget(10000, 100, .999)[2] > 9.99  # burn 10
```

Trace the first assertion by hand before you run it. Allowed is $0.01 \times 1000 = 10$. Remaining is $10 - 20 = -10$. Burn is $20/10 = 2$. The test in [test_lab.py](test_lab.py) asserts the same three numbers with `assertAlmostEqual`, which tolerates the floating-point tails. The third assertion is the zero-traffic case: total 0, failures 0, allowed 0, remaining 0, burn `None`. Zero requests is not zero burn. It is no measurement at all, and the `None` says so.

The assertions are not decoration. They are the contract, written as checks. Run them with `python scripts/check.py 87-error-budget --exercise` after implementing [exercise.py](exercise.py).

### What this code is not

This is not an alerting system. Nothing here decides when to page, when to freeze a rollout, or when to roll back; the burn rate is an input to those decisions, and Section 7 says how to use it. This is not a multi-window computation either; it evaluates one window at a time, and combining windows is your job, covered in Section 7.

And this is not a production SLO pipeline — it has no time-series storage, no rolling window, and no definition of which requests count in the denominator. That definition is a policy decision, not a function, and Section 5 states why it matters.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A computation that only works when everything goes right is a demo. The interesting part of the design is the failure exits, because a production service meets far more confusing inputs than clean ones. There are four failure modes in this chapter, and one silent danger outside the code.

**Invalid inputs.** More failures than requests, a non-integer count, an SLO of 1 or 0 — all raise `ValueError` before any arithmetic. The test in [test_lab.py](test_lab.py) checks the boundary: `budget(1, 2, .99)` raises. The guard clause exists so that a broken caller fails loudly at the budget, instead of quietly reporting a burn rate computed from impossible data.

**An empty window.** At zero requests, the burn rate is `None`. The silent danger is what a caller does with that `None`. If downstream code treats it as 0.0 — "burning nothing, all clear" — then an outage that stops all traffic looks like perfect health, and the pager stays silent precisely when the service is down.

Any code that consumes this function must handle `None` explicitly: report "no traffic," not "zero burn." If your dashboard cannot display `None`, that is a dashboard bug, not a reason to substitute a number.

**A tiny denominator.** One failure in ten requests at SLO 0.99 burns at 10 — the same burn rate as a hundred failures in ten thousand requests at SLO 0.999. The numbers are identical and the evidence is not. A burn rate is a ratio, and a ratio computed from ten requests has a standard error so large that the difference between burn 10 and burn 1 is a single request.

The deep dive's layered experiment replays low-traffic windows for exactly this reason. The fix is a minimum-requests floor before alerting: do not page on a burn rate until the window holds enough requests for the rate to mean something.

**A burn rate above 1 that is not an emergency.** A burn rate of 2 says the budget is being spent twice as fast as granted. It does not say the budget is gone. If the window is 30 days and 29 days of budget remain, a burn rate of 2 for one day consumes about $2/30 \approx 6.7\%$ of the budget — noticeable, not fatal.

Section 8 derives the exact relationship. The mistake is to treat any burn above 1 as a page, which trains the team to ignore the pager, and then to miss the burn rate of 10 that actually matters.

> **Common mistake.** Reading the burn rate as a countdown. A burn rate of 10 does not mean "ten times faster, so the budget lasts one tenth of the window." It means that only if the traffic and the error rate stay constant — and they almost never do. A spike that lasts an hour at burn 10 consumes $10/720 \approx 1.4\%$ of a 30-day budget, not 10% of it. The burn rate is a speed; the window is the distance; and the remaining budget is the fuel. Confusing any one of the three for the others is how teams both overreact to blips and underreact to slow degradation.

**The silent danger: the denominator is undefined.** Nothing in this chapter's code decides which requests count in $N$. Do rejected requests count? Canceled ones? Requests that never reached the service? A denominator that includes retries double-counts failures; a denominator that excludes rejected requests hides them. Two teams with the same SLO and different denominators are running different objectives, and their burn rates are not comparable.

Define the denominator in writing — availability, correctness, and latency as separate SLIs, with rejected and canceled requests assigned explicitly — before you compare any two burn rates.

<a name="chapter-section-6"></a>

## 6. The hard question: how fast is the budget really going?

So far the burn rate has looked like a countdown: burn 2 means the budget lasts half as long. Now let us derive the actual relationship, because the countdown reading is wrong in exactly the way that causes both overreaction and underreaction.

The budget is granted over a window $W$, and it is spent at the burn rate $b$. The budget is consumed at $b$ times the granted rate, so the fraction of the window's budget consumed in a period $t$ at a sustained burn rate $b$ is:

$$\text{consumed} = b \times \frac{t}{W}$$

Here $b$ is the burn rate, $t$ is how long the burn lasts, and $W$ is the window length. The formula is linear because the budget is granted uniformly over the window: each hour grants $1/720$ of a 30-day budget, and burning at rate $b$ spends $b/720$ of it per hour.

Work it out for the numbers that matter. A burn rate of 2 sustained for 7 days of a 30-day window consumes $2 \times 7/30 \approx 0.467$ — about 46.7% of the month's budget in one week. That is the deep dive's warning made quantitative: a moderate burn sustained for a week is nearly half the budget gone, and it will not recover by itself, because the window does not refill until it rolls forward.

A burn rate of 10 sustained for 1 hour consumes $10/720 \approx 0.014$ — about 1.4% of the budget. The same burn rate of 10, sustained for 3 days, consumes $10 \times 3/30 = 1.0$ — the entire budget. The burn rate alone tells you nothing about the damage. The burn rate times the duration, divided by the window, does.

Now turn it around and ask how long the budget lasts. If the remaining budget is a fraction $r$ of the window's budget and the burn rate $b$ is sustained, the time to exhaustion is:

$$t_{\text{exhaust}} = \frac{rW}{b}$$

Here $r$ is the remaining budget as a fraction of the window budget, $W$ is the window length, and $b$ is the sustained burn rate. With a full budget ($r = 1$), a 30-day window, and a sustained burn of 2, the budget lasts $30/2 = 15$ days. With half the budget left ($r = 0.5$) at the same burn, it lasts 7.5 days.

With a burn of 10 and a full budget, it lasts 3 days. The countdown reading — "burn 10 means one tenth of the window" — is exactly this formula with $r = 1$. It is correct only when the budget is full and the burn is sustained. When either condition fails, the formula is the correction, and the countdown is the error.

And here is the case that breaks the countdown entirely. Take the 10-request window from Section 3: 1 failure, SLO 0.99, burn 10. The formula says the budget exhausts in $rW/b$ — but $r$ is negative already, the budget is overdrawn by 0.9 failures, and the "window" is ten requests, not thirty days.

The burn rate of 10 is a ratio computed from a single failure, and no formula can turn one failure into a forecast. The honest statement is not a time to exhaustion. It is "one failure in ten requests; not enough data to project." A burn rate without a denominator is a speed without a road, and Section 7's minimum-requests floor is the guardrail that keeps it from paging anyone.

> **Key idea.** Burn rate times duration, divided by the window, is the damage. A burn rate alone is a speed without a distance. A spike at burn 10 for an hour costs 1.4% of a 30-day budget; the same burn for three days costs all of it. Page on the damage, not on the speed.

This is why the chapter insists on reporting the window with the burn rate, and why Section 7 combines a fast short window with a slow long one. A single burn rate cannot distinguish a blip from a bleed. Two windows can.

![Duration matters more than height](../../docs/diagrams/textbook/87-burn-duration.svg)

**Figure 87.3.** Burn 10 for one hour costs 1.4% of a 30-day budget and barely moves the needle; burn 2 for seven days costs 46.7% and drains the gauge to half. Duration, not height, is the damage.

<a name="chapter-section-7"></a>

## 7. From a burn rate to an alert

You have a burn rate, a window, and a remaining budget. How do you actually decide when to page — and how do you avoid paging on noise? There are four steps, and the order matters.

**Step 1: define the denominator and the SLIs.** Before any alert exists, write down which requests count in $N$ and which do not: rejected, canceled, timed-out, retried. Define availability, correctness, and latency as separate SLIs, each with its own SLO and its own budget, because a single blended number hides which one is failing. If the denominator is not written down, two burn rates are not comparable, and no alert built on them is trustworthy.

**Step 2: use two windows, not one.** A single window cannot distinguish a blip from a bleed, so use a fast window for detection and a slow window for confirmation — the multi-window pattern from the SRE workbook. The classical pair for a 30-day window is a 1-hour window at burn 14.4 and a 6-hour window at burn 6.

The arithmetic is the Section 6 formula: 14.4 sustained for 1 hour consumes $14.4/720 = 0.02$, or 2% of the budget; 6 sustained for 6 hours consumes $6 \times 6/720 = 0.05$, or 5%. The fast window catches a severe spike within the hour; the slow window confirms that it is not a blip before paging.

Page only when both fire — or when the fast window alone shows a burn so severe that waiting for confirmation would cost more than a false page.

**Step 3: set a minimum-requests floor.** Do not alert on a burn rate until the window holds enough requests for the rate to mean something. One failure in ten requests is a burn rate of 10 and an anecdote, not an incident. The floor depends on the traffic: a service with a million requests a day can alert on an hour's data, while a service with a hundred requests a day may need a full day before any burn rate is stable enough to page on. Below the floor, log the burn rate and watch it; above the floor, alert on it.

**Step 4: tie the alert to an action.** A burn-rate alert that fires without a defined response is a pager that trains the team to ignore it. Define the action per SLI before the alert exists: freeze the rollout, roll back, shed load, or escalate to a human — and define the threshold at which each action triggers.

A burn rate of 2 for a day might mean "freeze the rollout." A burn rate of 10 for an hour might mean "page now." The alert is not the decision. The decision is written down in advance, and the alert is the trigger that executes it.

One more discipline, because it is the easiest to skip: **report the budget, not just the burn.** An alert that says "burn 10" without saying how much budget remains is unactionable: 10 with 90% remaining is a different incident from 10 with 5% remaining. Every alert, every dashboard, and every incident report should carry the three numbers from Section 3 — allowed, remaining, burn — together with the window. A burn rate without its budget is a speed without its fuel gauge.

<a name="chapter-section-8"></a>

## 8. The mathematics of exhaustion

Everything so far has been procedure. Now the question underneath it: what does an SLO mean in time, and how do the numbers connect? Both questions have exact answers, and both are worth deriving, because they decide whether a burn rate deserves a page or a shrug.

Start with the SLO in time. An SLO of $S$ over a window $W$ allows a failure fraction of $1 - S$, which over the window is a downtime allowance of $(1 - S) \times W$. For a 30-day window, $W = 30 \times 24 \times 60 = 43200$ minutes.

At SLO 0.999, the allowance is $0.001 \times 43200 = 43.2$ minutes a month. At SLO 0.99, it is $0.01 \times 43200 = 432$ minutes, or 7.2 hours a month. Those two numbers are the same SLOs from the worked examples, expressed in the unit humans actually feel: minutes of downtime. A team that cannot say its SLO in minutes does not understand its SLO.

Next, the burn rate identity. The burn rate is defined as the observed error rate divided by the allowed error rate:

$$\text{burn} = \frac{F/N}{1 - S}$$

Here $F$ is the observed failures, $N$ is the requests in the window, and $S$ is the SLO. Multiply the numerator and denominator by $N$ and the identity becomes $\text{burn} = F / ((1 - S)N) = F / \text{allowed}$, which is exactly the form the code computes: `failures/allowed`. The two forms are the same number, and the code's form is the one that never divides by a rate.

When $F$ equals the allowed failures, the burn is exactly 1: the window in Section 3 with 10 failures against 10 allowed burns at 1.0, neither over nor under. When $F$ is twice the allowed, the burn is 2. When $F$ is ten times the allowed, the burn is 10.

The burn rate is a ratio of counts, and every statement about it can be checked by counting.

Now the exhaustion formula from Section 6, derived rather than asserted. The budget is granted uniformly over the window, so in a period $t$ the granted budget is $(t/W)$ of the window's budget. The spend in that period at burn rate $b$ is $b$ times the granted amount, or $b \times t/W$ of the budget. Setting the spend equal to the remaining fraction $r$ and solving for $t$ gives:

$$t_{\text{exhaust}} = \frac{rW}{b}$$

Here $r$ is the remaining budget as a fraction of the window budget, $W$ is the window length, and $b$ is the sustained burn rate. The derivation assumes the burn rate is sustained and the traffic is constant — the granted budget per hour does not change. When traffic grows, the granted budget per hour grows with it, and a burn rate sustained under growing traffic consumes the budget more slowly in wall-clock time than the formula says.

When traffic falls, the reverse holds. The formula is exact under its assumptions and approximate outside them, and the direction of the error is worth remembering: rising traffic flatters the forecast, falling traffic makes it optimistic.

![Hourglasses: speed drains a fixed budget](../../docs/diagrams/textbook/87-hourglasses.svg)

**Figure 87.4.** At burn 1 the sand falls at the granted rate and lasts the whole window; at burn 10 it falls ten times faster and the hourglass is empty in 3 days.

There is also a useful boundary worth memorizing. The fastest detection the multi-window pattern allows is bounded by the short window: a 1-hour window cannot detect a spike faster than an hour, however severe. And the slowest burn worth paging on is bounded by the budget: a burn rate of 1.1 sustained for a full 30-day window consumes 110% of the budget, so even a barely-over-1 burn exhausts the budget if it never stops.

The alert thresholds in Section 7 — 14.4 for an hour, 6 for six hours — are not arbitrary. They are the burn rates whose damage, computed by the Section 6 formula, is 2% and 5% of the budget: large enough to matter, small enough to catch early.

Now the assumptions, because they matter as much as the derivation. The exhaustion formula assumed a sustained burn rate and constant traffic, and the downtime conversion assumed the window is exactly 30 days of uniform traffic. Real traffic has diurnal cycles, weekly patterns, and growth; real burn rates spike and recover.

So the exhaustion time is not a verdict on a real service. Treat anyone who quotes it as one with suspicion. It is a teaching model, and its value is what it motivates: page on the damage, not on the speed; use two windows; and never quote a burn rate without its window, its denominator, and its remaining budget.

<a name="chapter-section-9"></a>

## 9. The cost of watching

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what monitoring costs — not in failures, but in attention, in pages, and in the trust the team places in the pager.

The computation itself is free. Evaluating one window costs three arithmetic operations — $O(1)$ time and $O(1)$ memory — and the function in Section 4 is the whole of it. The expensive part of error-budget monitoring is never the arithmetic. It is the attention it consumes: every alert that fires is a demand on a human, and every false alert spends a little of the team's willingness to respond to the next one.

A pager that fires on a burn rate of 10 computed from ten requests is not a monitoring system. It is a noise machine, and the cost is measured in the real incident it causes the team to ignore.

There is also a cost that is easy to miss. A frozen budget policy — a fixed SLO, a fixed window, a fixed pair of thresholds — is a bet that the traffic and the failure modes will stay the way they were when the policy was written. When they change, the policy goes stale: the thresholds that once caught real incidents now fire on the new normal, or miss the new failure mode entirely.

The defense is the same as in every chapter: review the policy on a schedule, record the false-alert rate alongside the detection delay, and treat the alert thresholds as versioned configuration, not as permanent truth. A monitoring system that is never reviewed is a monitoring system that is quietly wrong.

Notice the pattern across Sections 8 and 9. Both are the same kind of argument: a small per-window quantity, aggregated over a month, becomes a structural decision. The response is also the same in both cases: do not just try harder. Change the structure — define the denominator, use two windows, floor the requests, tie alerts to actions, and review the policy. That is what reliability engineering is.

![Noise drowns signal: three ringing phones](../../docs/diagrams/textbook/87-noisy-phones.svg)

**Figure 87.5.** Three phones ring burn 10, each on only 10 requests — a single failure each — while the real incident, burn 2 for 7 days, goes unanswered. A ratio with a tiny denominator is noise.

<a name="chapter-section-10"></a>

## 10. Availability, correctness, latency

Three SLIs deserve a fuller treatment now that you have seen them working, because choosing between them is the first design decision in any reliability system, and it is easy to get wrong.

**Availability** asks whether the service answered at all. Its denominator is all requests, and its failures are errors and timeouts. It is the SLI users feel first — a service that does not answer is a service that is down — and it is the one most teams define first. Its weakness is that it says nothing about the quality of the answers that did arrive.

**Correctness** asks whether the answer was right. Its denominator is the requests that got an answer, and its failures are wrong answers — the ones Lesson 45 would score. It is the SLI that matters most for an agent, because an agent that answers confidently and wrongly is worse than one that does not answer at all. Its weakness is that correctness needs ground truth, and ground truth is expensive to obtain at scale.

**Latency** asks whether the answer arrived fast enough. Its denominator is all requests, and its failures are the ones slower than the threshold — say, 95% under 2 seconds. It is the SLI that degrades first under load, which makes it the earliest warning of trouble. Its weakness is that a latency SLO without a correctness SLO can be met by answering quickly and wrongly.

These three compose, and the rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Measure all three, budget them separately, and never blend them into one number. A service can be available, fast, and wrong — and a single blended SLI would report it as healthy. Separate budgets keep each failure visible.

The common failure is the reverse: one SLO, one budget, one burn rate, covering everything — and a correctness failure hiding inside an availability budget that still looks fine. Separate the SLIs, define each denominator in writing, and let each burn rate speak for itself.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real money.

> **Misunderstanding 1 — "A burn rate of 2 means the budget lasts half the window."** No. A burn rate of 2 means the budget is spent twice as fast as granted, and the time to exhaustion is $rW/b$ — which depends on how much budget remains. With half the budget left, a burn of 2 lasts a quarter of the window, not half. Page on the damage, not on the speed.

> **Misunderstanding 2 — "Burn 0 during an outage means the service is healthy."** No. Burn 0 during an outage usually means there is no traffic, so the burn rate is undefined — and the code says so by returning `None`. Zero requests is not zero burn. It is no measurement at all, and a dashboard that reports it as zero is lying to its operators.

> **Misunderstanding 3 — "Any burn above 1 deserves a page."** No. A burn of 2 for one day of a 30-day window consumes about 6.7% of the budget — noticeable, not fatal. Paging on every excursion above 1 trains the team to ignore the pager, and then the burn of 10 that actually matters gets ignored too. Page on the damage, with two windows and a requests floor.

> **Misunderstanding 4 — "A burn rate of 10 on ten requests is a severe incident."** No. One failure in ten requests is a burn rate of 10 and an anecdote. The ratio is identical to a hundred failures in ten thousand requests, but the evidence is not. A burn rate without a denominator is a speed without a road, and no alert should fire below the minimum-requests floor.

> **Misunderstanding 5 — "One SLO covers the whole service."** No. Availability, correctness, and latency fail independently, and a single blended budget hides whichever one is failing. A service can be available, fast, and wrong — and a single burn rate would report it as healthy. Budget each SLI separately, with its denominator written down.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of computing a budget by hand before trusting a burn rate.

### Q1 · Beginner: compute the budget

**Question.** One thousand requests, twenty failures, SLO 0.99. What are the allowed failures, the remaining budget, and the burn rate?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The allowed failures are $(1 - 0.99) \times 1000 = 0.01 \times 1000 = 10$. The remaining budget is $10 - 20 = -10$. The burn rate is $20/10 = 2.0$ — or, in the definitional form, $(20/1000)/0.01 = 0.02/0.01 = 2.0$.

**Answer.** Allowed 10, remaining −10, burn 2.0 — exactly what `budget(1000, 20, .99)` returns, up to floating-point tails, and exactly what the test in [test_lab.py](test_lab.py) asserts with `assertAlmostEqual`.

**What this teaches.** A negative remaining budget is not an error; it is the measurement saying the window is ten failures over budget. The burn rate is a ratio of counts — observed over allowed — and every statement about it can be checked by counting. Keep the three numbers together: allowed, remaining, burn. Any one of them alone misleads.

</details>

### Q2 · Calculation: how long does the budget last?

**Question.** A 30-day window, a full budget remaining, and a sustained burn rate of 2. How long until exhaustion? What fraction of the budget does a burn rate of 2 sustained for 7 days consume, and what does a burn rate of 10 for 1 hour consume?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Time to exhaustion is $t = rW/b = 1 \times 30/2 = 15$ days. The 7-day consumption is $b \times t/W = 2 \times 7/30 \approx 0.467$, about 46.7% of the budget. The 1-hour consumption at burn 10 is $10 \times 1/720 \approx 0.014$, about 1.4% of the budget — because a 30-day window holds 720 hours, and one hour at ten times the granted rate spends ten seven-hundred-twentieths of the budget.

**Answer.** 15 days to exhaustion; 7 days at burn 2 consumes about 46.7%; 1 hour at burn 10 consumes about 1.4%.

**What this teaches.** Burn rate times duration, divided by the window, is the damage. A moderate burn sustained for a week is nearly half the budget gone, while a severe spike that lasts an hour is barely a dent. The burn rate alone cannot distinguish them — only the burn rate with its duration can.

</details>

### Q3 · Coding: implement and test the budget

**Question.** Implement `budget(total, failures, slo)` and add tests for the zero-traffic case and for invalid inputs.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The trick to testing "this must be undefined" is to assert the exact sentinel the contract promises: `budget(0, 0, .99) == (0, 0, None)`. The burn rate is `None`, not 0.0, and not an exception. For invalid inputs, use `assertRaises`: more failures than requests must raise `ValueError`, as must a non-integer count and an SLO outside $(0, 1)$.

The strict type check is the subtle one: in Python, `True` is an instance of `int`, so only `type(total) is int` catches a boolean total — a total of `True` would otherwise be a total of one request wearing a boolean's clothes.

```python
def budget(total, failures, slo):
    if type(total) is not int or type(failures) is not int or not 0 <= failures <= total or not 0 < slo < 1:
        raise ValueError("invalid SLO observation")
    allowed = (1 - slo) * total
    return allowed, allowed - failures, failures / allowed if total else None
```

Trace the `None` path: at total 0, `allowed` is $(1 - 0.99) \times 0 = 0$, so the conditional expression returns `None` instead of dividing by zero. The test for it is in [test_lab.py](test_lab.py); run it with `python scripts/check.py 87-error-budget --exercise`.

**What this teaches.** Negative tests are as important as positive ones, and a sentinel value is a contract: `None` means "undefined," and every consumer must handle it. Notice the strict type check on the counts — a budget that accepts booleans as integers will silently compute from a total of `True`, and the burn rate will look like evidence.

</details>

### Q4 · Intermediate: design a two-window alert

**Question.** For a 30-day window, verify the classical multi-window pair — 1 hour at burn 14.4 and 6 hours at burn 6 — and say when each one should page.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference design.** The 1-hour window at burn 14.4 consumes $14.4/720 = 0.02$, or 2% of the budget, in one hour. The 6-hour window at burn 6 consumes $6 \times 6/720 = 0.05$, or 5% of the budget, in six hours. The fast window catches a severe spike within the hour; the slow window confirms it is not a blip before paging.

Page when both fire, or when the fast window alone shows a burn so severe — say, above 30, which would consume $30/720 \approx 4.2\%$ in a single hour — that waiting for confirmation would cost more than a false page. Below the minimum-requests floor, log the burn rate and watch it; do not page on it.

Tie each firing to a defined action: the 1-hour alert freezes the rollout, the 6-hour confirmation pages the team, and a burn above 30 rolls back.

**Limits.** The 14.4 and 6 thresholds are the SRE workbook's classical values for a 30-day window, stated as standard practice, not measured in this chapter. The consumption figures — 2% and 5% — are exact arithmetic from the Section 6 formula under the assumption of a sustained burn and constant traffic.

A real service's traffic has diurnal cycles, so the granted budget per hour is not uniform, and the realized consumption will differ. Treat the thresholds as a starting design, and tune them against the service's own false-alert rate and detection delay.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that error-budget alerting reduces incidents without drowning the team in pages?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Replay synthetic traffic with three regimes — short spikes, slow degradation, and zero-traffic intervals — through two alerting designs: a single-window alert on burn rate alone, and the two-window design from Section 7 with a minimum-requests floor. For each design, record the detection delay for each real incident, the number of false alerts, the budget consumed before detection, and the number of pages the team received.

Report the trade-off explicitly: the single-window design detects faster but pages more, and the question is whether the faster detection is worth the false pages. Define the action per alert in advance — freeze, roll back, escalate — and measure whether the action taken matched the regime: a rollback for a spike, a freeze for a slow degradation, nothing for a zero-traffic interval.

For stochastic traffic, record the seeds and the traffic generator's parameters, and use paired replays of the same traffic through both designs, so the comparison measures the alerting rather than the luck of a particular spike. Prefer the design whose false-alert rate the team will tolerate for a year, not the one that detects fastest in a single replay.

**Limits.** This design is a reference experiment, not a claim that it was run. The numbers in this chapter come from hand-checked windows and the code in [solution.py](solution.py), not from a live service. A two-window design that works on replayed traffic can still fail live if the denominator definition drifts, if the traffic mix shifts, or if the team stops trusting the pager after a run of false alerts.

Production requires online monitoring of the false-alert rate and the detection delay against service-level objectives — none of which a replay can provide. State these limits in the report, alongside the results.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

An SLO is a budget, not a threshold: at SLO 0.99 over 1,000 requests, ten failures are allowed, and the worked window spent twenty, leaving −10. The burn rate is the observed error rate divided by the allowed error rate — 2.0 on the worked window — and it is a speed, not a countdown.

The damage is burn rate times duration divided by the window: 2 sustained for 7 days of a 30-day window consumes about 46.7% of the budget, while 10 for one hour consumes about 1.4%. A burn rate without a window, a denominator, and a remaining budget is unactionable, and a burn rate from ten requests is an anecdote, not an incident.

Alert with two windows — a fast one to detect and a slow one to confirm — a minimum-requests floor, and an action defined in advance for each firing. And availability, correctness, and latency are separate SLIs with separate budgets, because a service can be available, fast, and wrong, and a single blended number would report it as healthy.

**Self-check.** Can you compute the allowed failures, the remaining budget, and the burn rate of a window by hand, without looking at the table? Can you explain why the burn rate at zero requests is `None` and not 0.0, and what a caller must do with that `None`? Can you derive the time to exhaustion from the remaining budget and the burn rate, and say when the countdown reading is correct and when it is not?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 87-error-budget --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into multi-window alerts, window design, and a layered research experiment. Lesson 88 turns from watching one service against its budget to sharing capacity fairly between many — the point where one budget becomes a queue.
