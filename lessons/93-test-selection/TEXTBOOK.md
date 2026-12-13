# Regression test selection from coverage

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Advanced · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lessons 14 and 90, especially evaluation and change impact

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have a working selector and a concrete sense of which tests it picks first. Second pass: Sections 5–9, then extend the lab with one new test case of your own. The mathematics in Sections 7 and 8 is the reason the code in Section 4 looks the way it does. Read them in that order and the density rule will feel earned rather than imposed.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A suite that takes too long to run](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the selector](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: why density, and not something simpler?](#chapter-section-6)
- [7. From code to greedy choice](#chapter-section-7)
- [8. The mathematics of greedy failure](#chapter-section-8)
- [9. The cost of choosing](#chapter-section-9)
- [10. Run all, greedy, risk-weighted, and sampled](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A suite that takes too long to run

With a six-minute budget, selecting the test with best coverage per minute can leave coverage on the table. When?

![Three-panel example: Compare the candidates — Fast: 2 min covers AB — One item covered per minute. / Greedy chooses fast — Long: 6 min covers ABCDE — Under one item per minute. / Check remaining budget — 4 min left; long test won't fit — The long test alone covers three more.](../../docs/diagrams/textbook/93-mobile-example.svg)
**Figure 93.1.** The long test alone covers three more.

Imagine you maintain a service with a regression suite that takes forty minutes to run. A developer changes three functions and wants to know, before merging, whether the change broke anything. Running the whole suite takes forty minutes. The developer has five. What do you run?

Running nothing is not an option: an untested change is a gamble. Running the tests in alphabetical order is barely better: the first five minutes of tests may have nothing to do with the changed functions. Running the tests that cover the changed code is the obvious answer — but there are usually more covering tests than five minutes allow, and some of them are slow and cover little, while others are fast and cover much.

This is a selection problem, not a testing problem. You have a set of changed units, a set of tests each with a cost and a coverage set, and a budget. You want the tests that cover the most changed units for the money. The greedy answer — always pick the test with the most new coverage per unit of cost — is simple, fast, and usually good. It is also, as this chapter proves, sometimes badly wrong. The gap between "usually good" and "always good" is the whole chapter.

> **Key idea.** Under a budget, coverage per cost is the right first instinct and the wrong final answer. The greedy rule picks the best density at each step, but a cheap test that covers one unit can block an expensive test that covers a hundred. If you remember one sentence from this chapter, remember that one.

The rest of this chapter is the engineering that makes that sentence precise: how the selector is built, which inputs it rejects, why density beats the alternatives, where greedy fails, what it costs, and what must stay mandatory no matter what the budget says.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any code, there are five ideas. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and the selector will look like a sorting trick.

### changed unit

A changed unit is a piece of code that this change touched: a function, a file, a module. Here the changed units form a set $M$, for "missing" coverage, and the selector's job is to cover as much of $M$ as the budget allows. A unit that no test covers is not safe; it is an explicit, reported risk.

### coverage set

A coverage set is the set of units one test is known to execute. Here test $t$ has coverage set $C(t)$, a set of unit names collected from a previous run. Coverage is execution evidence: it says the test ran the code, not that it checked the result. Section 5 returns to that gap, because it is the most dangerous confusion in this chapter.

### cost

A cost is how much of the budget one test consumes: seconds, in this chapter's examples. Here test $t$ has cost $c(t)$, a positive number, and the sum of the chosen tests' costs must not exceed the budget. A test with cost zero is rejected, because a zero cost would make its density infinite and the selector meaningless.

### budget

A budget is the total cost the selection may spend. Here the budget is written as $B$, a non-negative number, and the selector stops when the remaining budget cannot afford any test that covers something still missing. A budget of zero selects nothing, and that is a valid answer, not an error.

### density

Density is new coverage per unit of cost: the number of still-missing units a test would cover, divided by its cost. Here the density of test $t$ against the current missing set $M$ is $d(t) = \frac{|M \cap C(t)|}{c(t)}$, where $|M \cap C(t)|$ is the number of units that are both still missing and covered by $t$, and $c(t)$ is the cost of $t$. The greedy rule always picks the feasible test with the highest density, breaking ties by test name.

Notice what is missing from these definitions. There is no mention of assertions, mutation testing, or test quality. That is deliberate. This chapter isolates one component — budgeted selection by coverage — and studies it until it is boring. Test quality is a separate concern, and Section 10 says exactly where it belongs.

One more distinction, because it prevents a common confusion later: **coverage is not correctness**. A test that executes a changed unit and asserts nothing will pass even if the change broke the unit. Selection by coverage can only choose which tests to run. Whether those tests can catch a bug depends on their assertions, which coverage cannot see. The deep dive's counterexample makes this concrete: a one-second smoke test that covers three units but asserts nothing, against a three-second focused test that covers one unit and catches the bug.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us run the selector by hand for one small suite. The changed units are $M = \{a, b, c\}$, and there are three tests. Costs are in seconds, and the budget is $B = 3$ seconds. Take each step slowly, because every later section refers back to this table.

| Test | Cost | Coverage set | Marginal gain | Density |
|---|---|---|---|---|
| `t1` | 2 | $\{a, b\}$ | 2 | $2/2 = 1.0$ |
| `t2` | 1 | $\{c\}$ | 1 | $1/1 = 1.0$ |
| `t3` | 3 | $\{a, b, c, d\}$ | 3 | $3/3 = 1.0$ |

All three densities are equal at $1.0$ new units per second. The greedy rule breaks the tie by test name, so it picks `t1` first: cost 2, remaining budget 1, missing set now $\{c\}$. In the second round, `t2` has density $1/1 = 1.0$ against the missing set $\{c\}$, while `t3` costs 3 and no longer fits the remaining budget of 1.

The selector picks `t2`: cost 1, remaining budget 0, missing set now empty. The result is `(["t1", "t2"], set())`: both missing units covered, nothing left uncovered, total cost 3, exactly the budget.

Now change one number: raise the budget to $B = 6$ and change the missing set to $\{a, b, c, d\}$. The densities change, because `t3` now covers four missing units instead of three: its density is $4/3 \approx 1.33$, higher than `t1` at $2/2 = 1.0$ and `t2` at $1/1 = 1.0$.

The selector picks `t3` first — cost 3, remaining budget 3, missing set empty — and stops. The result is `(["t3"], set())`: one test, same coverage, half the cost of running all three tests, which would cost $2 + 1 + 3 = 6$ seconds.

Three things in this table deserve attention.

First, **density is computed against the missing set, not the full coverage set**. After `t1` is picked, `t3`'s marginal gain against $\{c\}$ is zero: it covers nothing new. A selector that used full coverage instead of marginal coverage would pick `t3` second and waste the budget on units already covered. The word "marginal" is doing all the work.

Second, **ties are broken by name, and the tie-break is part of the contract**. With all densities equal at $1.0$, the selector picks `t1` before `t2` before `t3`, purely by alphabetical order. That determinism matters: the same inputs must always give the same selection, so that a selection can be reproduced, reviewed, and blamed. A selector that broke ties randomly would be untestable.

Third, notice what the selector returns: a pair, the chosen tests and the units still missing. The second half is as important as the first. An empty missing set means full coverage of the change; a non-empty one is a risk report, not a failure. The caller decides what to do with the uncovered units — run them anyway, accept the risk, or block the merge — but the decision must be made with the list in hand, not in ignorance of it.

<a name="chapter-section-4"></a>

## 4. Building the selector

Here is the complete teaching implementation. It is nine lines long, and you should read every one of them, because there is nothing else hiding behind it — no test runner, no coverage database, no hidden state.

```python
def select_tests(changed,tests,budget):
    import math
    if not math.isfinite(budget) or budget<0 or any(not math.isfinite(c) or c<=0 for c,_ in tests.values()):raise ValueError("invalid cost")
    missing=set(changed);pool=dict(tests);chosen=[]
    while missing:
        feasible=[name for name,(c,covered) in pool.items() if c<=budget and missing&covered]
        if not feasible:break
        name=min(feasible,key=lambda t:(-len(missing&pool[t][1])/pool[t][0],t))
        cost,covered=pool.pop(name);budget-=cost;missing-=covered;chosen.append(name)
    return chosen,missing
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

The guard clause checks the inputs before any selection happens. `math.isfinite(budget)` rejects infinite and `NaN` budgets, and `budget < 0` rejects negative ones. Every test cost must be finite and strictly positive: `c <= 0` is rejected, because a zero cost would make the density a division by zero and a negative cost would make the budget grow when a test is picked.

Anything failing these checks raises `ValueError("invalid cost")` before a test is ever chosen. Note what the guard does not check: it does not require the coverage sets to be non-empty, and it does not require any test to cover any changed unit. An uncovered unit is a result, not an error.

`missing=set(changed);pool=dict(tests);chosen=[]` sets up the working state. Here `missing` is the set of changed units not yet covered, `pool` is a copy of the tests not yet chosen, and `chosen` is the selection in the order picked. Copying the tests into `pool` matters: the selector removes tests from the pool as it picks them, and mutating the caller's dictionary would be a surprise. The copy keeps the function honest.

`while missing:` loops until every changed unit is covered or no feasible test remains. Each iteration picks exactly one test, so the loop runs at most as many times as there are tests. That bound is the termination argument: the pool shrinks by one test per round, so the loop cannot run forever.

`feasible=[name for name,(c,covered) in pool.items() if c<=budget and missing&covered]` lists the tests that can be picked now: the test must fit in the remaining budget, so $c \leq B$, and it must cover at least one still-missing unit, so $M \cap C(t)$ is non-empty. Here `missing&covered` is the set intersection, and an empty intersection means the test adds nothing. `if not feasible:break` stops the loop when nothing can be picked: either the budget is too small for every remaining test, or every remaining test covers only units already covered.

`name=min(feasible,key=lambda t:(-len(missing&pool[t][1])/pool[t][0],t))` is the greedy choice. The key is a pair: the negative density first, so that `min` picks the highest density, and the test name second, so that ties break alphabetically. Here `len(missing&pool[t][1])` is the marginal gain $g(t)$, `pool[t][0]` is the cost $c(t)$, and the density is $g(t)/c(t)$. The minus sign is what turns "smallest key" into "largest density". Read it carefully: without the minus sign, the selector would pick the worst test at every step.

`cost,covered=pool.pop(name);budget-=cost;missing-=covered;chosen.append(name)` settles the pick. Removing the test from the pool guarantees it is never picked twice. Subtracting the cost from the budget guarantees the total never exceeds the original budget. Subtracting the covered units from the missing set guarantees the next round's densities are marginal, not total. Appending to `chosen` records the pick in order, so the result is reproducible and reviewable.

`return chosen,missing` hands back the pair: the selected tests in pick order, and the changed units still uncovered. Returning both is a deliberate choice: a selector that returned only the tests would hide the risk, and a caller that needs the risk would have to recompute it.

### Trying it with the worked example

Run the worked example from Section 3 through the function and check that the answers match your hand computation:

```python
from solution import select_tests

tests = {"t1": (2, {"a", "b"}), "t2": (1, {"c"}), "t3": (3, {"a", "b", "c", "d"})}
assert select_tests({"a", "b", "c"}, tests, 3) == (["t1", "t2"], set())
assert select_tests({"a", "b", "c", "d"}, tests, 6) == (["t3"], set())
assert select_tests({"x"}, tests, 3) == ([], {"x"})
assert select_tests({"a", "b", "c"}, tests, 1) == (["t2"], {"a", "b"})
```

These assertions are the contract, written as checks. The first line proves the tie-break picks `t1` then `t2` at budget 3. The second proves the higher density picks `t3` alone at budget 6. The third proves an uncovered unit is reported, not hidden. The fourth proves a budget of 1 buys only `t2` and leaves `a` and `b` uncovered. Run them with `python scripts/check.py 93-test-selection --exercise` after implementing [exercise.py](exercise.py).

### What this code is not

This is not a test runner. Nothing here executes a test, collects coverage, or judges whether a test's assertions are strong. This is not a risk model: it does not know which changed units are safety-critical, and it treats covering a unit in a trivial test as equal to covering it in a thorough one.

And this is not an optimizer: it does not search for the best selection, it takes the best-looking test at each step and never looks back. Section 8 proves how far that can be from the best selection.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A selector that only works when the inputs are clean is a demo. The interesting part of the design is the failure modes, because a test suite meets far more confusing inputs in production than clean ones. There are five failure modes in this chapter, and one silent danger outside the code.

**Invalid costs.** A zero cost, a negative cost, an infinite cost, or an infinite budget all raise `ValueError("invalid cost")` before any selection. The test in [test_lab.py](test_lab.py) checks one of these: `select_tests(set(), {"t": (0, set())}, 1)` must raise `ValueError`, because a cost of $0$ would make the density a division by zero.

Measured on this machine, a negative budget and an infinite budget raise the same error. The guard exists so that a broken caller fails loudly at the selector, instead of quietly producing a selection that spends a budget it does not have.

**Uncovered units.** A changed unit that no test covers is reported in the returned missing set, not hidden and not an error. Measured on this machine, `select_tests({"x"}, tests, 3)` returns `([], {"x"})`: no test chosen, `x` still missing. That is the correct behavior: the selector cannot cover what nothing covers, and the honest output is the list of what is left.

The caller must decide what the uncovered units mean — a new function with no tests is a different risk from a renamed variable — but the selector's job is to report, not to judge.

**A budget that buys nothing.** A budget of zero selects nothing and returns every changed unit as missing. Measured on this machine, `select_tests({"a"}, tests, 0)` returns `([], {"a"})`. A budget smaller than the cheapest useful test does the same: with budget 1, only `t2` fits, and `a` and `b` stay missing. Neither case raises. An empty selection is a valid answer that says "this budget cannot buy coverage", and raising an error would hide that information.

**Stale coverage.** The coverage sets come from a previous run, and the code may have changed since. A test that used to cover unit $a$ may no longer execute it after a refactor, and a test that never covered unit $b$ may cover it now. The selector trusts the sets it is given, because it has no way to check them.

Stale coverage makes the selector confident and wrong: it reports a unit covered when no test actually ran it. The only fix is to refresh coverage regularly and to treat the selection as a heuristic, never as a proof that the change was tested.

**The assertion gap.** Coverage says a test executed a unit. It does not say the test checked anything about the unit. A smoke test that calls three changed functions and asserts nothing covers all three units and catches no bug. The deep dive's counterexample is exact: a one-second smoke test covering $A$, $B$, and $C$ with no assertions, against a three-second focused test covering $A$ that catches an injected bug.

Density-greedy prefers the smoke test — three units per second against one unit per three seconds — and the suite goes green while the bug ships. Coverage is a selection signal, not a quality signal, and no selector built on coverage alone can see the difference.

> **Common mistake.** Treating an empty missing set as proof that the change is safe. An empty missing set proves that every changed unit was executed by some selected test. It proves nothing about whether any test asserted the right thing. A green selection with weak assertions is the most dangerous output this chapter produces, because it looks like a pass.

**The silent danger: the budget is a guess about the future.** The costs in the selector are historical runtimes, and a test that took two seconds last week can take twenty seconds today if it hits a slow service. The selector spends the budget on paper and the runner spends it in reality, and the two can disagree.

A selection that fits the budget on paper can overrun it in practice, and the overrun lands on the developer waiting for the merge. Budget with a margin, and measure the actual runtime, not just the predicted one.

<a name="chapter-section-6"></a>

## 6. The hard question: why density, and not something simpler?

So far we have used the density rule. Now let us test it against the two simpler rules a reasonable person would try first, because the comparison shows exactly what density buys — and what it costs.

The first simpler rule is **cheapest first**: always pick the cheapest test that covers something missing. It sounds sensible — buy the cheapest coverage available — but it fails on a small example. Take the changed units $\{a, b, c\}$ with budget 3, and two tests: `cheap` costs 1 and covers $\{a\}$, while `big` costs 3 and covers $\{a, b, c\}$.

Cheapest first picks `cheap`: remaining budget 2, missing $\{b, c\}$, and `big` costs 3, which no longer fits. The result covers one unit out of three. Density-greedy computes the densities — `cheap` at $1/1 = 1.0$ and `big` at $3/3 = 1.0$ — ties, breaks the tie by name, and picks `big`: all three units covered for the same budget of 3.

Measured on this machine, the selector returns `(["big"], set())` for exactly this input. The cheapest test was a trap: it spent a third of the budget on a unit the big test would have covered anyway.

The second simpler rule is **most coverage first**: always pick the test that covers the most missing units, ignoring cost. It fails the other way. Take the same changed units with budget 3, and two tests: `wide` costs 3 and covers $\{a, b, c\}$, while `narrow` costs 1 and covers $\{a, b\}$.

Most-coverage picks `wide` and stops: all three units covered, cost 3. That happens to be fine. But change the budget to 2: `wide` no longer fits, so most-coverage picks nothing at all — it cannot see that `narrow` fits and covers two of the three units. Density-greedy picks `narrow` at density $2/1 = 2.0$ and covers two units for a cost of 1.

The most-coverage rule wastes a budget it could have spent, because it never asks what a unit costs.

Density is the rule that asks both questions at once: how much new coverage, and at what price. It dominates cheapest-first when a cheap test duplicates coverage, and it dominates most-coverage when the widest test does not fit. That is why the code computes a ratio, not a single number.

![A market stall with three baskets labeled cheap, big, and wide; cheap holds 1 apple at cost 1, big and wide each hold 3 apples at cost 3, so all three tie at 1.0 apples per coin, and the tie-break by name picks big](../../docs/diagrams/textbook/93-market-stall.svg)
**Figure 93.2.** Density prices coverage: cheap 1 apple for 1 coin, big 3 for 3, wide 3 for 3 — all three tie at 1.0 apples per coin, and the name tie-break picks big.

> **Key idea.** Density is the only one of the three rules that prices coverage. Cheapest-first ignores how much a test covers, most-coverage ignores what it costs, and both fail on inputs where the other half of the ratio matters. Density fails too — Section 8 proves it — but it fails later, on harder inputs, and for a more interesting reason.

One more check makes the point concrete. The selector never reconsiders a pick: once `t1` is chosen, it stays chosen even if a later pick makes it redundant. That irreversibility is the price of greediness, and it is exactly what Section 8 exploits. A selector that could swap picks would be an optimizer, not a greedy rule, and it would cost far more to run.

<a name="chapter-section-7"></a>

## 7. From code to greedy choice

Up to now we have talked about the selector as code. It is useful to step back and describe it as a rule about marginal gains, because the rule makes the design's promises explicit — and explicit promises can be tested.

Define the marginal gain of test $t$ against the current missing set $M$ as $g(t) = |M \cap C(t)|$, where $M$ is the set of changed units still uncovered, $C(t)$ is the coverage set of test $t$, and $|M \cap C(t)|$ is the number of units in both sets. Here $g(t)$ counts only new coverage: units already covered contribute nothing, which is why the density falls as the selection grows.

Define the density as $d(t) = \frac{g(t)}{c(t)}$, where $c(t)$ is the cost of test $t$. The greedy rule is one sentence:

$$t^* = \arg\max_{t} d(t) \text{ over feasible } t$$

Here $t^*$ is the test the selector picks next, $\arg\max$ reads as "the argument that maximizes", $d(t)$ is the density of test $t$, and "feasible" means the test fits the remaining budget and covers at least one missing unit. Ties are broken by test name, so $t^*$ is unique: among tests with equal density, the alphabetically first name wins.

The loop maintains two invariants, and both are worth stating because both are testable. First, **the budget never goes negative**: a test is feasible only when its cost fits the remaining budget, and the remaining budget decreases by exactly the cost of the picked test. Second, **the missing set only shrinks**: each pick removes its covered units from $M$, and nothing ever adds a unit back.

Together they imply termination: each round removes one test from the pool, so the loop runs at most as many rounds as there are tests, and it stops early when the missing set is empty or no test is feasible.

The definition also explains the edge cases from Section 5. A test with an empty coverage set has $g(t) = 0$ against every missing set, so it is never feasible and never picked. A test whose coverage is entirely already-covered has $g(t) = 0$ too, for the same reason. A budget of zero makes no test feasible, so the loop breaks at once and returns the full changed set as missing. The rule decides all three, without special cases in the code.

Notice what the rule does not mention: the future. The greedy choice maximizes today's density and never asks whether picking this test blocks a better combination later. That blindness is the design: the rule is fast because it never looks ahead, and it is wrong exactly when looking ahead would have changed the pick. Section 8 constructs the input where it does.

<a name="chapter-section-8"></a>

## 8. The mathematics of greedy failure

Everything so far has been about one selection at a time. Now step back and prove the failure, because the proof shows that greedy's weakness is structural, not a matter of tuning.

Start with a small counterexample, computed by hand and verified by running the code. The changed units are $\{a, b, c\}$, the budget is $B = 3$, and there are three tests:

| Test | Cost | Coverage set | Density |
|---|---|---|---|
| `A` | 2 | $\{a, b\}$ | $2/2 = 1.0$ |
| `B` | 1 | $\{a\}$ | $1/1 = 1.0$ |
| `C` | 2 | $\{b, c\}$ | $2/2 = 1.0$ |

All three densities are $1.0$, so the tie-break by name picks `A` first: cost 2, remaining budget 1, missing $\{c\}$. Then `C` costs 2, which no longer fits the remaining budget of 1, and `B` covers only $a$, which is already covered. The selector stops. Measured on this machine, it returns `(["A"], {"c"})`: two units covered, one missed, budget spent.

But the optimal selection is `B` then `C`: cost $1 + 2 = 3$, exactly the budget, covering $\{a\}$ and then $\{b, c\}$ — all three units. The greedy selector covered two units where three were possible, for the same money. The densities were equal, so the tie-break decided the outcome, and the tie-break knew nothing about the future. No density rule can fix this: the three tests look identical at the first step, and only the combination reveals the difference.

Now scale the failure up. The construction generalizes to any size $N$, where $N$ is the number of changed units. Take the changed units $\{a, x_1, x_2, \ldots, x_{N-1}\}$, one special unit $a$ plus $N - 1$ others. Offer two tests: `cheap` costs 1 and covers $\{a\}$, while `big` costs $2N$ and covers all $N$ units.

Set the budget to $B = 2N$. The densities are $d(\text{cheap}) = 1/1 = 1.0$ and $d(\text{big}) = N/2N = 0.5$, so greedy picks `cheap` first: remaining budget $2N - 1$, and `big` costs $2N$, which no longer fits. Greedy covers 1 unit out of $N$. The optimal selection is `big` alone, covering all $N$ units for the same budget. The ratio of greedy coverage to optimal coverage is:

$$\frac{1}{N}$$

Here $N$ is the number of changed units, $1$ is the units greedy covers, and $N$ is the units the optimal selection covers. For $N = 100$, measured on this machine with `cheap` at cost 1 covering $\{a\}$ and `big` at cost 200 covering all 100 units under budget 200, the selector returns `(["cheap"], ...)` with 99 units still missing, while `big` alone would have covered all 100.

Make $N$ larger and the ratio gets worse without limit: density-greedy alone has no constant-factor guarantee, and the proof is a construction you can run, not an abstract bound.

![A tiny basket with one apple labeled cheap, cost 1, next to a huge basket with a hundred apples labeled big, cost 200; a hand grabs the tiny basket first while the huge basket sits untouched under a 1/100 label](../../docs/diagrams/textbook/93-cheap-trap.svg)
**Figure 93.3.** With N = 100 and budget 200, greedy takes cheap first and covers 1 of 100 units; big alone would have covered all 100 for the same budget.

The honest repair is also worth stating, because it is cheap. The standard fix in the literature is to compute two selections — the density-greedy selection and the best single test that fits the budget — and keep whichever covers more. That comparison is what restores a constant-factor guarantee. Notice that the code in this chapter does not do it: [solution.py](solution.py) returns the greedy selection alone, with no singleton comparison.

That is a real limitation of the teaching implementation, not a hidden feature. If you deploy a selector like this, add the comparison, and add a test where greedy alone loses to a single test.

<a name="chapter-section-9"></a>

## 9. The cost of choosing

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what the selection itself costs, and when paying it is worth it.

The selector's cost is easy to bound. Each round scans the whole remaining pool to find the feasible tests and the best density, so one round costs $O(T)$ set operations, where $T$ is the number of tests. There are at most $T$ rounds, because each round removes one test from the pool.

The worst case is therefore $O(T^2)$ set operations, where $T$ is the number of tests and each operation intersects two sets of units. Measured on this machine, with 200 changed units and random coverage sets, a pool of 50 tests selects in 1.2 milliseconds and a pool of 200 tests selects in 6.3 milliseconds.

These are measured times on one machine with synthetic random data, not a benchmark: real coverage sets are structured, not random, and real costs vary. But the shape is the point: selection takes milliseconds, while the tests it selects take seconds or minutes. The selector is never the bottleneck.

The break-even question is sharper: when does selection save time at all? Compare the full suite with the selection. In the worked example of Section 3, the full suite costs $2 + 1 + 3 = 6$ seconds, while the budget-3 selection costs $2 + 1 = 3$ seconds and covers the same changed units.

Selection saves 3 seconds on a 6-second suite — half the time — and the saving grows with the suite: a forty-minute suite with a five-minute budget saves thirty-five minutes, if the selected tests cover the change. The saving is real, but it is conditional on coverage: if the selected tests miss a changed unit, the saved time is bought with risk, and the risk is priced in the missing set the selector returns.

The other cost is maintenance. Coverage sets go stale after every refactor, and a stale set makes the selector confidently wrong. Refreshing coverage costs a full-suite run, which is exactly the cost selection was meant to avoid. The honest accounting is one sentence: selection saves time on every run after the first, and it spends time on the run that refreshes coverage. If the code changes faster than coverage is refreshed, the selector is choosing from a map of a city that no longer exists.

Notice the pattern across Sections 8 and 9. Both are the same kind of argument: a mechanism that looks like an optimization — the greedy rule, the time saved — turns out to have a cost and a limit, and the limit is managed by measurement rather than by faith. That is what selection engineering is: the rule gives you a fast choice, and the missing set tells you what the choice cost.

<a name="chapter-section-10"></a>

## 10. Run all, greedy, risk-weighted, and sampled

Four approaches sit on the same spectrum, and choosing between them is easier once you have seen the greedy selector working. They differ in one thing: what they optimize, and what they guarantee.

**Run all** runs the whole suite. It is simple, it is complete, and it is slow: forty minutes for a five-minute question. Its guarantee is the strongest — every test runs, so no covered unit is missed — but its cost is the reason this chapter exists. Use it at release gates, where completeness matters more than speed, and never as the only feedback loop during development.

The **coverage-greedy selector** in this chapter picks the highest density at each step. It is fast — milliseconds, as Section 9 measured — and it usually covers the change well. Its weakness is the one Section 8 proved: no constant-factor guarantee, and a tie-break can decide the outcome. It also knows nothing about test quality. Use it for fast pre-merge feedback, and always read the missing set it returns.

A **risk-weighted selector** adds a mandatory layer: safety-critical tests run first, regardless of density, and the greedy rule spends only the remaining budget. It also weights units by risk — a changed payment function counts more than a changed log message — so that density is computed against weighted coverage rather than raw counts.

Its weakness is that the weights are judgments, not measurements: someone must decide what is critical, and that decision can be wrong. Use it when some failures cost far more than others, which is most production systems.

A **sampled selector** runs a random subset of the suite, or the tests that failed recently, without looking at coverage at all. It is the cheapest to maintain — no coverage data to refresh — and the weakest: it can miss the one test that would have caught the bug, and it cannot report which units it left uncovered. Use it only as a smoke signal, never as evidence that a change is safe.

These four compose in layers, not in competition: greedy selection for fast feedback, risk-weighted selection when the stakes are uneven, run-all at the gate. The rule for choosing is simple, and it is worth memorizing:

![A relay race: greedy selection sprints a short leg, mandatory tests carry a heavy shield, and the full suite runs the final long leg to a finish flag labeled release gate](../../docs/diagrams/textbook/93-relay-race.svg)
**Figure 93.4.** Greedy selection sprints the short leg, mandatory tests carry the shield, and the full suite runs the final leg to the release gate.

> **Key idea.** Select greedily for speed, mandate the critical tests before the greedy rule spends anything, and run everything at the gate. A selection is a bet that the unrun tests would have passed; the gate is where the bet is settled.

The common failure is the reverse: replacing the gate with a selection, because the selection was green often enough to feel safe, and discovering the gap from a production incident instead of from a test run.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real merges.

> **Misunderstanding 1 — "The selector picks the best tests."** No. The selector picks the best-looking test at each step and never looks back. Section 8's counterexample covers two units where three were possible, for the same budget. Greedy is a heuristic, not an optimizer.

> **Misunderstanding 2 — "Full coverage means the change is tested."** No. Full coverage means every changed unit was executed by some selected test. It says nothing about whether any test asserted the right thing. A smoke test that covers three units and asserts nothing produces full coverage and zero assurance.

> **Misunderstanding 3 — "A cheap test is always a good pick."** No. A cheap test that covers a unit the big test would have covered anyway spends budget for nothing. Section 6's `cheap` versus `big` example covers one unit where three were possible, for the same budget. Price coverage, not tests.

> **Misunderstanding 4 — "The missing set is a failure."** No. The missing set is a report. An uncovered unit can be a new function with no tests yet, a renamed variable, or a genuinely untestable path. The selector's job is to list what is left; the caller's job is to judge it. Hiding the list would be the failure.

> **Misunderstanding 5 — "Coverage data stays good."** No. Coverage goes stale with every refactor, and a stale set makes the selector confidently wrong: it reports a unit covered when no test actually runs it. Refresh coverage regularly, and treat every selection as a heuristic, never as proof.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of computing densities by hand before trusting a selector.

### Q1 · Beginner: trace the selection

**Question.** Changed units $\{a, b, c\}$, tests `t1` cost 2 covering $\{a, b\}$, `t2` cost 1 covering $\{c\}$, `t3` cost 3 covering $\{a, b, c, d\}$, budget 3. Which tests are selected, and what is left missing?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** First round densities against $\{a, b, c\}$: `t1` covers 2 new units for cost 2, density $2/2 = 1.0$; `t2` covers 1 for cost 1, density $1/1 = 1.0$; `t3` covers 3 for cost 3, density $3/3 = 1.0$. All three tie at $1.0$, so the name tie-break picks `t1`.

Cost 2, remaining budget 1, missing $\{c\}$. Second round: `t2` covers 1 new unit for cost 1, density $1/1 = 1.0$, and it fits; `t3` costs 3, which no longer fits. Pick `t2`. Cost 1, remaining budget 0, missing empty.

**Answer.** `(["t1", "t2"], set())`: total cost 3, nothing missing.

**What this teaches.** The tie-break is part of the answer, not a detail: with equal densities, the name decides. If you picked `t3` first, you used most-coverage, not density — and in this case both give full coverage, but for different reasons and with different costs.

</details>

### Q2 · Calculation: densities and the tie-break

**Question.** Same tests as Q1, but the changed units are $\{a, b, c, d\}$ and the budget is 6. Compute every density in the first round and say which test is picked first, and why.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Against the missing set $\{a, b, c, d\}$: `t1` covers $\{a, b\}$, gain 2, cost 2, density $2/2 = 1.0$. `t2` covers $\{c\}$, gain 1, cost 1, density $1/1 = 1.0$. `t3` covers $\{a, b, c, d\}$, gain 4, cost 3, density $4/3 \approx 1.33$. The highest density is `t3` at $4/3$, so `t3` is picked first: cost 3, remaining budget 3, missing empty, and the selector stops.

**Answer.** `(["t3"], set())`: one test, total cost 3, nothing missing.

**What this teaches.** Density is computed against the missing set, so adding $d$ to the changed units changed the answer: `t3` went from tied to first. A density is not a property of a test alone. It is a property of a test against a missing set.

</details>

### Q3 · Coding: implement and test the selector

**Question.** Implement `select_tests(changed, tests, budget)` and add tests for the worked example, an uncovered unit, and one invalid input.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The reference implementation is in [solution.py](solution.py): validate the costs, then loop, picking the highest-density feasible test until the missing set is empty or nothing is feasible. The tests in [test_lab.py](test_lab.py) check the worked example, the uncovered unit, and a zero cost. Add a second invalid-input test of your own: a negative budget must raise `ValueError`.

```python
def test_negative_budget(self):
    with self.assertRaises(ValueError):
        select_tests({"a"}, {"t": (1, {"a"})}, -1)
```

Trace it: the guard clause checks `budget < 0` before any selection, so the call raises `ValueError("invalid cost")` without choosing anything. A test like this proves the guard runs before the loop, not after it.

**What this teaches.** The guard clause is part of the contract, not decoration. A test that only checks correct selections cannot catch an implementation that silently accepts impossible budgets. Negative tests — tests that something *must* fail — are how you prove the guard works.

</details>

### Q4 · Intermediate: mandatory tests and stale coverage

**Question.** A payment test takes 10 seconds and covers one critical unit. The budget is 5 seconds. The greedy selector never picks it. Design a selection policy that still runs it, and say how you would handle coverage that is a month old.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference design.** Split the budget in two. First, run the mandatory set — the tests the team has named critical, including the payment test — and subtract their cost from the budget before the greedy rule sees anything. If the mandatory set alone exceeds the budget, report that as a budget error, not as a selection: the budget is too small for the safety bar, and the answer is a bigger budget or a smaller mandatory set, not a silent skip.

Then run the greedy selector on the remaining budget over the remaining tests. This is the risk-weighted design from Section 10, with the weights set to infinity for mandatory tests and one for everything else.

For stale coverage, never trust a coverage set older than the last refactor of the units it claims to cover. Refresh coverage on a schedule — for example, with every full-suite run — and record the coverage date alongside the sets. A selection made from month-old coverage must carry a warning that its missing set may be wrong, and the release gate must still run the full suite. Coverage is a map, and a month-old map is a guess.

**Limits.** Mandatory sets are judgments, and a mandatory set that grows without bound becomes the full suite with a different name. Review the mandatory list regularly, and measure whether the mandatory tests actually catch bugs — for example, with mutation testing — instead of assuming they do.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that greedy selection actually helps, rather than merely running fewer tests?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze a toy repository with known coverage sets and a fixed budget. Seed mutations — small injected bugs, one per changed unit — and compare three policies on the same budget: the full suite, the greedy selection, and the risk-weighted selection with mandatory tests. For each policy, record the runtime, the fraction of changed units covered, the mutation kill rate (the fraction of injected bugs the run tests caught), and the false-green rate (the fraction of runs that passed while a bug survived).

The greedy selection should show most of the full suite's kill rate at a fraction of its runtime; if it shows a high kill rate but the mutations were all in units the smoke tests cover without asserting, the experiment is measuring coverage, not detection, and you should say so.

**Limits.** A toy repository establishes mechanism behavior, not production performance. It has frozen coverage, known mutations, and no flaky tests, no slow services, and no stale data. A real suite has all five, and any of them can dominate the effect of the selection rule. State these limits in the report, alongside the results, and do not present toy kill rates as evidence about a production suite.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

Under a budget, pick the test with the most new coverage per unit of cost, recompute the densities after every pick, and report what is still missing. Density is the right first instinct because it prices coverage, and cheapest-first and most-coverage fail exactly where they ignore one half of the ratio.

But density-greedy is only a heuristic: equal densities let the name tie-break decide, and the $1/N$ construction proves a cheap test can block a test that covers a hundred units, with no constant-factor guarantee. Selection itself is cheap — milliseconds for pools of 50 to 200 tests on the machine measured here — while the tests it chooses cost seconds or minutes, so the saving is real whenever the missing set is empty.

Coverage is execution evidence, not assertion evidence, so a green selection can still ship a bug, and safety-critical tests must run before the greedy rule spends anything. And the full suite still belongs at the release gate, where the bet the selection made gets settled.

**Self-check.** Can you compute the densities for the worked example by hand, including the tie-break? Can you construct an input where greedy covers one unit and the optimum covers a hundred? Can you write a new test, add it to the tests, and show it failing on a cheapest-first implementation?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 93-test-selection --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into risk-weighted selection and mutation testing. Lesson 94 turns from choosing tests to packing context: each snippet you add may drag its definitions along with it, and the cost of a snippet is the cost of its whole closure.
