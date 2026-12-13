# Fair queueing: share the work, not the turns

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** L4 · **Suggested time:** 90–180 minutes · **Prerequisites:** Lessons 06 and 38, especially the agent loop and backpressure

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have a working deficit round-robin scheduler and a concrete sense of what "fair" actually measures. Second pass: Sections 5–9, then trace the five-round example from Section 6 by hand and change one cost at a time.

The mathematics in Sections 6 and 8 is the reason the engineering in Sections 4 and 5 exists. Read them in that order and the formulas will feel earned rather than imposed.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A queue where one tenant eats everything](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the scheduler](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: how long before the big job runs?](#chapter-section-6)
- [7. From code to invariants](#chapter-section-7)
- [8. The mathematics of fairness](#chapter-section-8)
- [9. The cost of scheduling](#chapter-section-9)
- [10. FIFO, request round robin, DRR, and weighted DRR](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A queue where one tenant eats everything

One tenant has a two-credit job, another has one-credit jobs. Can the large job ever run on a one-credit quantum?

![Three-panel example: Round one — A saves 1; B spends 1 — A's job doesn't fit, so keep its credit. / Round two — A reaches 2; B gains 1 — A's larger job can now run. / Compare fairness — Each spent two credits — Job counts differ; cost is equal.](../../docs/diagrams/textbook/88-mobile-example.svg)
**Figure 88.1.** Job counts differ; cost is equal.

Imagine you run an agent platform. Two tenants share one worker. Tenant A submits one job that costs 10 work units — a long document to summarize. Tenant B submits ten jobs that cost 1 unit each — ten short lookups. The worker takes jobs in arrival order, first in, first out.

A's job arrives first. It runs for 10 units while B's ten little jobs wait. Then B's jobs run, one unit each. The total work is 20 units either way, and FIFO did nothing wrong by its own rules: it served in arrival order. But look at it from B's side.

B waited 10 units before its first job even started, because one big job was ahead of it. From A's side, the story is the opposite: A waited nothing, and then watched its single job finish while B's ten jobs trickled through.

Now change the rule to round robin by request: alternate one job from A and one from B. The order becomes A(10), B(1), B(1), and so on — A has only one job, so after its first turn the alternation is over and B runs alone. A received 10 units of work in its single turn; B received 1 unit per turn. The turns were equal. The work was not.

This is the chapter's problem in one scene. **Fairness is about work, not turns.** When jobs cost different amounts, counting requests is the wrong currency. The scheduler needs a currency that measures work, and a rule that spends it fairly.

> **Key idea.** Deficit round robin gives each tenant the same amount of credit per round and lets it spend that credit on its own jobs, in order. A tenant with small jobs runs many per round. A tenant with one big job saves credit across rounds until it can afford it. Nobody starves, and nobody eats the whole queue.

That is the whole idea. The rest of this chapter is the engineering that makes the rule exact: how the credit accumulates, how the scheduler jumps over idle rounds, how to measure fairness, and how to tell a genuinely fair schedule from one that merely alternates.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any formula, any code, or any metric, there are five words. Learn them properly and the rest of the chapter is variations on a theme. Rush past them and every later section will feel mysterious.

### tenant

A tenant is one independent stream of work sharing the scheduler: a user, a team, a queue. Tenants are the units fairness is measured between. A tenant is not a job, and a tenant is not a priority.

### quantum

The quantum $Q$ is the credit each active tenant receives per round: a fixed number of work units, the same for every tenant. It is the scheduler's unit of fairness. A bigger $Q$ means bigger turns; a smaller $Q$ means finer interleaving.

### deficit (credit)

A tenant's credit is the work it is allowed to spend right now. Each round adds $Q$ to it. Running a job of cost $c$ subtracts $c$ from it. Unspent credit carries over to the next round while the tenant is still backlogged, and resets to zero when its queue empties.

### round

A round is one pass over all active tenants, in sorted order, in which each tenant receives its quantum and spends what it can. A round is not a unit of time. It is a unit of the algorithm, and it ends when every active tenant has had its turn.

### FIFO

First in, first out: within one tenant, jobs run in the order they arrived. The scheduler never reorders a tenant's own jobs. Fairness lives between tenants; order lives within them.

Notice what is missing from these definitions. There is no mention of threads, processes, or a particular queueing library. That is deliberate. Deficit round robin is a scheduling idea, not a systems idea. You can understand all of it with two tenants and a twenty-line function, no server, no concurrency, no clock. That is exactly what this chapter does.

One more distinction, because it prevents a common confusion later: a **quantum** is not a **time slice**. A time slice says "run for this long." A quantum says "spend this much work." The difference matters because jobs cost work, not time: a job that costs 10 units takes ten times the work of a job that costs 1, however long either one happens to take on the wall clock. Section 6 returns to this, because confusing the two is the most expensive mistake in the chapter.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us watch a single schedule go through the lab's function. Two tenants, one quantum of 1 unit. Tenant A has one job costing 3. Tenant B has three jobs costing 1 each.

| Tenant | Jobs (costs) |
|---|---|
| `a` | [3] |
| `b` | [1, 1, 1] |

Read the table slowly, because every later section refers back to these two rows.

**Round 1.** Both tenants are active. The scheduler computes how many rounds to jump — the smallest number of quanta that lets at least one waiting head job fit — which is 1, since B's head job costs 1 and one quantum is 1. Each tenant receives $1 \cdot 1 = 1$ credit.

A has 1 credit against a head job costing 3: it cannot afford it, so it spends nothing and keeps its 1 credit. B has 1 credit against a head job costing 1: it runs the job, spends its credit, and the first `('b', 1)` is recorded. B's credit is now 0.

**Round 2.** Both tenants are still active. The jump is 1 again. Each receives 1 more credit. A now has $1 + 1 = 2$ credit against a head job costing 3: still not enough, so it waits and keeps 2. B has 1 credit and runs its second job: the second `('b', 1)` is recorded. B's credit is 0 again.

**Round 3.** The jump is 1. Each receives 1 more credit. A now has $2 + 1 = 3$ credit, which exactly covers its head job costing 3: it runs, spends all 3 credit, and `('a', 3)` is recorded. A's queue is now empty, so its credit resets. B receives 1 credit and runs its third job: the last `('b', 1)` is recorded.

The complete output is the real output of the code:

```python
schedule({"a": [3], "b": [1, 1, 1]}, 1)
# [('b', 1), ('b', 1), ('a', 3), ('b', 1)]
```

Three things in this run deserve attention.

First, **A waited two rounds and that was fair**. A paid nothing for two rounds, accumulated credit, and then ran its whole job in one go. B ran one small job per round while A saved. The total work is equal — A ran 3 units, B ran 3 units — and the schedule interleaved them instead of letting A's single job block B's three. Compare with FIFO: A first, then B's three, and B's first job would have waited 3 units instead of 0.

Second, **credit is what makes the waiting productive**. Without credit, A would need a quantum of 3 to ever run — and a quantum of 3 would let B run three jobs per round, which is a different schedule with coarser interleaving. Credit decouples the quantum from the biggest job: the quantum can stay small, and big jobs simply save up. That decoupling is the whole invention.

Third, **the output order is the execution order, not a promise about time**. The list `[('b', 1), ('b', 1), ('a', 3), ('b', 1)]` says B's first job ran before A's job, and B's last job ran after it. It does not say how long anything took on a clock. The scheduler orders work; the worker executes it. Keep the two separate, or you will read latency into a list that contains no latency.

![Two piggy banks, A and B, collecting one coin per round](../../docs/diagrams/textbook/88-piggy-banks.svg)

**Figure 88.2.** Each round a coin (Q = 1) drops into each bank: B empties every round with a small job (cost 1), A fills for three rounds and then runs one big job (cost 3) — same coins, different spending.

Now consider the unhappy version of the same run. Suppose the cost estimates are wrong: A's job was estimated at 3 but actually costs 30. The scheduler gave A 3 units of work in its turn, believing that was fair — but A actually consumed 30 units of the worker, ten times its share. The schedule was fair in estimated work and unfair in real work. Fairness is only as accurate as the cost estimates, and Section 5 is entirely about these failures.

<a name="chapter-section-4"></a>

## 4. Building the scheduler

Here is the complete function. It is ten lines long, and you should read every one of them, because there is nothing else hiding behind it — no framework, no hidden state, no magic.

```python
def schedule(queues, quantum):
    from collections import deque
    if type(quantum) is not int or quantum < 1 or any(type(c) is not int or c < 1 for q in queues.values() for c in q):
        raise ValueError("invalid jobs")
    q = {k: deque(v) for k, v in queues.items()}
    credit = dict.fromkeys(q, 0)
    out = []
    active = sorted(k for k, v in q.items() if v)
    while active:
        # Jump idle rounds when no head can fit after one quantum.
        jump = max(1, min((q[k][0] - credit[k] + quantum - 1) // quantum for k in active))
        for k in active:
            credit[k] += jump * quantum
            while q[k] and q[k][0] <= credit[k]:
                c = q[k].popleft()
                credit[k] -= c
                out.append((k, c))
        active = [k for k in active if q[k]]
    return out
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

`from collections import deque` brings in the double-ended queue. Each tenant's jobs live in a deque because the scheduler always takes from the front — `popleft()` — and a deque does that in constant time. A list would work too, but removing from the front of a list costs time proportional to the list's length, and a scheduler should not pay that tax on every job.

The validation line is the contract's gate. It raises `ValueError("invalid jobs")` when the quantum is not an integer, when it is less than 1, or when any job cost is not a positive integer. Note the strictness: `type(quantum) is not int` rejects booleans and floats alike — `True` is an `int` subclass in Python, but `type(True) is int` is `False`, so a boolean quantum is rejected, and `1.5` is rejected too.

A quantum of 0 would let no job ever run, so it is invalid, not merely small. And a job cost of 0 or less would break the credit arithmetic, so it is invalid too. The gate runs before anything is scheduled, so a bad input fails fast with nothing half-done.

`q = {k: deque(v) for k, v in queues.items()}` copies each tenant's job list into its own deque. The copy matters: the caller's lists are never mutated. A scheduler that consumed the caller's data would be a scheduler that destroys its own input, and the second call would find nothing left to schedule.

`credit = dict.fromkeys(q, 0)` starts every tenant at zero credit. Nobody begins with a balance. That is a fairness choice, not an accident: a tenant that arrives with a positive balance would get a head start it did not earn.

`active = sorted(k for k, v in q.items() if v)` lists the tenants that actually have jobs, in sorted order. The sorting is the determinism contract: the same input always produces the same output, regardless of the order the tenants were listed in. Empty queues are excluded from the start, so an idle tenant never receives credit — and that exclusion is what stops idle tenants from accumulating unlimited credit while they have nothing to run.

The `while active` loop is the rounds. Each iteration is one jump of rounds, and the loop ends when no tenant has jobs left. Inside it, the jump line is the clever part:

```python
jump = max(1, min((q[k][0] - credit[k] + quantum - 1) // quantum for k in active))
```

Read it from the inside out. For each active tenant `k`, `(q[k][0] - credit[k] + quantum - 1) // quantum` is the number of quanta that tenant needs before its head job fits — the ceiling of the remaining cost divided by the quantum, computed with integer arithmetic so there is no floating-point error.

The `min(...)` over tenants takes the smallest such number: the jump that lets at least one tenant's head job fit. The `max(1, ...)` guarantees the jump is at least 1, so the loop always makes progress. Without the jump, a tenant with a head job costing 1,000,000 and a quantum of 1 would need a million rounds of adding 1 credit and checking — and the lab's test checks exactly this case, expecting the single job to complete without a million iterations.

The inner `for k in active` loop is the round itself. Each tenant receives `jump * quantum` credit, and then the `while` loop spends it: while the tenant still has jobs and its head job costs no more than its credit, pop the job, subtract its cost from the credit, and record `(tenant, cost)` in the output.

Note the two conditions in the `while`: the queue must be non-empty, and the head job must fit. A tenant whose head job is too big spends nothing this round and keeps its credit for the next one — that is A waiting in Section 3.

After the round, `active = [k for k in active if q[k]]` drops the tenants whose queues emptied. A tenant that empties leaves the active set, and — this is the important part — its leftover credit is discarded with it. An empty tenant does not bank credit for the future. When it returns with new jobs later, it starts again at zero. That reset is what keeps the scheduler fair across arrivals, and it is also what the production design in Section 10 must preserve.

### Trying it with the test cases

The test suite in [test_lab.py](test_lab.py) checks two groups of cases, and each one pins down a different part of the contract. Run them with `python scripts/check.py 88-fair-queue`.

```python
assert schedule({"a": [3], "b": [1, 1, 1]}, 1) == [("b", 1), ("b", 1), ("a", 3), ("b", 1)]
assert schedule({"a": [1000000]}, 1) == [("a", 1000000)]
with self.assertRaises(ValueError):
    schedule({"a": [0]}, 1)
```

Trace the second assertion by hand before you run it. One tenant, one job costing 1,000,000, quantum 1. The jump is `max(1, (1000000 - 0 + 1 - 1) // 1) = 1000000`. The tenant receives $1{,}000{,}000 \cdot 1 = 1{,}000{,}000$ credit in a single jump, the head job fits, it runs, and the output is `[("a", 1000000)]`. One round, not a million. That is the jump doing its job, and it is a real run of the reference code, not a prediction.

The third assertion is the validation gate: a job costing 0 raises `ValueError("invalid jobs")` before anything is scheduled. The same gate rejects a quantum of 0, a quantum of 1.5, and a negative job cost — all real runs, all raising the same error. The gate is the contract: garbage in, a clear error out, never a silently wrong schedule.

### What this code is not

This is not a concurrent scheduler. It takes a fixed batch of jobs and returns a fixed order. There are no arrivals mid-run, no deadlines, no priorities, no preemption — a job that starts is a job that finishes, and the schedule is computed before anything executes. Production needs arrivals and deadlines, and Section 10 explains what changes when they arrive.

And this is not a resource isolator. It orders work; it does not limit what a job actually consumes. If a job's real cost differs from its estimated cost, the schedule is fair in estimates and unfair in reality. Cost estimation is a separate problem, and Section 5 explains why it is the harder one.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A scheduler that only works when the costs are right is a demo. The interesting part of the design is what happens when the costs lie, because in production they usually do — a little, or a lot, and always in the direction that flatters the tenant who wrote the estimate.

**Wrong cost estimates.** The scheduler trusts the numbers it is given. If A's job was estimated at 3 but actually costs 30, A consumes ten times its fair share of the worker while the schedule claims fairness. The defense is not a better quantum. It is measurement: charge tenants for actual work, feed the error back into the estimates, and cap how far an estimate can be wrong before the tenant's future credit is adjusted. A scheduler without feedback is a scheduler that repeats its first mistake forever.

**A quantum that is too big.** With $Q = 10$, tenant B's ten 1-unit jobs all fit in a single round, and A's 10-unit job fits too — the schedule becomes FIFO with extra steps, and the interleaving that DRR exists to provide disappears. The quantum sets the granularity of fairness: too big, and the scheduler stops interleaving. The lab's quantum of 1 is the finest granularity, and it is cheap here only because the jump skips the idle rounds.

**A quantum that is too small, without the jump.** With $Q = 1$ and a head job costing 1,000,000, a naive round-by-round implementation would run a million rounds before the job fits. The lab's jump is the fix, and the test with the million-cost job exists to prove it. If you reimplement the scheduler without the jump, that test will still pass — it only checks the output, not the speed — but it will take a million iterations to do it. Correctness tests do not catch performance cliffs. Time your implementation on the big job.

**Idle credit accumulation.** A tenant with no jobs must not accumulate credit, or it will return later with a huge balance and eat the queue. The lab handles this by excluding empty queues from the active set — an idle tenant receives nothing. But notice the subtle case: a tenant whose queue empties mid-round keeps whatever credit it had left at that moment, and that credit is discarded when the tenant leaves the active set.

The reset is correct. A design that let credit survive an empty queue would be a design with a banking loophole, and a tenant that submits jobs in bursts could exploit it.

**Starvation by another name.** DRR guarantees that a backlogged tenant's head job eventually fits, because credit grows by $Q$ every round without bound. But "eventually" can be a long time: with $Q = 1$ and a job costing 1,000,000, the job waits a million rounds' worth of credit — even though the jump delivers it in one step of the code, the other tenants still run their jobs first in the output order, and the big job's wait in the schedule is real.

Long jobs wait long. That is not a bug; it is the price of fairness in work units. If a job has a deadline, fairness is the wrong objective — deadlines are, and Section 10 says so.

> **Common mistake.** Treating the output list as a latency promise. The schedule says B's first job ran before A's job. It does not say B's first job finished quickly, because the scheduler does not know how long a unit of work takes on the worker. Order is not latency, and a fair order can still have a slow worker.

One more detail deserves a second look: the scheduler sorts tenants alphabetically. That is a deliberate contract, not a courtesy. A scheduler whose tie-break depends on dictionary insertion order — or on hash randomization — produces different schedules for the same input on different runs, and a schedule that changes between runs cannot be debugged, logged, or compared. Determinism is the smallest honest output, and sorting is how it is bought.

<a name="chapter-section-6"></a>

## 6. The hard question: how long before the big job runs?

So far the scheduler has told us the order. That is the hard question, because the obvious answer is wrong, and the wrong answer is the one that gets quoted: round robin alternates, so the big job runs second.

Take the deep dive's counterexample. Tenant A has one job costing 10. Tenant B has ten jobs costing 1 each. The quantum is $Q = 2$. Round robin by request would alternate one job each: A(10), then B(1), B(1), and so on — A gets 10 units of work in its first turn, B gets 1 per turn, and the turns look equal while the work is ten-to-one.

Now run DRR by hand, round by round, with $Q = 2$. Track each tenant's credit before spending.

**Round 1.** Jump: A needs $\lceil 10 / 2 \rceil = 5$ quanta, B needs $\lceil 1 / 2 \rceil = 1$. The minimum is 1, so jump 1. Credits: A $= 2$, B $= 2$. A cannot afford 10, spends nothing. B runs two jobs, spending 2. Output so far: B, B.

**Round 2.** Jump 1. Credits: A $= 4$, B $= 2$. A still cannot afford 10. B runs two more jobs. Output: B, B, B, B.

**Round 3.** Jump 1. Credits: A $= 6$, B $= 2$. A still cannot afford 10. B runs two more jobs. Output: six B's.

**Round 4.** Jump 1. Credits: A $= 8$, B $= 2$. A still cannot afford 10. B runs two more jobs. Output: eight B's.

**Round 5.** Jump 1. Credits: A $= 10$, B $= 2$. A can finally afford its job: it runs, spending all 10. B runs its last two jobs. Output: eight B's, then A, then two B's.

The complete output is the real output of the code:

```python
schedule({"a": [10], "b": [1, 1, 1, 1, 1, 1, 1, 1, 1, 1]}, 2)
# [('b', 1), ('b', 1), ('b', 1), ('b', 1), ('b', 1),
#  ('b', 1), ('b', 1), ('b', 1), ('a', 10), ('b', 1), ('b', 1)]
```

A's first service comes after five rounds. That is the number to remember: **five rounds**, because $\lceil 10 / 2 \rceil = 5$. In general, a head job of cost $c$ with quantum $Q$ first runs in round $\lceil c / Q \rceil$, where $\lceil \cdot \rceil$ is the ceiling — the smallest integer no less than the value. That formula is the whole waiting-time story for a single job: the wait is the cost divided by the quantum, rounded up.

Now ask what request round robin does on the same workload. It alternates one job each: A(10) first, then B's jobs one per turn. A's job runs immediately — no waiting at all — but it consumes 10 units of work in one turn while B consumes 1. The first two turns deliver 10 units to A and 1 unit to B. Request round robin is fair in turns and unfair in work by a factor of 10, and that factor is exactly the cost ratio $10 / 1$.

DRR's five-round wait is the price of making the work equal: A waits, B runs small jobs, and by the end both tenants have received exactly 10 units of work each.

> **Key idea.** DRR trades waiting time for work fairness. A big job waits $\lceil c / Q \rceil$ rounds, and in exchange every tenant receives the same work per round in the long run. If the wait is unacceptable, raise the quantum — but know that you are buying shorter waits with coarser fairness.

And the jump? In the hand trace above, every jump was 1, because B's head job always fit after one quantum. The jump only matters when no head job fits after one quantum — the million-cost job in Section 4, where the jump is 1,000,000 and the job runs in a single step of the code.

The jump does not change the schedule. It changes the speed of computing it. A scheduler that produces the same output a million times faster is the same scheduler, and the test that proves it is the million-cost job.

<a name="chapter-section-7"></a>

## 7. From code to invariants

Up to now the scheduler has been a function. It is useful to step back and describe it as a set of invariants, because the invariants make the design's promises explicit — and explicit promises can be tested.

An invariant is a property that holds at a fixed point in the code, every time the code reaches that point. The scheduler has four, and each one is a property you can write a test for.

| Invariant | Where it holds | What it promises |
|---|---|---|
| Credit is never negative | After every spend | No tenant spends work it does not have |
| A backlogged tenant's credit is less than its head job's cost | After every round, if the queue is non-empty | Unspent credit is always less than one more job |
| An empty tenant holds no credit | When it leaves the active set | Idle tenants bank nothing |
| Every job in the output was once the head of its queue | At every append | Jobs run in arrival order within each tenant |

Read the second invariant carefully, because it is the subtle one. After a round, if a tenant still has jobs, its remaining credit is less than its next head job's cost — otherwise the `while` loop would have spent it. That is why A kept 1, then 2, then exactly 0 in Section 3: after round 1, A's credit of 1 was less than the head cost of 3; after round 2, its credit of 2 was still less; after round 3, it spent everything and the queue emptied.

The invariant is a test: run a schedule, and after every round, check that no backlogged tenant holds enough credit for its next job. If one does, the spending loop is broken.

A schedule $S$ describes the output order for queues $q$ and quantum $Q$. Here $S$ is the schedule, $q$ is the set of tenant queues, $Q$ is the quantum, and the schedule is a list of (tenant, cost) pairs in execution order. That notation draws the boundary between the two halves of the system precisely.

The scheduler lives in order: it decides which job runs next. The worker lives in time: it decides how long each job takes. When something goes wrong, that boundary tells you where to look. If the order is unfair, fix the scheduler. If a job is slow, fix the worker.

![A balance scale with 10 units of work on each pan, and a clock](../../docs/diagrams/textbook/88-equal-work.svg)

**Figure 88.3.** The scale balances — 10 units of work each — but the clock does not: A waited 5 rounds while B waited 0. Equal work, unequal waiting.

Production needs a few more invariants than this chapter's scheduler. A tenant's credit needs an upper bound, so that a tenant returning after a long absence cannot spend a hoarded balance all at once — the lab's reset handles the empty case, but a tenant that stays backlogged for a long time can accumulate without limit.

A weighted quantum needs a weight per tenant, so that a tenant paying for twice the share receives twice the credit per round. And the schedule needs a deadline check, because a fair order is not a timely order: a job that waits five rounds for fairness may miss a deadline that arrives in three.

> **Common mistake.** Treating a fair schedule as a fast schedule. DRR guarantees equal work in the long run. It does not guarantee short waits, low latency, or met deadlines. A big job costing $c$ waits $\lceil c / Q \rceil$ rounds by design, and a tenant with many small jobs still waits behind every tenant ahead of it in the sorted order. Fairness is about shares, not speed.

<a name="chapter-section-8"></a>

## 8. The mathematics of fairness

Everything so far has been about one schedule, one pair of tenants, one quantum. Now step back and ask how fair a schedule actually is, because "looks fair" is not a measurement — and the answer is a piece of arithmetic that explains why counting requests is the wrong currency.

Start with the measure. The Jain fairness index takes a list of work shares — how much work each tenant received — and returns a number between $1/n$ and $1$, where $n$ is the number of tenants. A value of $1$ means perfectly equal shares. A value of $1/n$ means one tenant got everything and the rest got nothing. The formula is:

$$J = \frac{(\sum_i x_i)^2}{n \sum_i x_i^2}$$

Here $J$ is the Jain fairness index, $x_i$ is the work received by tenant $i$, $n$ is the number of tenants, $\sum_i x_i$ is the total work, and $\sum_i x_i^2$ is the sum of the squared shares. Read the formula as a story: the numerator rewards total work, the denominator punishes unevenness. Squaring the shares makes a big share count more than its size — that is what turns "unequal" into a number.

Work it out for numbers you can feel, all computed from the schedules in this chapter. First, the Section 3 schedule, once it finishes: A received 3 units, B received 3 units. Then $J = (3 + 3)^2 / (2 \cdot (3^2 + 3^2)) = 36 / (2 \cdot 18) = 36 / 36 = 1.0$. Perfectly fair, as it should be: the schedule gave both tenants exactly the same work.

Second, the Section 6 deep-dive schedule, once it finishes: A received 10 units, B received 10 units. Then $J = (10 + 10)^2 / (2 \cdot (10^2 + 10^2)) = 400 / (2 \cdot 200) = 400 / 400 = 1.0$. Perfectly fair again — DRR delivers equal work in the long run, and the index confirms it.

Third, the snapshot that shows what request round robin gets wrong. After the first two turns of request round robin on the Section 6 workload, A has received 10 units and B has received 1. Then $J = (10 + 1)^2 / (2 \cdot (10^2 + 1^2)) = 121 / (2 \cdot 101) = 121 / 202 \approx 0.599$.

The index is barely above the worst possible value for two tenants, which is $1/2 = 0.5$. Two turns in, request round robin is nearly as unfair as giving everything to one tenant.

Fourth, the three-tenant case, which the code also runs: `schedule({"a": [5], "b": [2], "c": [1]}, 1)` returns `[('c', 1), ('b', 2), ('a', 5)]`. The final shares are 5, 2, and 1. Then $J = (5 + 2 + 1)^2 / (3 \cdot (5^2 + 2^2 + 1^2)) = 64 / (3 \cdot 30) = 64 / 90 \approx 0.711$.

The shares are unequal because the tenants submitted unequal total work — A submitted 5 units, C submitted 1 — and no scheduler can give C work it never submitted. The index measures what the tenants received, not what they asked for. A low index on unequal submissions is not the scheduler's fault; it is the workload's shape.

Now the weighted version, because real platforms charge different tenants differently. Give tenant $i$ a weight $w_i$, and its fair share becomes proportional to $w_i$. With weights, the quantum per round is $w_i \cdot Q$ instead of $Q$: a tenant with weight 2 receives twice the credit per round. The Jain index generalizes by comparing each tenant's share to its weighted fair share, $x_i / w_i$ instead of $x_i$.

The lab uses equal weights — every tenant receives the same $Q$ — which is the special case $w_i = 1$ for all $i$. Weighted DRR is the same algorithm with one multiplication changed, and that is the point: the credit rule is the mechanism, and the weights are the policy.

Now the assumptions, because they matter as much as the formulas. The index measures final shares, not waiting times: a schedule can score $J = 1.0$ while one tenant waits five rounds for its first job, as Section 6 showed. The index assumes the shares are the right thing to equalize — but a tenant with a deadline cares about waiting, not shares, and a tenant with tiny jobs cares about latency, not shares.

And the index is blind to order: the schedule `[('c', 1), ('b', 2), ('a', 5)]` and any reordering of the same jobs score the same $J$, even though the waiting times differ completely. Treat $J$ as a measurement of shares, not a measurement of the schedule. Its value is what it motivates: measure shares and waits separately, and never report one as if it were the other.

<a name="chapter-section-9"></a>

## 9. The cost of scheduling

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what the scheduler itself costs, and what that cost means for a queue with many jobs.

Look again at the code. Each job is popped once and appended once, so the spending work is proportional to the number of jobs. Call the total number of jobs $J$. Then the spending work is $O(J)$, where $O(J)$ means the work grows linearly with the job count. Each round also iterates over the active tenants to hand out credit, so if there are $n$ tenants and $R$ rounds, the credit work is $O(n \cdot R)$. The total is $O(J + n \cdot R)$.

The jump is what keeps $R$ small. Without it, $R$ could be as large as the biggest job cost divided by the quantum — a million rounds for the million-cost job with $Q = 1$. With the jump, each jump lands on a round where at least one head job fits, so each jump serves at least one job — and the number of jumps is at most the number of jobs, $R \le J$.

Work it out for numbers you can feel. The Section 3 schedule has $J = 4$ jobs and $n = 2$ tenants, and it runs in 3 jumps. The Section 6 schedule has $J = 11$ jobs and $n = 2$ tenants, and it runs in 5 jumps. The million-cost job has $J = 1$ and runs in 1 jump, not a million rounds — and that single number is the jump's entire value, measured in rounds saved: $1{,}000{,}000 - 1 = 999{,}999$ rounds that never happened.

Memory is simpler. The scheduler holds one deque per tenant, one credit number per tenant, and one output entry per job. The deques hold $J$ job costs in total, the credits hold $n$ numbers, and the output holds $J$ pairs. The total memory is $O(J + n)$ — linear in the jobs plus the tenants, with no hidden quadratic term.

![A staircase of rounds 1 to 5 and a jump over a huge staircase](../../docs/diagrams/textbook/88-staircase-jump.svg)

**Figure 88.4.** One coin drops into A's bank on each of rounds 1–5, with a big job (cost 10) at the top; the jump covers 1,000,000 rounds in one step, leaping over the staircase the million-cost job would need.

Notice the pattern across Sections 6, 8, and 9. All three are the same kind of argument: a small per-unit cost or wait, repeated across many jobs or many tenants, becomes a structural problem. The response is also the same in all three cases: do not just try harder. Change the structure — credit instead of turns, shares and waits measured separately, a jump that skips the rounds where nothing can run. That is what agent engineering is.

<a name="chapter-section-10"></a>

## 10. FIFO, request round robin, DRR, and weighted DRR

Four mechanisms from Section 2 deserve a fuller treatment now that you have seen the scheduler and the fairness index working, because choosing between them is the first architectural decision in any queueing project, and it is easy to get wrong.

**FIFO** serves jobs in arrival order. It is simple, it needs no state, and it is fair in the only sense it understands: first come, first served. Its weakness is the one from Section 1: one big job at the head blocks every small job behind it, and a tenant that submits first eats the worker. Use FIFO when jobs cost the same, or when arrival order is the fairness rule the users agreed to.

**Request round robin** alternates one job per tenant. It is simple, it interleaves, and it looks fair. Its weakness is the one from Section 6: it counts requests, not work, so a tenant with one 10-unit job receives ten times the work of a tenant with 1-unit jobs, and its Jain index after two turns is $0.599$ — nearly the worst possible for two tenants.

Use it only when every job costs the same, which is the case where it is identical to DRR with a quantum that fits one job.

**Deficit round robin** — the lab's scheduler — gives each tenant $Q$ credit per round and spends it on FIFO jobs. It is fair in work units, it never starves a backlogged tenant, and its long-run Jain index is $1.0$ on equal submissions. Its weakness is the one from Section 6: a big job waits $\lceil c / Q \rceil$ rounds, and fairness says nothing about deadlines. Use it when jobs have different costs and the tenants should receive equal work.

**Weighted DRR** gives each tenant $w_i \cdot Q$ credit per round, where $w_i$ is the tenant's weight. It is DRR with one multiplication changed, and it implements differentiated shares: a tenant paying for twice the share receives twice the credit. Its weakness is that the weights are a policy decision, and a wrong weight is a wrong share with a formula behind it.

Use it when tenants pay for different shares, and measure the realized shares against the weights — the index from Section 8, computed on $x_i / w_i$, is the check.

These four compose. A weighted DRR can sit behind a FIFO per tenant, which is exactly the lab's design: FIFO within, DRR between. A deadline-aware layer can sit above DRR and promote urgent jobs, paying for urgency with fairness. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Start with FIFO and measure the waits. Add DRR only when jobs cost different amounts and tenants should receive equal work. Add weights only when tenants pay for different shares. Add deadlines only when a job has a time it must meet. Never build all four at once.

The common failure is the reverse: reaching for weighted DRR with deadlines to solve a problem that FIFO handles cleanly, or — worse — running request round robin on variable-cost jobs and calling it fair because the turns alternate. Each additional mechanism adds cost, latency, and failure surfaces. A two-tenant queue does not need a committee. If you find yourself designing weights for tenants whose jobs all cost the same, stop and check whether FIFO was already the answer.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real waiting time.

> **Misunderstanding 1 — "Round robin is fair."** No. Round robin is fair in turns. When jobs cost different amounts, turns are the wrong currency, and request round robin scores a Jain index of $0.599$ after two turns on the chapter's workload — nearly the worst possible for two tenants. Fairness is about work, not turns.

> **Misunderstanding 2 — "A fair schedule is a fast schedule."** No. DRR guarantees equal work in the long run. It does not guarantee short waits: a job costing $c$ waits $\lceil c / Q \rceil$ rounds by design, and a tenant with many small jobs still waits behind every tenant ahead of it. Fairness is about shares, not speed.

> **Misunderstanding 3 — "A bigger quantum is always better."** No. A bigger quantum lets big jobs run sooner, but it coarsens the interleaving: with $Q = 10$, B's ten 1-unit jobs and A's 10-unit job all fit in one round, and the schedule becomes FIFO with extra steps. The quantum trades waiting time against interleaving granularity, and the right value depends on the job sizes.

> **Misunderstanding 4 — "The output order is the latency."** No. The schedule says which job runs before which. It says nothing about how long a unit of work takes on the worker, because the scheduler does not know. Order is not latency, and a fair order on a slow worker is still slow.

> **Misunderstanding 5 — "Idle tenants should keep their credit."** No. Credit is earned by being backlogged, not by being absent. A tenant that empties its queue loses its leftover credit, and a tenant that returns later starts at zero. Letting idle tenants bank credit is a loophole that burst submitters can exploit, and the lab closes it by dropping empty tenants from the active set.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of tracing a schedule by hand before trusting it.

### Q1 · Beginner: trace three rounds

**Question.** Tenants A `[3]` and B `[1, 1, 1]`, quantum $Q = 1$. Write the credit of each tenant at the end of each round, and the output order.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Round 1: jump 1, credits A $= 1$, B $= 1$. A cannot afford 3, spends nothing. B spends 1 and runs its first job. End of round 1: A holds 1, B holds 0, output `[('b', 1)]`. Round 2: jump 1, credits A $= 2$, B $= 1$.

A still cannot afford 3. B runs its second job. End of round 2: A holds 2, B holds 0, output `[('b', 1), ('b', 1)]`. Round 3: jump 1, credits A $= 3$, B $= 1$. A affords 3 and runs, spending everything. B runs its third job. End of round 3: A holds 0 and its queue is empty, B holds 0 and its queue is empty.

**Answer.** `[('b', 1), ('b', 1), ('a', 3), ('b', 1)]`, with end-of-round credits (A, B) of $(1, 0)$, $(2, 0)$, $(0, 0)$.

**What this teaches.** Credit is the memory of the schedule. A tenant that cannot afford its head job is not stuck — it is saving. The output order follows from the credit arithmetic, and any schedule you cannot derive from the credits is a schedule you do not understand yet.

</details>

### Q2 · Calculation: waiting time and fairness

**Question.** Tenant A has one job costing 10, tenant B has ten jobs costing 1 each, quantum $Q = 2$. After how many rounds does A's job first run? What is the Jain index of the work shares after the first two turns of request round robin, and after the full DRR schedule?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** A's job first runs when its credit reaches 10. Credit grows by 2 per round, so it needs $\lceil 10 / 2 \rceil = 5$ rounds. For request round robin, the first two turns deliver 10 units to A and 1 to B, so $J = (10 + 1)^2 / (2 \cdot (10^2 + 1^2)) = 121 / 202 \approx 0.599$.

For the full DRR schedule, both tenants receive 10 units, so $J = (10 + 10)^2 / (2 \cdot (10^2 + 10^2)) = 400 / 400 = 1.0$.

**Answer.** Five rounds; request round robin $J \approx 0.599$ after two turns; DRR $J = 1.0$ at completion.

**What this teaches.** The waiting time is $\lceil c / Q \rceil$ — cost divided by quantum, rounded up. The Jain index turns "fair" from an adjective into a number, and the number shows that request round robin is nearly as unfair as giving everything to one tenant, while DRR is exactly fair on equal submissions.

</details>

### Q3 · Coding: implement and test the scheduler

**Question.** Add tests for an empty tenant, a quantum larger than every job, and a boolean quantum.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The empty-tenant case pins down the active-set rule: `schedule({"a": [2], "b": []}, 1)` must return `[("a", 2)]`, and B must never receive credit — the test proves idle tenants are excluded, not just unserved. The large-quantum case pins down the jump's lower bound: `schedule({"a": [3], "b": [3]}, 10)` must return `[("a", 3), ("b", 3)]`, with both jobs running in a single round because each tenant receives 10 credit at once.

The boolean case pins down the strict type check: `schedule({"a": [1]}, True)` must raise `ValueError`, because `type(True) is int` is `False` even though `isinstance(True, int)` is `True` — a check written with `isinstance` would wrongly accept it.

```python
assert schedule({"a": [2], "b": []}, 1) == [("a", 2)]
assert schedule({"a": [3], "b": [3]}, 10) == [("a", 3), ("b", 3)]
try:
    schedule({"a": [1]}, True)
except ValueError as exc:
    assert "invalid jobs" in str(exc)
else:
    raise AssertionError("expected ValueError")
```

Trace the second assertion: the jump is `max(1, min((3 - 0 + 10 - 1) // 10, (3 - 0 + 10 - 1) // 10)) = max(1, 1) = 1`, so each tenant receives $1 \cdot 10 = 10$ credit, both head jobs fit, both run, and the sorted order puts A first. These three assertions are real runs of the reference code, not predictions.

**What this teaches.** Edge cases are the contract. The empty tenant, the oversized quantum, and the boolean quantum each pin down one clause of the implementation: the active set, the jump, and the strict type check. If you change any of them, one of these three fails first.

</details>

### Q4 · Intermediate: arrivals and deadlines

**Question.** Extend the scheduler to tenants that arrive mid-run with deadlines, without letting idle tenants bank credit.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference design.** Start from the runnable minimal answer in [solution.py](solution.py): the batch scheduler with its jump and its active set. Add an event clock: the scheduler processes the next event — an arrival or a deadline — and runs DRR only among the tenants backlogged at that moment. A tenant that arrives starts at zero credit, exactly as the lab's empty tenant does; a tenant whose queue empties leaves the active set and its leftover credit is discarded, exactly as the lab already does.

That is the rule that prevents banking: credit is earned by being backlogged, and it dies with the backlog.

For deadlines, add a second pass before each round: any job whose deadline falls before the next round's end is promoted ahead of the DRR order, and the promotion is logged as a fairness debt — the promoted tenant's credit is reduced by the promoted job's cost, so the debt is repaid in later rounds.

Measure both numbers separately: the Jain index on work shares, and the deadline miss rate. Tune the quantum on frozen fixtures — equal costs, skewed costs, bursty arrivals — and measure tail wait by tenant as well as shares. A scheduler tuned only for shares will be tuned to miss deadlines.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that the new scheduler improves on FIFO and request round robin?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze a workload that covers equal-cost jobs, skewed costs, bursty arrivals, and one huge job. For each workload, record the tenant queues, the quantum, and the budgets. Run FIFO, request round robin, DRR, and weighted DRR against the same workload, the same quantum, and the same budgets. Report the work shares, the Jain fairness index, the tail wait by tenant, and the starvation rate — the fraction of tenants whose first job waits more than a fixed number of rounds.

Add cost-estimation error: rerun the skewed workload with estimates off by a factor of two, and report how far the realized shares drift from the estimated shares.

For stochastic arrivals, use paired workloads and record seeds, so that the comparison measures the scheduler rather than the luck of a particular arrival pattern. Prefer FIFO when jobs cost the same. Enable DRR when jobs cost different amounts and tenants should receive equal work. Add weights only when tenants pay for different shares, and deadlines only when a job has a time it must meet.

**Limits.** A frozen workload establishes mechanism behavior, not live-system performance. A scheduler that is perfectly fair on fixed batches can still miss deadlines on live arrivals with variable costs and estimation error. Production requires online evaluation against service-level objectives, continuous measurement of realized shares against estimates, and a rollback to FIFO when the estimation error crosses its budget. State these limits in the report, alongside the results.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

Fairness is about work, not turns: deficit round robin gives each tenant the same credit per round and lets it spend that credit on its own jobs in order, so small jobs run many per round and big jobs save up across rounds. A head job of cost $c$ with quantum $Q$ first runs in round $\lceil c / Q \rceil$ — five rounds for the chapter's 10-unit job at $Q = 2$ — and in exchange the long-run work shares are exactly equal, a Jain index of $1.0$ against request round robin's $0.599$ after two turns.

The jump skips the rounds where nothing can run, so a million-cost job with $Q = 1$ completes in one jump instead of a million rounds, saving $999{,}999$ rounds. Credit is earned by being backlogged and dies with the backlog: an empty tenant holds no credit, and that reset is what stops idle tenants from banking their way to an unfair share.

The scheduler costs $O(n \cdot J)$ time and $O(J + n)$ memory, and its invariants — credit never negative, unspent credit always less than the next head job, order preserved within each tenant — are all testable. And a fair schedule is not a fast schedule: DRR guarantees equal shares, not short waits or met deadlines, and a job with a deadline needs a deadline mechanism, not a fairness mechanism.

**Self-check.** Can you explain deficit, quantum, and the jump without naming a queueing library? Can you derive the five-round wait from $\lceil c / Q \rceil$ and the Jain index from $J = (\sum_i x_i)^2 / (n \sum_i x_i^2)$, and say why request round robin scores $0.599$? Can you write a new assertion, add it to the tests, and show it failing on an implementation without the jump?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 88-fair-queue --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into weighted DRR and work-unit fairness. Lesson 89 turns from sharing work fairly to mapping what depends on what — the point where scheduling stops being the whole story and impact analysis begins.
