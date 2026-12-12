# Cost budgets are a ledger, not a guess

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** L4 · **Suggested time:** 60–120 min with the exercises · **Prerequisites:** Lessons 06 (agent loop), 31 (rate limit)

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have a working budget ledger and a concrete sense of what it reserves and what it refuses. Second pass: Sections 5–9, then work the two-worker race in Section 6 by hand before you believe it. The mathematics in Section 8 is the reason the engineering in Sections 4 and 5 exists. Read them in that order and the invariant will feel earned rather than imposed.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A question that needs a ledger](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the ledger](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: check-then-run or reserve-then-run?](#chapter-section-6)
- [7. From code to a state machine](#chapter-section-7)
- [8. The mathematics of the invariant](#chapter-section-8)
- [9. The cost of a ledger](#chapter-section-9)
- [10. Reserve, check-then-run, and post-hoc billing](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A question that needs a ledger

The budget is 100 cents. A request reserves 70 but costs only 20. When can another worker reserve 60 without overspending?

![Three-panel example: While reserved — Spent 0; reserved 70 — Only 30 free: reject a reserve of 60 / Settle actual usage — Spent 20; reserved 0 — The unused 50 becomes available / New request — Reserve 60 → accepted — Total committed is 80, within the cap](../../docs/diagrams/textbook/32-mobile-example.svg)
**Figure 32.1.** Total committed is 80, within the cap.

Imagine your agent has ten dollars to spend on a task. It splits the work between two workers, and each worker checks the balance before starting: ten dollars left, a call costs at most six. Both see enough money. Both start. Both finish, and each actually costs five dollars. The task spent ten dollars, which is exactly the budget — but only by luck.

If each call had cost its full six, the task would have spent twelve dollars on a ten-dollar budget, and nobody would have stopped it, because nobody was counting reservations. Each worker checked the balance, and the balance was fine at the moment each one looked.

Now imagine the same two workers with a ledger between them. Before starting, each worker reserves its worst-case cost: six dollars each, twelve total, against a ten-dollar limit. The ledger admits the first reservation and refuses the second, because $6 + 6 > 10$. The second worker waits, or sheds its work, or tells the user. When the first worker finishes and actually spends five, the ledger releases the unused one dollar. The task never exceeds its budget, not by luck but by construction.

That ledger is the subject of this chapter. It is called a budget, and it is smaller than the hype around cost control suggests. A budget has a limit, a spent total, and a set of pending reservations. Reserve the worst case before a call; settle the actual cost afterwards; release the difference.

That is the whole idea. The rest of this chapter is the engineering that makes it exact: how the invariant is preserved, what counts as a cost, what happens when the actual exceeds the estimate, and what the ledger can and cannot promise.

> **Key idea.** Check the balance before you start, not after you finish. A budget reserves the worst case first and settles the actual cost later, so two workers can never jointly overspend. If you remember one sentence from this chapter, remember that one.

That is the whole idea. The rest of this chapter is the engineering that makes it safe: how the ledger is built, how it fails, and how you tell a fair refusal from a broken account.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any formula, any code, or any comparison, there are five words. Learn them properly and the rest of the chapter is variations on a theme. Rush past them and every later section will feel mysterious.

### limit

The limit, written $L$, is the most the task may spend in total. It is a hard cap, not a target and not a suggestion. When the spent total plus the pending reservations reach $L$, nothing new may start.

### reserve

To reserve is to set aside a worst-case cost before work starts. A reservation names the work with a key and states the maximum it may cost. The money is not spent yet, but it is no longer available to anyone else.

### settle

To settle is to close a reservation with the actual cost, after the work finishes. The actual cost moves from reserved to spent, and the unused reservation is released back to the available balance.

### pending

Pending is the set of reservations that have been made but not yet settled. Each one is a promise that its work may still spend up to its reserved amount. The ledger must count all of them, because the money is already spoken for.

### spent

Spent is the total of all settled actual costs. It only grows, never shrinks. A refund is not a negative spend in this ledger; it is a separate event, and the code in this chapter does not model one.

Notice what is missing from these definitions. There is no mention of a particular currency, a particular provider, or a particular price list. That is deliberate. The ledger is a counting idea, not a billing idea. You can understand all of it with integers and a few numbers, no network, no API key, no account. That is exactly what this chapter does.

One more distinction, because it prevents a common confusion later: a **reservation** is a worst-case promise made before work starts. An **estimate** is a guess about what work will cost. A reservation must be at least as large as the worst case, not the expected case. If you reserve the expected cost, the actual cost can exceed the reservation, and the ledger's promise breaks. This chapter is about reservations. Lesson 31 is about the rate at which work starts.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us watch a single budget handle a short rush of reservations. The budget has a limit $L = 100$ units. Here is the whole run, measured from the reference implementation in [solution.py](solution.py):

![Cost budgets and reservations](../../docs/diagrams/textbook/32-budget.svg)

**Figure 32.2.** Spend is tracked against a cap as work runs — near the cap the system degrades, at the cap it stops.

Walk through it slowly, because every later section refers back to this trace.

First, worker `a` reserves a worst case of 60. The spent total is 0 and nothing is pending, so $0 + 0 + 60 = 60 \leq 100$, and the reservation succeeds. Then worker `b` tries to reserve 60 as well. Now the spent total is 0, the pending total is 60, and $0 + 60 + 60 = 120 > 100$, so the reservation is refused — and the refusal changes nothing, because a refused reservation records nothing.

Worker `a` finishes and settles with an actual cost of 30. The spent total becomes 30, the pending total drops to 0, and 30 units of reservation are released. Worker `b` tries again: $30 + 0 + 60 = 90 \leq 100$, so the reservation succeeds.

![Worked example: reserve 60, reject, settle, retry](../../docs/diagrams/textbook/32-budget-2.svg)

**Figure 32.3.** Settling the first reservation at 30 frees 30 units, so the second reservation then succeeds.

| Step | Action | Spent | Pending | Available | Result |
|---:|---|---:|---:|---:|---|
| 1 | reserve `a`, 60 | 0 | 60 | 40 | True |
| 2 | reserve `b`, 60 | 0 | 60 | 40 | False |
| 3 | settle `a`, 30 | 30 | 0 | 70 | settled |
| 4 | reserve `b`, 60 | 30 | 60 | 10 | True |
| 5 | settle `b`, 61 | 30 | 60 | 10 | ValueError |
| 6 | reserve `a`, 1 | 30 | 60 | 10 | ValueError |
| 7 | settle `b`, 60 | 90 | 0 | 10 | settled |

Three things in this table deserve attention.

First, **a refusal changes nothing**. The refused reservation in step 2 leaves the pending total at 60 and the available balance at 40. This is load-bearing: if a refusal recorded something, a flood of refused reservations could drain the budget and starve legitimate work. The code returns `False` before touching any state.

Second, **settling releases the difference**. Worker `a` reserved 60 and spent 30, so 30 units return to the available balance. That release is what lets worker `b` in at step 4. A ledger that never released unused reservations would be a ledger that slowly strangles its own task: every reservation would permanently consume its worst case, and the budget would run dry long before the money did.

Third, notice what does not happen. The ledger never lets a settlement exceed its reservation. Step 5 tries to settle `b` at 61 against a reservation of 60, and the ledger raises `ValueError` instead of recording an overrun. Step 6 tries to reserve under the key `a` again, after `a` already finished, and the ledger raises `ValueError` instead of double-counting the work. Keys are forever: once a key is done, it stays done.

Now consider the unhappy version of the same run. Suppose the actual cost exceeds the reservation because the estimate was wrong. Suppose two workers reserve at the same instant. Suppose the call times out and nobody knows what it cost. The ledger still has to answer, and it has to answer honestly. Section 5 is entirely about these cases.

<a name="chapter-section-4"></a>

## 4. Building the ledger

Here is the complete ledger. It is thirteen lines long, and you should read every one of them, because there is nothing else hiding behind it — no database, no hidden state, no magic.

```python
class Budget:
    def __init__(self,limit):
        if type(limit) is not int or limit<0: raise ValueError('limit')
        self.limit=limit; self.spent=0; self.pending={}; self.done=set()
    def reserve(self,key,max_cost):
        if key in self.pending or key in self.done or type(max_cost) is not int or max_cost<0: raise ValueError('reservation')
        if self.spent+sum(self.pending.values())+max_cost>self.limit: return False
        self.pending[key]=max_cost; return True
    def settle(self,key,actual):
        if key not in self.pending or type(actual) is not int or not 0<=actual<=self.pending[key]: raise ValueError('settlement')
        del self.pending[key]; self.done.add(key); self.spent+=actual
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

`def __init__(self,limit)` creates a budget with a limit. The state is four parts: `limit` is the cap, `spent` is the settled total starting at 0, `pending` is a dictionary from keys to reserved amounts, and `done` is a set of finished keys. The dictionary and the set are the ledger's memory: everything it knows about the past lives here, and nothing else does.

The first line of the constructor is validation, and it is strict. `type(limit) is not int` rejects floats, strings, and booleans — note that `type` is used instead of `isinstance` deliberately, so a boolean `True`, which is an `int` subclass in Python, is rejected too. `limit<0` rejects a negative cap. A budget that cannot hold a non-negative integer limit is not a budget; it is a broken account, and the constructor refuses to build it. The error is `ValueError('limit')`, which names the broken thing: the limit itself.

`def reserve(self,key,max_cost)` is the admission decision. Its validation comes first, before any money moves. `key in self.pending` rejects a key that is already reserved: the same work cannot reserve twice. `key in self.done` rejects a key that already finished: finished work cannot start again. `type(max_cost) is not int or max_cost<0` rejects non-integer and negative costs. The error is `ValueError('reservation')`, which names the broken thing: this reservation, not the budget.

Then comes the admission check, in a single line: `if self.spent+sum(self.pending.values())+max_cost>self.limit: return False`. Three numbers are added: the spent total, all pending reservations, and the new request. If the sum exceeds the limit, the reservation is refused — and the refusal returns before touching any state, which is the property Section 3 called load-bearing.

If the sum fits, the reservation is recorded: `self.pending[key]=max_cost; return True`. Notice that the check and the recording happen together, with no gap between them. In a single-threaded program that is enough; in a concurrent program, the gap is where the race lives, and Section 6 is about that gap.

`def settle(self,key,actual)` closes a reservation. Its validation is strict in three ways. `key not in self.pending` rejects settling work that never reserved, or work that already settled. `type(actual) is not int` rejects non-integer actuals. `not 0<=actual<=self.pending[key]` rejects negative actuals and actuals above the reservation: the actual cost may be less than the worst case, but never more. The error is `ValueError('settlement')`, which names the broken thing: this settlement.

Only after all three checks does the money move: `del self.pending[key]; self.done.add(key); self.spent+=actual`. Three steps, in order: remove the reservation, mark the key done forever, add the actual to the spent total. The released difference — reservation minus actual — simply stops being counted, which is how the available balance grows. The key enters `done` and never leaves, which is why step 6 of the trace raises instead of double-counting.

### Trying it with two workers

A ledger does not need a network to be understood. A few calls show the whole behavior. Here is the measured trace from Section 3, written as checks:

```python
b = Budget(100)
assert b.reserve('a', 60) and not b.reserve('b', 60)
b.settle('a', 30)
assert b.reserve('b', 60)
try:
    b.settle('b', 61)
except ValueError as exc:
    assert "settlement" in str(exc)
try:
    b.reserve('a', 1)
except ValueError as exc:
    assert "reservation" in str(exc)
b.settle('b', 60)
assert b.spent == 90
```

Trace it by hand before you run it. The first line reserves 60 for `a` and refuses 60 for `b`, because $0 + 60 + 60 = 120 > 100$. The settle releases 30 units, so the second reservation for `b` succeeds. Settling `b` at 61 against a reservation of 60 raises `ValueError`, and reserving under the finished key `a` raises `ValueError`. The final settle brings the spent total to $30 + 60 = 90$, with 10 units available and nothing pending.

The assertions are not decoration. They are the contract, written as checks: admit exactly what fits, refuse the rest for free, release the unused reservation, reject over-settlement and duplicate keys. When you write your own implementation in [exercise.py](exercise.py), these are the kinds of checks that will tell you whether it works. Run them with `python scripts/check.py 32-budget --exercise`.

### What this code is not

This is not a distributed ledger. There is no lock, no transaction, no coordination between two processes that each hold a budget. Two budgets in two processes would each admit their own reservations, doubling the spend. Distributed reservations need atomic updates or a single shared ledger, and that is a different design.

This is not a billing system, and it is not a price list. It counts the integers the caller declares, not the dollars the provider actually charges. If the provider's bill disagrees with the ledger, the ledger is wrong, and reconciliation is a separate step. And it is not a retry policy: it does not decide what a refused reservation should do next. It answers one question — may this work start now, at this worst-case cost? — and leaves the rest to the caller.

That spareness is the point. When you later use a real cost-control system, it will do many things at once: track multiple limits, reconcile against provider bills, enforce per-user quotas, emit metrics. Each of those features will be easier to understand because you have already seen the thirteen lines underneath. Coordination adds correctness. It does not change the ledger.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A ledger that only works when everything goes right is a demo. The interesting part of the design is the refusal paths, because a runtime meets far more refused reservations and broken inputs in production than clean runs. There are five failure cases in the code, and one silent danger outside it.

**Over-settlement.** An actual cost above its reservation raises `ValueError('settlement')`. This matters because estimates are wrong: a call reserved at 60 can genuinely cost 61, and the ledger must not silently record an overrun. The correct response is a policy decision, not a ledger change: reserve a larger worst case next time, treat the overrun as an explicit exception to reconcile, or stop the task. What the ledger must never do is quietly absorb the extra cost and pretend the invariant still holds.

**Duplicate keys.** Reserving under a key that is pending or done raises `ValueError('reservation')`. A key names one unit of work, and the ledger must never count the same work twice. This is the defense against a retry that re-reserves instead of reusing its reservation, and against a worker that settles, then reserves again under the same name. If a retry needs a new reservation, it needs a new key.

**Non-integer money.** Floats are rejected at construction and at every call. The reason is arithmetic, not pedantry. Measured in Python: `0.1 + 0.2` is `0.30000000000000004`, not `0.3`. A ledger that added float costs would drift by a fraction of a cent on every operation, and the drift would be invisible until an audit found it. Money must be counted in integer minor units — cents, not dollars — or in exact `Decimal`. The `type(limit) is not int` check is the ledger enforcing that rule at the door.

**Zero-cost reservations.** A reservation of 0 is accepted: measured, `Budget(10).reserve('z', 0)` returns `True`. That is a deliberate choice, not an oversight. A zero-cost reservation records that the work exists and may proceed, without consuming any budget. It is the ledger's way of tracking work that is genuinely free. Contrast this with Lesson 31's bucket, where a zero cost would bypass the gate: the difference is that a reservation is a record, while a token is a permission to spend.

**The silent danger: a timeout with unknown usage.** A call can time out after the provider has already billed it. The reservation is still pending, and nobody knows the actual cost. Settling at 0 would lie about the spend; settling at the reservation would overstate it; leaving it pending forever would strangle the budget.

The honest response is a third state — uncertain — that records the timeout, reconciles against the provider's records, and only then settles. The code in this chapter has no uncertain state, and that is a deliberate teaching gap: the deep dive extends the ledger with one, and production must have one.

> **Common mistake.** Treating the ledger as a guarantee about the provider's bill. The ledger limits what your code starts, at the worst-case costs your code declares. It does not limit what the provider charges, what a retry re-sends, or what a second process starts. A local ledger and a provider-side billing cap are two different gates, and both must hold for the system to stay within bounds.

One more detail deserves a second look: `reserve` sums all pending reservations on every call. That sum is $O(k)$ work, where $k$ is the number of pending reservations. A ledger with ten thousand pending reservations pays ten thousand additions per admission check. A production ledger keeps a running pending total and updates it on reserve and settle, making each check $O(1)$.

The teaching code sums because it is the simplest correct behavior. Production replaces it with a running total — and that total is itself state that must stay consistent, which is why the invariant in Section 8 is worth proving.

<a name="chapter-section-6"></a>

## 6. The hard question: check-then-run or reserve-then-run?

So far the ledger has looked obviously right. But there is a simpler pattern, and it is worth asking why we do not use it. Check-then-run looks at the balance, sees enough money, and starts the work. It is easy to explain and easy to implement. Why carry reservations instead?

Consider two workers and a limit of 100. Each worker wants to reserve a worst case of 70. Under check-then-run, each worker checks the spent total — 0 — sees $0 + 70 \leq 100$, and starts. Together they have committed to 140 against a limit of 100, and the ledger never saw either commitment, because neither worker recorded one.

The check was correct at the moment each worker looked, and wrong for the system as a whole. The gap between the check and the start is where the race lives.

Under reserve-then-run, the first worker reserves 70 and succeeds, because $0 + 0 + 70 = 70 \leq 100$. The second worker reserves 70 and is refused, because $0 + 70 + 70 = 140 > 100$. Measured on the reference implementation: `reserve('w1', 70)` returns `True`, `reserve('w2', 70)` returns `False`.

When the first worker settles at an actual cost of 40, the spent total becomes 40 and 60 units are available — still not enough for a new reservation of 70, so the second worker's retry is refused again. The ledger holds, because the reservation is the commitment, and the commitment is recorded before the work starts.

![Budget rejections and the float-money trap](../../docs/diagrams/textbook/32-budget-3.svg)

**Figure 32.4.** Duplicate keys, over-reservation actuals, and invalid costs are rejected; money uses integer minor units or Decimal, never binary float.

![Two workers reaching into the same cookie jar](../../docs/diagrams/textbook/32-cookie-jar.svg)

**Figure 32.5.** Each worker checks the spent total (0), sees 0 + 70 ≤ 100 and starts — together they commit 140 against a limit of 100, and the ledger never saw either commitment.

### Three patterns, one experiment

The comparison above is a single measurement, not a proof. But it is enough to rank the three common patterns on the property that matters here — whether two workers can jointly overspend:

| Pattern | Two workers, 70 each, limit 100 | Cost of being wrong |
|---|---:|---|
| Check-then-run | both start, 140 committed | overspend by 40, discovered after the fact |
| Reserve-then-run | one starts, one refused | one worker waits or sheds; no overspend |
| Post-hoc billing | both start, bill arrives later | overspend by 40, discovered at invoice time |

Check-then-run is the cheapest and the leakiest. Post-hoc billing is not a control at all: it measures the damage after it happens. Reserve-then-run is the only one of the three that prevents the overspend, and its price is the refusal: a worker that could have fit after settlement must wait or shed. That is the engineering trade: the ledger buys a guarantee with refusals.

![Three doors: check then run, reserve then run, bill later](../../docs/diagrams/textbook/32-three-doors.svg)

**Figure 32.6.** Check-then-run overspends by 40 and finds out later; reserve-then-run makes one worker wait and never overspends; post-hoc billing only measures the damage at invoice time.

Reserve-then-run is not always the answer. If the worst-case cost is wildly larger than the typical cost — say, a reservation of 1,000 for work that usually costs 10 — then reservations strangle the budget: only one worker can ever start, even though ten could fit. The fix is a better worst case, not a weaker ledger: measure the actual distribution, reserve a high percentile plus a margin, and reconcile overruns explicitly.

If the work cannot be bounded at all, then no ledger can guard it, and the honest response is a hard external cap — the provider's own billing limit — plus an alert.

A production ledger needs more than any of these. It needs:

- **Atomic reservations**, so two workers reserving at the same instant cannot both pass the check.
- **An uncertain state**, so a timed-out call is reconciled rather than guessed.
- **Multiple limits at once**, such as tokens, calls, wall time, and money.
- **Per-task and per-user scopes**, so one runaway task cannot drain a shared account.
- **Reconciliation**, so the ledger is checked against the provider's actual bill.

The ledger in this chapter is the beginning of that design, not the end of it. Exercise Q4 asks you to build the next step.

<a name="chapter-section-7"></a>

## 7. From code to a state machine

Up to now we have talked about the ledger as code. It is useful to step back and describe it as a state machine, because the state machine makes the design's promises explicit — and explicit promises can be tested.

Represent the state as $s = (L, S, P, D)$, where $L$ is the limit, $S$ is the spent total, $P$ is the set of pending reservations mapping keys to amounts, and $D$ is the set of finished keys. Four parts, and nothing else: the ledger's entire memory is one cap, one total, one dictionary, and one set.

A reservation is an event carrying a key $k$ and a worst-case cost $m$, where $k$ names the work and $m$ is the most it may cost. A settlement is an event carrying a key $k$ and an actual cost $a$, where $a$ is what the work really spent.

A state machine describes categories of state and the transitions allowed between them. The ledger has a small set of transitions, and every line in the code maps to exactly one of them:

| Event | Transition | Invariant |
|---|---|---|
| Reserve, $S + \sum P + m \leq L$ | RESERVE | Record $m$ under $k$; spent unchanged |
| Reserve, $S + \sum P + m > L$ | REFUSE | Record nothing; state unchanged |
| Settle, $0 \leq a \leq P[k]$ | SETTLE | Move $a$ to spent; release $m - a$; $k$ enters $D$ |
| Invalid key, cost, or actual | REJECT | Record nothing; raise, do not admit |
| Timeout, cost unknown | UNCERTAIN | Record the timeout; reconcile before settling |

Here $\sum P$ is the sum of all pending reservations, $m$ is the worst-case cost of the new reservation, and $a$ is the actual cost of the settlement. Read the invariant column as a list of promises. Each one is a property you can write a test for. "Record nothing" is a test: refuse a reservation, then check the pending total is unchanged. "Release $m - a$" is a test: settle below the reservation, then check the available balance grew by exactly the difference. " $k$ enters $D$" is a test: settle a key, then check that reserving under it again raises. The state machine turns good intentions into checkable facts.

![A shopkeeper's ledger with spent, reserved and free columns](../../docs/diagrams/textbook/32-ledger.svg)

**Figure 32.7.** The ledger records spent, reserved and free against the limit of 100; a refused reservation records nothing, a settlement releases m − a, and a settled key can never be reused.

A ledger is a small automaton with a conserved quantity. The invariant from Section 8 — spent plus reserved never exceeds the limit — is a property of every reachable state, not just of the happy path. That is why the ledger is cheap to reason about: its state is one cap, one total, one dictionary, and one set, and its transitions are checked before they happen.

Production needs a few more states than this chapter's ledger. A reservation can be **canceled** by its caller, which releases the full amount without settling. A settlement can be **uncertain**, which is the most honest state in the whole machine: it says "we do not know what this cost." The correct response to UNCERTAIN is reconciliation — ask the provider what actually happened, using a stable operation receipt — and never a blind guess.

Guessing 0 understates the spend; guessing the reservation overstates it. The state exists so that the code has somewhere to put its uncertainty instead of hiding it.

> **Common mistake.** Treating a reservation as a spend. A reservation is a promise that work may spend up to an amount. The money is not gone; it is spoken for. A system that counts reservations as spent will refuse work it could afford, and a system that forgets reservations will admit work it cannot afford. The ledger keeps the two numbers separate for exactly that reason.

<a name="chapter-section-8"></a>

## 8. The mathematics of the invariant

Everything so far has been about one ledger, one rush, a handful of reservations. Now step back and ask what the ledger guarantees over any sequence of operations, no matter how the reservations arrive. The answer is a piece of arithmetic that explains why reserve-then-run has no race.

Start with the invariant. At every moment, the spent total $S$ plus the pending reservations $\sum P$ never exceeds the limit $L$:

$$S + \sum P \leq L$$

Here $S$ is the total of all settled actual costs, $\sum P$ is the sum of all pending reservations, and $L$ is the limit. That is the whole guarantee: **the ledger never promises more than the limit, at any moment, under any sequence of operations**. There is no race to exploit, because the promise is checked against the recorded state, not against a balance observed a moment ago.

Prove it by induction over the operations, because the proof is short and it shows exactly where each check matters. Initially, $S = 0$ and $P$ is empty, so $S + \sum P = 0 \leq L$, since the constructor rejects a negative limit. A reservation of $m$ is admitted only if $S + \sum P + m \leq L$, and after recording it, the new pending sum is $\sum P + m$, so the invariant still holds.

A refused reservation changes nothing, so the invariant still holds. A settlement of $a$ against a reservation of $m$ removes $m$ from the pending sum and adds $a$ to the spent total, so the new left-hand side is $S + a + \sum P - m$, which is at most the old left-hand side, because $a \leq m$ — the settlement check enforces exactly that. So every operation preserves the invariant, and the invariant holds forever.

Work it out for numbers you can feel. Take $L = 100$. After step 1 of the trace, $S = 0$ and $\sum P = 60$, so $0 + 60 = 60 \leq 100$. After step 3, $S = 30$ and $\sum P = 0$, so $30 + 0 = 30 \leq 100$.

After step 4, $S = 30$ and $\sum P = 60$, so $30 + 60 = 90 \leq 100$. After step 7, $S = 90$ and $\sum P = 0$, so $90 + 0 = 90 \leq 100$. The available balance is $L - S - \sum P$ at every step: 40, 40, 70, 10, 10, 10, 10.

Measured on the reference implementation, the conservation check holds exactly: spent 0, pending 70, available 30, summing to 100.

The release follows from the same arithmetic. Settling an actual cost $a$ against a reservation $m$ releases $m - a$ units back to the available balance, where $m$ is the reserved worst case, $a$ is the actual cost, and $m - a$ is the released amount. Worker `a` reserved 60 and spent 30, releasing $60 - 30 = 30$.

The utilization after the trace is $S / L = 90 / 100 = 0.9$, or 90% — ten units of budget were never used, and the ledger can report exactly that.

Now the assumptions, because they matter as much as the formula. The proof assumed the check and the recording happen together, with no gap between them. In a single-threaded program that is true. In a concurrent program it is false unless the two are atomic: two workers can both pass the check before either records, and the invariant breaks.

The proof also assumed the actual cost never exceeds the reservation, which the settlement check enforces — and which a real provider can violate, because the provider's bill is not bound by your reservation. And it assumed one ledger sees every reservation. Two ledgers in two processes each enforce their own invariant, so the total can be twice the intended limit.

So $S + \sum P \leq L$ is not a prediction of a real provider's bill. Treat anyone who quotes it as one with suspicion. It is a teaching model, and its value is what it motivates: atomic reservations, honest worst cases, reconciliation against the real bill. The invariant is the reason the engineering exists.

It tells you that a budget can be a guarantee rather than a hope, whatever the arrival pattern, and that the fix for a broken invariant is structural — one shared ledger, atomic updates — not a better prompt.

The float rule follows from the same arithmetic, but in the other direction. The invariant is an exact integer inequality, and it only holds if the arithmetic is exact. Measured in Python, `0.1 + 0.2` is `0.30000000000000004`, not `0.3` — an error of $4 \times 10^{-17}$ on a single addition, which compounds across thousands of operations and is invisible until an audit.

That is why the ledger rejects floats at the door and counts in integer minor units. An invariant proved over integers is worthless if the implementation computes it over floats.

<a name="chapter-section-9"></a>

## 9. The cost of a ledger

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what the ledger itself costs, because a ledger that is slower than the work it guards is worse than no ledger.

Look again at the code. Each `reserve` computes `sum(self.pending.values())`, which adds up every pending reservation. That is $O(k)$ work, where $k$ is the number of pending reservations and $O(k)$ means the work grows linearly with $k$. Each `settle` deletes one dictionary entry and adds one set entry, which is $O(1)$ amortized — constant on average. The state is one cap, one total, one dictionary, and one set, so the memory is $O(k)$ in the number of reservations ever recorded, because finished keys stay in `done` forever.

Compare that with the token bucket from Lesson 31. A bucket's state is two numbers, so its memory is $O(1)$. A ledger's state grows with the number of keys, because it must remember which work finished — otherwise a duplicate key could double-count. That memory is the price of the ledger's promise: the bucket forgets the past, the ledger remembers it, and the memory is what makes "never count the same work twice" checkable.

A production ledger keeps a running pending total, updated on reserve and settle, so each admission check is $O(1)$ instead of $O(k)$. The trade is that the running total is itself state that must stay consistent with the dictionary: if the two disagree, the invariant is a fiction. The teaching code sums because it is the simplest correct behavior — the total is always derived from the dictionary, so the two cannot disagree.

Production replaces it with a running total and a reconciliation check, and that check is a design decision with its own trade-offs, not an afterthought.

Notice the pattern across Sections 8 and 9. Both are the same kind of argument: a small per-operation cost, repeated across a flood, becomes a structural problem — or, in the ledger's case, a structural solution. The response is also the same in both cases: do not just try harder. Change the structure — atomic reservations, a running total, exact integer arithmetic. That is what agent engineering is.

<a name="chapter-section-10"></a>

## 10. Reserve, check-then-run, and post-hoc billing

Three words from Section 6 deserve a fuller treatment now that you have seen the ledger working, because choosing between them is the first cost-control decision in any agent project, and it is easy to get wrong.

**Reserve-then-run** records a worst-case commitment before work starts, and settles the actual cost afterwards. It is the only one of the three that prevents joint overspend, because the commitment is visible to every worker before any of them starts. Its price is refusals: a worker that could have fit after settlement must wait or shed. Use it when the budget is a hard cap and the worst case is bounded.

**Check-then-run** looks at the balance, sees enough money, and starts. It is the simplest pattern, the cheapest to implement, and the leakiest: two workers can both pass the check and jointly overspend, as Section 6 measured — 140 committed against a limit of 100. Use it only when a single worker ever spends, so no race exists, or when the budget is advisory rather than hard.

**Post-hoc billing** starts the work and reads the bill afterwards. It is not a control at all: it measures the damage after it happens. Its only virtue is honesty about the past, and its only use is reconciliation — checking the ledger against the provider's actual charges. Use it as a backstop, never as the control.

These three compose. A reserve-then-run ledger can guard the front door while post-hoc billing reconciles the ledger against the provider's invoice. A check-then-run can guard a single-worker task while a reserve-then-run guards the shared account. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Reserve the worst case before the work starts, settle the actual cost afterwards, and reconcile against the provider's bill. A budget that checks after the fact is a report, not a control — and a budget that counts the wrong numbers is worse than no budget, because it gives false confidence while the real spend breaks.

The common failure is the reverse: reaching for a distributed, multi-limit, reconciled ledger to solve a problem that one local budget handles cleanly. Each additional mechanism adds cost, latency, and failure surfaces. A single agent running one task does not need a fleet-wide quota service. If you find yourself designing one for a task you could describe in a paragraph, stop and write the ledger first.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real money.

> **Misunderstanding 1 — "The budget guarantees the provider will not overcharge me."** No. The budget limits what your code starts, at the worst-case costs your code declares. The provider has its own billing, its own counting, and its own clock. If your worst cases are wrong, or a second process has its own ledger, the provider will bill you anyway. A local ledger and a provider billing cap are two different gates.

> **Misunderstanding 2 — "Reserving the expected cost is enough."** No. A reservation must cover the worst case, not the expected case. If you reserve the expected cost, the actual cost can exceed the reservation, and the settlement check will refuse to record reality. Reserve a high percentile plus a margin, and reconcile overruns explicitly.

> **Misunderstanding 3 — "A refused reservation is a failed task."** No. A refusal is the ledger doing its job. The work did not fail; it was not admitted. What happens next — wait, shed, escalate — is a policy decision, and a system that treats every refusal as an error will retry itself into a worse overload.

> **Misunderstanding 4 — "The spent total is all I need to watch."** No. The spent total is the past. The pending reservations are the future, and they are already spoken for. A system that watches only the spent total will admit work it cannot afford, because it is blind to the commitments already made. Watch spent plus pending, always.

> **Misunderstanding 5 — "The ledger is the whole cost-control design."** No. The ledger is the admission decision. A cost-control design is the ledger plus atomic reservations, an uncertain state, per-task and per-user scopes, and reconciliation against the provider's bill. A ledger without those is a demo. A ledger with them is a system.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of tracing a ledger by hand before trusting it.

### Q1 · Beginner: trace the ledger

**Question.** A budget has limit $L = 100$. Worker `a` reserves 60, worker `b` tries to reserve 60, worker `a` settles at 30, worker `b` reserves 60 again. What is the spent total, the pending total, and the available balance after each step?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Start: spent 0, pending 0, available 100. Reserve `a` 60: $0 + 0 + 60 = 60 \leq 100$, so it succeeds; spent 0, pending 60, available 40. Reserve `b` 60: $0 + 60 + 60 = 120 > 100$, so it is refused; nothing changes. Settle `a` at 30: spent becomes 30, pending drops to 0, and 30 units are released; available is $100 - 30 - 0 = 70$.

Reserve `b` 60: $30 + 0 + 60 = 90 \leq 100$, so it succeeds; spent 30, pending 60, available 10.

**Answer.** After step 1: spent 0, pending 60, available 40. After step 2: unchanged, refusal. After step 3: spent 30, pending 0, available 70. After step 4: spent 30, pending 60, available 10.

**What this teaches.** A refusal changes nothing, a settlement releases the difference, and the available balance is always $L - S - \sum P$. This is the measured trace from Section 3, and it is also the lab's contract test.

</details>

### Q2 · Calculation: the invariant and the race

**Question.** A budget has limit $L = 100$. Two workers each want to reserve a worst case of 70. Under check-then-run, how much is jointly committed? Under reserve-then-run, what happens? After the first worker settles at 40, can the second reserve 70?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Under check-then-run, each worker checks the spent total — 0 — sees $0 + 70 \leq 100$, and starts. Together they commit $70 + 70 = 140$ against a limit of 100, an overspend of 40, discovered only after the fact. Under reserve-then-run, the first reservation succeeds, because $0 + 0 + 70 = 70 \leq 100$, and the second is refused, because $0 + 70 + 70 = 140 > 100$.

After the first worker settles at 40, the spent total is 40 and 60 units are available. A new reservation of 70 needs $40 + 0 + 70 = 110 > 100$, so it is refused again. The invariant $S + \sum P \leq L$ holds at every step: $0 + 70 = 70$, then $40 + 0 = 40$, then $40 + 0 = 40$ after the refused retry.

**Answer.** Check-then-run commits 140, overspending by 40. Reserve-then-run admits one worker and refuses the other, and the retry after a settle-at-40 is refused again, because only 60 is available.

**What this teaches.** The race lives in the gap between the check and the start. A reservation closes the gap by recording the commitment before the work starts. The invariant is a guarantee about one ledger, not about a fleet — two ledgers in two processes each enforce their own.

</details>

### Q3 · Coding: implement and test the refusal paths

**Question.** Add tests for an over-settlement, a duplicate key, and a refusal that records nothing.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The trick to testing "this must not happen" is to check the ledger's state after the event, not just the return value. A refusal that secretly recorded a reservation would return `False` correctly and still corrupt the budget — only the pending total exposes it.

```python
b = Budget(100)
assert b.reserve('a', 60) and not b.reserve('b', 60)
assert b.spent == 0 and sum(b.pending.values()) == 60  # refusal recorded nothing
try:
    b.settle('a', 61)
except ValueError as exc:
    assert "settlement" in str(exc)
b.settle('a', 30)
assert b.spent == 30 and sum(b.pending.values()) == 0  # 30 released
try:
    b.reserve('a', 1)
except ValueError as exc:
    assert "reservation" in str(exc)
assert b.spent == 30  # the rejected reservation changed nothing
```

Trace the first block: reserving 60 for `a` succeeds and reserving 60 for `b` is refused, and the pending total stays 60, which proves the refusal recorded nothing. The second block tries to settle `a` at 61 against a reservation of 60, and the ledger raises `ValueError`. The third block settles at 30, releasing 30 units, and then reserving under the finished key `a` raises `ValueError`, with the spent total still 30.

**What this teaches.** Test the state, not just the return value. A ledger's promises are about what it does to its own state — the invariant holds, refusals record nothing, finished keys stay finished — and those promises are only visible in the numbers.

</details>

### Q4 · Intermediate: the uncertain state

**Question.** Extend the ledger so a timed-out call enters an explicit uncertain state instead of being settled at a guess, and state how reconciliation works.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference design.** Add `mark_uncertain(key)` and `reconcile(key, actual)`. A timed-out call moves its key from pending to an `uncertain` dictionary, keeping the full reservation counted against the limit — the money stays spoken for until the truth is known. Reconciliation asks the provider, using a stable operation receipt, what the call actually cost.

If the provider reports a cost, settle at that actual value. If the provider reports that the call never ran, release the full reservation and mark the key done with a spent value of 0. If the provider cannot answer, the key stays uncertain, the reservation stays counted, and an alert fires: a human decides, and the ledger never guesses.

A production design adds a deadline: an uncertain reservation older than $D$ is escalated, not auto-settled. Never settle an uncertain call at 0 to free the budget — that understates the spend and can hide a real charge. Never settle it at the reservation to be safe — that overstates the spend and can starve later work. The uncertain state exists so the code has somewhere to put its ignorance instead of hiding it.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that the ledger actually prevents overspend?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze a workload that covers steady reservations, two workers reserving at once, over-settlement attempts, duplicate keys, and timed-out calls with unknown usage. For each case, record the limit, the worst-case costs, and the actual costs. Run the workload against a fake ledger that counts reservations exactly and reports invariant violations. Report the invariant $S + \sum P \leq L$ at every step, the refusal rate, the released amounts, the utilization $S / L$, and the number of overspend events.

For a stochastic workload, use paired arrivals and record the seeds, so that the comparison measures the ledger rather than the luck of a particular sample. Prefer a single shared ledger per limit. Enable atomic reservations when workers run concurrently, and reconcile against the provider's bill when the run ends.

**Limits.** A fake ledger establishes mechanism behavior, not live-provider behavior. A ledger that is perfect against a simulated counter can still fail against a real provider with a different billing rule, a delayed charge, or a hidden fee. Production requires metrics on real refusal rates, atomic reservations across processes, and online evaluation against the provider's actual invoices — none of which a frozen suite can provide. State these limits in the report, alongside the results.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

A budget has a limit $L$, a spent total $S$, and pending reservations $P$, and it holds $S + \sum P \leq L$ at every moment, by checking each reservation against the recorded state before recording it. Reserve the worst case before a call; settle the actual cost afterwards; release the difference — and a refusal records nothing.

Money is counted in integer minor units, never binary float, because the invariant is an exact integer inequality and `0.1 + 0.2` is `0.30000000000000004`. The ledger costs $O(k)$ per reservation in the teaching code and $O(1)$ with a running total, and its memory grows with the number of keys because finished keys must be remembered forever.

And the ledger is the admission decision, not the whole design — atomic reservations, an uncertain state, scopes, and reconciliation are what make it a system.

**Self-check.** Can you explain the inputs, the state, the outputs, and the refusal paths without naming a provider? Can you prove the invariant by induction, and say which of its three assumptions fails first in a real deployment? Can you write a new assertion, add it to the tests, and show it failing on an incorrect implementation?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 32-budget --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into transaction-backed reservations and the uncertain state. Lesson 33 turns the ledger into evidence: paired evaluations that tell you whether a change actually helped.
