# The saga: unwinding work that is already done

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Advanced · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lessons 06 and 28, especially the agent loop (Lesson 06) and the outbox pattern (Lesson 28)

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have a working saga and a concrete sense of what "compensated" means. Second pass: Sections 5–9, then read the [deep dive](DEEP_DIVE.md) and change one variable at a time. The mathematics in Sections 7 and 8 is the reason the code in Section 4 compensates in reverse order. Read them in that order and the reverse order will feel earned rather than arbitrary.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A question that needs an undo](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the saga](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: why reverse order?](#chapter-section-6)
- [7. From code to a state machine](#chapter-section-7)
- [8. The mathematics of unwinding](#chapter-section-8)
- [9. The cost of unwinding](#chapter-section-9)
- [10. Saga, two-phase commit, single transaction, outbox](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A question that needs an undo

Room and equipment reservations succeeded, but confirmation failed. Can they be rolled back like a database transaction?

![Three-panel example: Two actions committed — Reserve room, then equipment — External state has already changed. / Confirmation fails — Release equipment, then room — Run compensations in reverse order. / Compensation can fail — Equipment release fails — Reconcile; don't claim full recovery.](../../docs/diagrams/textbook/96-mobile-example.svg)
**Figure 96.1.** Reconcile; don't claim full recovery.

Imagine you run a travel assistant, and a user asks it to book a trip. The assistant does the work in steps. First it reserves a seat on the flight. Then it reserves the funds on the user's card. Then it issues the ticket. Three steps, three different services, and each step commits: the seat is held, the money is held, and then the ticket exists. When all three succeed, the user has a trip, and the story ends happily.

Now suppose the third step fails. The ticket service is down, or the seat was released by another process, or the payment hold expired between the second step and the third. The user has no ticket. But the user still has a seat reserved in their name and money held on their card — two effects that are now pointless, and one of them costs real money if it is never released.

The assistant cannot simply stop and report the failure. It has to unwind what it already did, in the right order, and say honestly what it managed to unwind and what it did not.

This is the exact point where a saga is needed. A saga is a sequence of steps where each step has a partner: a compensating action that undoes its effect. When a later step fails, the saga runs the compensations for the steps that already succeeded, in reverse order, and reports the outcome.

The idea is smaller than the hype suggests. You keep the steps. You keep the code that owns state, permission, and stopping. The one thing you add is the undo for each step, and the rule for when to run it.

> **Key idea.** A saga does not roll back. It compensates: it runs new business actions that reverse the effects of the steps that already committed. If you remember one sentence from this chapter, remember that one.

The distinction matters, and this chapter is largely about getting it exactly right. A rollback erases work as if it never happened. A compensation is a real action in the world — releasing a seat, refunding a hold — and it can itself fail, be delayed, or arrive twice.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any code, there are five ideas. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and every failure will look like a rollback.

### saga

A saga is a sequence of steps, where each step is a local transaction with a compensating action. In symbols, a saga is a list of steps $S = (s_1, s_2, \ldots, s_n)$, where $n$ is the number of steps and each step $s_i$ is a triple $(\text{name}_i, \text{execute}_i, \text{compensate}_i)$: $\text{name}_i$ is the step's name, $\text{execute}_i$ is the action that does the work, and $\text{compensate}_i$ is the action that undoes it. The steps run in order, and a failure in any step starts the compensation of the steps before it.

### local transaction

A local transaction is one step that commits on its own, in one service, with no say over the other steps. Here "local" means the step's service decides alone whether the step commits: the seat service commits the seat, the payment service commits the hold, and neither can commit or roll back the other's work. There is no shared transaction across services, and that absence is the reason the saga exists at all.

### compensation

A compensation is a business action that reverses the effect of a completed step. In symbols, for a step $s_i$ with effect $E_i$, its compensation is an action $C_i$ such that running $C_i$ after $E_i$ leaves the world as close as possible to the state before $E_i$. Here $E_i$ is the effect of executing the step and $C_i$ is the compensating action. A compensation is not an exact undo: releasing a seat is a new reservation-system action, not time travel, and a refunded hold may still appear on a statement.

### trace

A trace is the ordered record of everything the saga did: each completed step, each failed step, each compensation, and each compensation failure. In symbols, the trace is a list $T$ of entries, where each entry is a tuple such as $(\text{name}, \text{completed})$ or $(\text{name}, \text{compensated})$ or $(\text{name}, \text{failed}, \text{ErrorType})$. The trace is the saga's memory and its evidence: it is what a human reads to decide what to do next.

### reconciliation

Reconciliation is the human or automated process of resolving a saga that could not finish cleanly. A saga reports the status $\text{reconcile}$ when a compensation failed, which means the world is in a state the code cannot fix by itself, and someone must look at the trace and decide. Here $\text{reconcile}$ is not an error to hide. It is the honest report that the automatic part is over and the manual part has begun.

Notice what is missing from these definitions. There is no mention of a database transaction, a two-phase commit, or a distributed lock. That is deliberate. This chapter isolates one component — a sequence of steps with compensations — and studies it until it is boring. Distributed transactions are a different mechanism with different guarantees, and Section 10 says exactly how they compare.

One more distinction, because it prevents a common confusion later: a **compensation** reverses an effect that already happened, while a **retry** repeats an action that may not have happened. Retrying a step whose effect is uncertain can do the work twice — charge the customer twice, book the seat twice. Compensating a step whose effect is certain undoes it once. Section 5 returns to the uncertain case, because it is the most dangerous one in this chapter.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us watch a single booking go through the saga. Three steps: reserve a seat, reserve funds, issue a ticket. Here is the happy run first, and then the run where the third step fails.

![Three steps forward with undo loops underneath, and the backward walk](../../docs/diagrams/textbook/96-forward-back.svg)

**Figure 96.2.** Three steps forward, three undo loops waiting underneath. The backward walk uses the loops in reverse order.

The happy run is short. Each step executes, each step completes, and the saga reports `finished`:

| Step | Action | Trace entry | Status so far |
|---|---|---|---|
| 1 | reserve seat | `("reserve_seat", "completed")` | running |
| 2 | reserve funds | `("reserve_funds", "completed")` | running |
| 3 | issue ticket | `("issue_ticket", "completed")` | `finished` |

Walk through it slowly, because every later section refers back to this trace. The trace has three entries, one per step, in order. Nothing is compensated, because nothing failed. The status `finished` means all three effects are in place and the user has a ticket.

Now the unhappy version of the same run. The first two steps succeed, and the third step — issuing the ticket — raises a `ValueError`. Here is the whole run, as the code actually produces it:

```python
events = []
def fail():
    raise ValueError("failure")
result = saga([
    ("a", lambda: events.append("a"), lambda: events.append("-a")),
    ("b", lambda: events.append("b"), lambda: events.append("-b")),
    ("c", fail, lambda: None),
])
assert result["status"] == "compensated"
assert events == ["a", "b", "-b", "-a"]
```

Read the events list as a story: `a` runs, `b` runs, then `-b` runs, then `-a` runs. The minus sign marks the compensation. The compensations run in reverse order — `b` is undone before `a` — and the trace records all five entries:

| Order | Trace entry | Meaning |
|---|---|---|
| 1 | `("a", "completed")` | Step `a` committed |
| 2 | `("b", "completed")` | Step `b` committed |
| 3 | `("c", "failed", "ValueError")` | Step `c` failed with a `ValueError` |
| 4 | `("b", "compensated")` | Step `b` was undone |
| 5 | `("a", "compensated")` | Step `a` was undone |

Three things in this table deserve attention.

First, **the failed step is never compensated**. Step `c` has a compensation function in the list — `lambda: None` — and the saga never calls it. That is correct: `c` did not complete, so there is nothing to undo. Compensating a step that never ran would be inventing an effect to reverse. The saga compensates only the steps in its `done` list, and `c` never entered it.

Second, **the reverse order is load-bearing**. Step `b` is undone before step `a`. In the booking story, the funds are released before the seat, because the seat reservation is the foundation the funds reservation was built on: the funds were reserved *for* that seat. Undoing in forward order — releasing the seat while the funds are still held for it — would leave the payment service holding money for a seat that no longer exists. Section 6 proves why reverse order is the rule, not a preference.

Third, **the status is `compensated`, not `failed`**. The saga distinguishes three endings, and the words matter. `finished` means everything committed. `compensated` means something failed but every completed step was undone, so the world is back where it started. `reconcile` means something failed and at least one compensation failed too, so the world is in a state the code cannot fix alone.

The status is the saga's honest report about the world, not about its own feelings. A saga that says `compensated` is claiming the world is clean again. A saga that says `reconcile` is refusing to make that claim.

The lab tests in [test_lab.py](test_lab.py) check two of these endings directly: the reverse-order compensation, with the events list `["a", "b", "-b", "-a"]`, and the compensation failure, where the status must be `reconcile`. Run the full table yourself against [solution.py](solution.py) and confirm that each row comes out as shown. The numbers in this chapter are the actual output of that code, not predictions.

<a name="chapter-section-4"></a>

## 4. Building the saga

Here is the complete saga. It is fifteen lines long, and you should read every one of them, because there is nothing else hiding behind it — no database, no message queue, no hidden state.

```python
def saga(steps):
    done = []
    trace = []
    for name, execute, compensate in steps:
        try:
            execute()
        except Exception as e:
            trace.append((name, "failed", type(e).__name__))
            bad = False
            for n, undo in reversed(done):
                try:
                    undo()
                    trace.append((n, "compensated"))
                except Exception as ce:
                    bad = True
                    trace.append((n, "compensation_failed", type(ce).__name__))
            return {"status": "reconcile" if bad else "compensated", "trace": trace}
        done.append((name, compensate))
        trace.append((name, "completed"))
    return {"status": "finished", "trace": trace}
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

`done = []` creates the list of completed steps, together with their compensations. It is a list of pairs `(name, compensate)`, in the order the steps completed. Everything the saga knows about what must be undone lives here, and nothing else does. There is no hidden memory.

`trace = []` creates the record. It is a list of entries, in order, and it is returned to the caller as part of the result. The trace is the saga's evidence: it is what a human reads afterwards to decide what to do next.

`for name, execute, compensate in steps` walks the steps in order, unpacking each triple into its name, its action, and its compensation. The unpacking matters: the compensation travels with the step from the start, so that when a later step fails, the saga already knows how to undo every step that came before.

`try: execute()` runs the step, and `except Exception as e` catches any failure. The `try` block contains exactly one call, and nothing else. That narrowness is deliberate: if the compensation bookkeeping were inside the `try`, a bookkeeping bug would be mistaken for a step failure. The step's failure is caught; the saga's own bookkeeping is not inside the net.

When a step fails, the first thing the saga does is record it: `trace.append((name, "failed", type(e).__name__))`. The entry records the step's name, the word `failed`, and the exception's type name, such as `ValueError`. It records the type, not the message, because the type is the stable, checkable fact. The failed step is not added to `done` — it never completed, so there is nothing to undo.

Then comes the compensation loop: `for n, undo in reversed(done)`. Read `reversed(done)` carefully. The `done` list is in forward order — the order the steps completed — and `reversed` walks it backwards, so the most recent step is compensated first and the earliest step last. This is the reverse order from Section 3, expressed as code. The loop sets `bad = False` before it starts, and `bad` is the flag that decides the final status: it becomes `True` if any compensation fails, and stays `False` if all of them succeed.

Inside the loop, each compensation is wrapped in its own `try`, and that wrapping is the most important design decision in the whole function. If a compensation raises, the saga records `(n, "compensation_failed", type(ce).__name__)`, sets `bad = True`, and — this is the important part — **keeps going**. It does not stop at the first failed compensation.

It attempts every remaining compensation, because each completed step deserves its own undo attempt. The battery run for this chapter verified this: when both compensations failed, the trace contained both `compensation_failed` entries, and both undo functions were actually attempted.

The `return` after the loop reports the outcome: `{"status": "reconcile" if bad else "compensated", "trace": trace}`. If any compensation failed, the status is `reconcile` — the world needs a human. If all compensations succeeded, the status is `compensated` — the world is back where it started, as far as the saga can tell.

On the success path, the step is recorded after it runs: `done.append((name, compensate))` and `trace.append((name, "completed"))`. The order of these two lines matters, and it is worth pausing on. The step is added to `done` only after `execute()` returns without raising. If `execute()` raises, the lines never run, and the step never enters `done`. The `done` list is therefore exactly the set of steps that committed, and the compensation loop can trust it completely.

If the loop runs out of steps without a failure, the last line returns `{"status": "finished", "trace": trace}`. Read that line as an ethical statement, not just a return value. The saga claims `finished` only when every step completed. It never claims success when something failed, and it never claims the world is clean when a compensation failed. A system that reports honestly is worth more than a system that succeeds by lying.

### Trying it with the three endings

Run all three endings through the function and check that the answers match your hand reading:

```python
def fail():
    raise ValueError("failure")
# Happy path: three steps, three completions.
assert saga([("a", lambda: None, lambda: None)])["status"] == "finished"
# Failure at step 3: two compensations, reverse order.
assert saga([("a", lambda: None, lambda: None), ("b", lambda: None, lambda: None), ("c", fail, lambda: None)])["status"] == "compensated"
# Compensation failure: the status must be reconcile, not compensated.
def fail_undo():
    raise RuntimeError("undo failed")
assert saga([("a", lambda: None, fail_undo), ("b", fail, lambda: None)])["status"] == "reconcile"
```

These assertions are the contract, written as checks. If your implementation in [exercise.py](exercise.py) passes them, it agrees with the hand reading. Run them with `python scripts/check.py 96-saga --exercise`.

### What this code is not

This is not a database transaction. Nothing here is atomic across services, and nothing here can erase a committed step. This is not a durable orchestrator: the `done` list and the trace live in memory, and if the process crashes mid-saga, the record of what completed is gone with it. And this is not a retry mechanism — the code never re-runs a failed step, because re-running a step whose effect is uncertain can do the work twice.

That spareness is the point. When you later use a real saga orchestrator, it will do many things at once: persist events, retry compensations, reconcile unknown effects. Each of those features will be easier to understand because you have already seen the fifteen lines underneath. The orchestrator adds durability. It does not change the rule that compensations run in reverse order.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A saga that only works when everything goes right is a demo. The interesting part of the design is the failure modes, because a runtime meets far more confusing failures in production than clean ones. There are five failure modes in this chapter, and one silent danger outside the code.

**Failure at the first step.** If the first step fails, there is nothing to compensate. The saga reports `compensated` with a trace of one entry: the failure itself. That status is correct, not generous: the world is exactly where it started, because nothing committed. A saga that reported `failed` here would be honest about the step and misleading about the world. The status describes the world, not the step.

**Failure at the last step.** If the last step fails, every earlier step must be compensated. With $n$ steps and a failure at step $n$, the number of compensations is $n - 1$, where $n$ is the number of steps. The trace has $2n - 1$ entries: $n - 1$ completions, $1$ failure, and $n - 1$ compensations. For the lab's $n = 3$, that is $5$ entries, exactly as Section 3 showed.

**A compensation fails.** When a compensation raises, the saga records `compensation_failed`, sets the `bad` flag, and keeps going. The final status is `reconcile`. The design decision worth naming is the "keeps going": a saga that stopped at the first failed compensation would leave the remaining completed steps uncompensated, turning one failure into several. The battery run verified this: with two failing compensations, both undo functions were attempted, and the trace recorded both failures. Attempting everything and reporting honestly is strictly better than stopping early.

**A compensation runs twice.** Nothing in this code prevents a compensation from running twice. If the caller runs the saga again, or replays the trace, a compensation can execute a second time — and a compensation that is not idempotent will do its damage twice. Releasing a seat twice is harmless if the second release is a no-op.

Refunding a hold twice is not. Idempotency — the property that running an action twice has the same effect as running it once — is a requirement on the compensation functions, not a property the saga provides. Section 8 states it as a formula.

**An empty saga.** A saga with no steps returns `finished` with an empty trace. That is correct by the same logic as the first-step failure: nothing was asked, nothing failed, and the world is unchanged. An empty saga is not an error. It is a vacuous success, and treating it as one keeps the caller's logic simple.

> **Common mistake.** Compensating the failed step. The failed step never entered the `done` list, and its compensation must never run. If you "fix" the code by compensating every step including the failed one, you will undo an effect that never happened — and in the booking story, that means releasing a seat nobody reserved, or refunding money nobody held. The `done` list is the boundary between what happened and what did not.

**The silent danger: the unknown effect.** The most dangerous failure in this chapter is the one the code cannot see. Suppose a step times out: the call to `execute()` raises a timeout, but the effect may or may not have happened on the remote service. The code treats the step as failed, because the call raised.

But if the effect actually happened — the seat was reserved, and only the acknowledgement was lost — then the step committed in the world and never entered the `done` list, so the saga will never compensate it. The seat stays reserved, the money stays held, and the saga reports `compensated` while the world disagrees.

<a name="chapter-section-6"></a>

## 6. The hard question: why reverse order?

So far the rule has been "compensate in reverse order". Now let us ask why the rule has to be that strict, because the strictness is the whole design, and it is worth proving rather than asserting.

Start with dependencies. Step $s_2$ often depends on step $s_1$: the funds were reserved *for* the seat, the ticket was issued *for* the funds hold. Write the dependency as $s_1 \prec s_2$, where $\prec$ reads as "must come before": $s_1$ must complete before $s_2$ can run. The forward execution order is a topological order of these dependencies: every step runs after the steps it depends on. That is why the steps run in the order they are listed.

Now consider undoing. The compensation $C_2$ of step $s_2$ undoes an effect that was built on top of $s_1$'s effect. If $C_1$ runs first — if the seat is released while the funds are still held for it — then $C_2$ runs in a world where its own precondition is gone: it tries to release funds that were reserved for a seat that no longer exists.

The payment service may refuse, or it may release the funds into the wrong account, or it may fail in a way the trace records as `compensation_failed`. Any of those outcomes is worse than the reverse order, where $C_2$ runs first, while the seat still exists, and $C_1$ runs last, when nothing depends on it any more.

The rule is therefore: **compensate in the reverse of the dependency order**. In symbols, if the forward order is $s_1, s_2, \ldots, s_n$, where $n$ is the number of steps, then the compensation order is $C_n, C_{n-1}, \ldots, C_1$, where $C_i$ is the compensation of step $s_i$. The reverse of a topological order is a topological order of the reversed dependencies, which is exactly the property the undo needs: each compensation runs while everything it depends on is still in place.

![Undo a tower from the top down; pulling the bottom block first topples it](../../docs/diagrams/textbook/96-block-tower.svg)

**Figure 96.3.** Undo a tower from the top down. Pulling the bottom block first is how towers fall.

There is a second argument, and it is about what the code can guarantee. The `done` list is in forward order, and `reversed(done)` is the only order the code can produce without extra information. The saga does not know the dependency graph — it knows only the order the steps ran in.

Reverse execution order is the best approximation of reverse dependency order available from that information, and it is exact whenever the execution order respects the dependencies, which it must, because a step cannot run before its own preconditions. The code's simplicity is not a limitation here. It is the proof: **the reverse of the order that worked is the order that unworks**.

<a name="chapter-section-7"></a>

## 7. From code to a state machine

Up to now we have talked about the saga as code. It is useful to step back and describe it as a state machine, because the state machine makes the design's promises explicit — and explicit promises can be tested.

Represent the state as $S = (\text{done}, \text{trace}, \text{status})$. Three parts: $\text{done}$ is the list of completed steps with their compensations; $\text{trace}$ is the ordered record of everything that happened; $\text{status}$ is where the saga stands: running, finished, compensated, or reconcile. A state machine describes the states and the transitions allowed between them, and every event in the code maps to exactly one transition:

| Event | Transition | Invariant |
|---|---|---|
| Step succeeds | RUNNING → RUNNING | Step enters `done` with its compensation |
| Step fails | RUNNING → COMPENSATING | Failed step never enters `done` |
| Compensation succeeds | COMPENSATING → COMPENSATING | Entry recorded; continue to the next |
| Compensation fails | COMPENSATING → COMPENSATING | Entry recorded; flag set; continue to the next |
| All compensations done, none failed | COMPENSATING → COMPENSATED | World is back where it started |
| All compensations done, one failed | COMPENSATING → RECONCILE | World needs a human; trace is the evidence |
| Last step succeeds | RUNNING → FINISHED | No compensation was ever needed |

Read the invariant column as a list of promises. Each one is a property you can write a test for. "Failed step never enters `done`" is a test: fail the first step and check that no compensation runs. "Continue to the next" is a test: fail two compensations and check that both were attempted. "World needs a human" is a test: fail one compensation and check that the status is `reconcile`, not `compensated`. The state machine turns good intentions into checkable facts.

The machine also makes one thing visible that the code hides: there is no transition from COMPENSATED or RECONCILE back to RUNNING. A saga that has unwound does not resume. If the user wants to try again, they start a new saga, with a new trace, and the old trace stays as the record of what happened. That irreversibility is a feature. A system that silently re-ran a compensated saga would re-execute steps whose effects were already undone.

Production needs one more state than this chapter's saga. A step can time out with an unknown effect, and the machine needs an UNKNOWN_EFFECT state, which is the most honest state in the whole machine: it says "we do not know whether the step happened." The correct response to UNKNOWN_EFFECT is reconciliation — query the service with a stable operation ID, find out what happened, and only then decide whether to compensate.

Retrying the step blindly can do the work twice; compensating blindly can undo work that never happened. The state exists so that the code has somewhere to put its uncertainty instead of hiding it. The [deep dive](DEEP_DIVE.md) extends the machine with exactly this state.

<a name="chapter-section-8"></a>

## 8. The mathematics of unwinding

Everything so far has been about one saga. Now step back and count, because the counting is where the reverse-order rule earns its keep, and the numbers are small enough to check by hand.

Start with the trace length. Let $n$ be the number of steps, and suppose the failure happens at step $k$, where $k$ counts from $1$ and $1 \leq k \leq n$. The steps before $k$ completed, so there are $k - 1$ completion entries. The failure itself is $1$ entry. The compensations are $k - 1$ entries, one for each completed step. The total trace length is therefore:

$$|T| = (k - 1) + 1 + (k - 1) = 2k - 1$$

Here $|T|$ is the number of entries in the trace, $k$ is the index of the failing step, $k - 1$ is the number of completed steps, $1$ is the failure entry, and the second $k - 1$ is the number of compensations. Check it against the runs in Section 3: a failure at step $k = 3$ gives $|T| = 2 \times 3 - 1 = 5$ entries, and the trace in Section 3 has exactly $5$.

A failure at step $k = 2$ gives $|T| = 2 \times 2 - 1 = 3$ entries, and the compensation-failure run has exactly $3$. A failure at step $k = 1$ gives $|T| = 2 \times 1 - 1 = 1$ entry, and the first-step failure has exactly $1$.

The formula holds for every $k$, and the happy path is the separate case $|T| = n$, where $n$ is the number of steps and every step completed.

Now count the work. A saga that fails at step $k$ performs $k$ executions — the $k - 1$ steps that succeeded plus the one that failed — and $k - 1$ compensations. The total number of actions is:

$$A(k) = k + (k - 1) = 2k - 1$$

Here $A(k)$ is the total number of actions when the failure happens at step $k$, $k$ is the number of executions, and $k - 1$ is the number of compensations. The worst case is a failure at the last step, $k = n$, which performs $2n - 1$ actions: every step executed, and every step but the last compensated.

For the lab's $n = 3$, the worst case is $2 \times 3 - 1 = 5$ actions. The best case is a failure at the first step, $k = 1$, which performs $1$ action and $0$ compensations. The cost of failure is therefore linear in where it happens: a late failure costs almost twice as many actions as the steps themselves, because every completed step must be undone.

Next, the expected cost, under a teaching assumption that must be stated plainly. Suppose the failure is equally likely to happen at any step, or never to happen at all — that is, the $n + 1$ outcomes "fail at step $1$", "fail at step $2$", and so on through "fail at step $n$", plus "no failure", are equally likely. The number of compensations is $k - 1$ for a failure at step $k$, and $0$ for no failure. The expected number of compensations is therefore:

$$E[C] = \frac{1}{n + 1} \sum_{k=1}^{n} (k - 1) = \frac{1}{n + 1} \cdot \frac{n(n - 1)}{2}$$

Here $E[C]$ is the expected number of compensations, $n$ is the number of steps, $k$ is the failing step, and the sum $\sum_{k=1}^{n} (k - 1)$ adds the compensation counts for all possible failure positions. The sum $0 + 1 + 2 + \ldots + (n - 1)$ equals $\frac{n(n - 1)}{2}$, which is the standard formula for the sum of the first $n - 1$ integers.

For the lab's $n = 3$, the expected number is $E[C] = \frac{1}{4} \cdot \frac{3 \times 2}{2} = \frac{3}{4} = 0.75$ compensations per saga. That is the teaching-model answer: under uniform failure, a three-step saga performs three quarters of a compensation on average.

The uniform assumption is doing real work here, and it must not be smuggled in silently. Real failures are not uniform: late steps fail more often than early ones, because they depend on more state. The formula is a teaching model, and its value is what it motivates: keep sagas short, because the expected unwinding grows with the number of steps, and put the riskiest step as early as possible, because a failure at step $k$ costs $2k - 1$ actions.

One more formula, because it states the requirement on compensations that the code cannot enforce. A compensation $C_i$ is idempotent when running it twice has the same effect as running it once:

$$C_i(C_i(x)) = C_i(x)$$

Here $C_i$ is the compensation of step $i$, $x$ is the world state before the compensation runs, $C_i(x)$ is the state after running it once, and $C_i(C_i(x))$ is the state after running it twice. The equation says the second run changes nothing. A compensation that satisfies it can be retried safely, replayed from a trace, or run by two workers at once without double damage.

A compensation that does not satisfy it — a refund that pays twice — is a bug waiting for a retry to trigger it. The saga in this chapter cannot check idempotency. It can only assume it, and the assumption must be tested for each compensation separately, with a test that runs the compensation twice and asserts the world is unchanged by the second run.

![A staircase of three steps: a failure costs 1, 3, or 5 actions](../../docs/diagrams/textbook/96-staircase-cost.svg)

**Figure 96.4.** A failure at step 1 costs 1 action, at step 2 costs 3, at step 3 costs 5 — two more for each step later.

<a name="chapter-section-9"></a>

## 9. The cost of unwinding

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what a saga costs, and what it costs not to have one.

Look again at the code. A saga with $n$ steps performs at most $n$ executions and at most $n - 1$ compensations, so the total number of actions is at most $2n - 1$, where $n$ is the number of steps. The work is $O(n)$, where $O(n)$ means it grows linearly with the number of steps.

The `done` list holds at most $n$ entries, and the trace holds at most $2n - 1$ entries, so the memory is $O(n)$ as well. A saga of ten steps costs at most nineteen actions and nineteen trace entries. Nothing here is quadratic, nothing is exponential, and nothing grows with the size of the world — only with the number of steps in this saga.

Now compare that with the cost of not having one. A booking that fails at the last step without a saga leaves a seat reserved and money held, indefinitely. The seat is inventory nobody can sell. The hold is money the user cannot spend. The cost is not measured in actions.

It is measured in a support ticket, a manual refund, and a user who no longer trusts the assistant with their card. The saga's cost is linear and paid in code; the cost of its absence is unbounded and paid in trust.

The honest comparison is not saga versus no saga. It is this saga versus the durable orchestrator that production needs: a saga that persists its events to a log, survives a crash, retries failed compensations, and reconciles unknown effects. The orchestrator costs more — a durable store, a recovery path, an operator who reads the `reconcile` queue — and it is necessary, because the teaching saga's `done` list and trace live in memory and die with the process.

But the orchestrator's cost does not make the teaching saga redundant. The teaching saga is the cheap check that runs first: it defines the statuses, the reverse order, and the trace format that the orchestrator persists. Durability is a property of the store. The logic is a property of the saga, and the logic is what this chapter teaches.

<a name="chapter-section-10"></a>

## 10. Saga, two-phase commit, single transaction, outbox

Four mechanisms sit on the same spectrum, and choosing between them is easier once you have seen the saga working. They differ in one thing: what they guarantee when something fails, and what they cost to provide it.

A **saga** sequences local transactions with compensating actions. It guarantees that a failure triggers the undo of the steps that committed, and it guarantees an honest status: `finished`, `compensated`, or `reconcile`. It does not guarantee atomicity: between the failure and the last compensation, the world is visibly half-undone, and another process can see it. Use it when the steps live in different services that cannot share a transaction, which is the normal case for an agent calling external tools.

A **two-phase commit** coordinates a single atomic decision across services: every service prepares, and then every service commits or every service aborts, together. It guarantees atomicity, and it costs blocking: while the coordinator waits, every participant holds its locks, and a slow or crashed coordinator can leave the whole system waiting. Use it when atomicity is worth the blocking, and the participants are all under your control. Do not use it across services you do not control, because you cannot make an external service hold a lock for you.

A **single database transaction** puts all the steps in one database and lets the database roll back. It guarantees atomicity, and it costs the assumption that everything lives in that one database. Use it whenever the steps can share a database — it is simpler than a saga, cheaper than two-phase commit, and strictly better than both for that case. The saga exists for the work that cannot live in one database.

An **outbox** writes the work and the message that announces it in the same local transaction, and a relay delivers the message afterwards. It guarantees that the announcement is never lost and never sent without the work, and it costs a relay and a consumer that must handle duplicate deliveries.

Use it when one service must tell another service what happened, reliably. The outbox and the saga compose: a saga step can write its effect and its outbox message together, so that the step's announcement survives a crash the same way the step's effect does.

> **Key idea.** Start with the smallest atomic unit that fits. Add a saga only when the work spans services that cannot share a transaction. Add durability only when the saga must survive a crash. Never reach for atomicity across services you do not control.

The common failure is the reverse: reaching for a distributed transaction to solve a problem that one database handles cleanly, or reaching for a saga to solve a problem that one transaction handles cleanly. Each additional mechanism adds cost, latency, and failure surfaces. A booking inside one database does not need a saga. If you find yourself designing a saga for work that fits in a single transaction, stop and write the transaction first.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real money.

> **Misunderstanding 1 — "A saga rolls back."** No. A saga compensates. A rollback erases work as if it never happened, inside one transaction. A compensation is a new business action in the world — releasing a seat, refunding a hold — and it can fail, be delayed, or arrive twice. The trace records it because it happened, not because it was erased.

> **Misunderstanding 2 — "Compensations run in the same order as the steps."** No. Compensations run in reverse order, because each step was built on top of the steps before it. Undoing in forward order pulls the foundation out while the upper steps still depend on it. Reverse order is the rule, and Section 6 proved why.

> **Misunderstanding 3 — "A failed step needs compensating too."** No. The failed step never completed, so there is nothing to undo. The saga compensates only the steps in its `done` list. Compensating the failed step would undo an effect that never happened.

> **Misunderstanding 4 — "One failed compensation means the saga failed."** No. One failed compensation means the saga reports `reconcile`, and the saga still attempts every remaining compensation. Stopping at the first failed compensation would leave the other completed steps uncompensated, turning one failure into several. The status is honest about the world, and the attempts continue regardless.

> **Misunderstanding 5 — "The saga guarantees the world is clean."** No. The saga guarantees an honest report about the world. `compensated` means every compensation succeeded, as far as the saga can tell. `reconcile` means at least one did not. And a step that timed out with an unknown effect is in neither category — it is unknown, and it needs reconciliation by querying the service, not a status the code can assign on its own.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of tracing a saga by hand before trusting code.

### Q1 · Beginner: trace the failure

**Question.** A saga has three steps, $a$, $b$, and $c$. Steps $a$ and $b$ complete, and step $c$ raises a `ValueError`. Write the trace, the events list, and the status. Here $a$, $b$, and $c$ are the step names.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Step $a$ completes and enters `done`. Step $b$ completes and enters `done`. Step $c$ raises, so the trace records `("c", "failed", "ValueError")`, and `c` never enters `done`. The compensation loop walks `done` in reverse: `b` first, then `a`. Each compensation appends its entry and its event. The events list is `["a", "b", "-b", "-a"]`, where the minus sign marks a compensation. All compensations succeed, so the status is `compensated`.

**Answer.** Trace: `[("a", "completed"), ("b", "completed"), ("c", "failed", "ValueError"), ("b", "compensated"), ("a", "compensated")]`. Events: `["a", "b", "-b", "-a"]`. Status: `compensated`.

**What this teaches.** The trace has five entries, which is $2k - 1$ for a failure at step $k = 3$. If your trace compensated `c`, you compensated a step that never ran. If your events list reads `["a", "b", "-a", "-b"]`, you compensated in forward order.

</details>

### Q2 · Calculation: trace length and expected compensations

**Question.** A saga has $n = 5$ steps. What is the trace length when the failure happens at step $k = 4$? How many actions run in total? Under the uniform-failure teaching model from Section 8, what is the expected number of compensations?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The trace length is $|T| = 2k - 1 = 2 \times 4 - 1 = 7$ entries: $3$ completions, $1$ failure, and $3$ compensations. The total number of actions is the same count, $A(k) = 2k - 1 = 7$: $4$ executions and $3$ compensations. The expected number of compensations under the uniform model is $E[C] = \frac{1}{n + 1} \cdot \frac{n(n - 1)}{2} = \frac{1}{6} \cdot \frac{5 \times 4}{2} = \frac{10}{6} \approx 1.67$.

Verify the sum directly: the compensation counts for failures at steps $1$ through $5$ are $0, 1, 2, 3, 4$, plus $0$ for no failure, and $0 + 1 + 2 + 3 + 4 + 0 = 10$ across $6$ equally likely outcomes, so $10 / 6 \approx 1.67$.

**Answer.** Trace length $7$, total actions $7$, expected compensations $\approx 1.67$.

**What this teaches.** The cost of a failure grows with where it happens, not just with how many steps there are. A failure at step $4$ of $5$ costs seven actions; a failure at step $1$ costs one. The uniform model is a teaching assumption — real failures cluster late — and the lesson it teaches is to put the riskiest step early.

</details>

### Q3 · Coding: implement and test the saga

**Question.** Implement `saga(steps)` and add tests for the reverse-order compensation plus one compensation failure.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The reference implementation is in [solution.py](solution.py): track `done` and `trace`, run each step inside a `try`, and on failure record the failure and compensate `done` in reverse, attempting every compensation inside its own `try` and recording each outcome. The tests in [test_lab.py](test_lab.py) check the reverse-order events list `["a", "b", "-b", "-a"]` with status `compensated`, and the compensation-failure case with status `reconcile`. Add a test of your own for the empty saga:

```python
def test_empty(self):
    self.assertEqual(saga([]), {"status": "finished", "trace": []})
```

**What this teaches.** The empty case is part of the contract, not an afterthought. A test that only checks failures cannot catch an implementation that crashes on zero steps. Edge tests — empty input, first-step failure, all compensations failing — are how you prove the saga holds at its boundaries.

</details>

### Q4 · Intermediate: make the compensation idempotent

**Question.** A compensation refunds a payment hold, and running it twice would refund twice. Redesign the compensation so that running it twice has the same effect as running it once.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference design.** Give every step a stable operation ID, and make the compensation check a record before acting: look up the operation ID in the payment service's ledger, and if a refund for that ID already exists, return success without refunding again. The check and the refund must be atomic in the service — a single conditional write, keyed by the operation ID — because a check-then-act sequence with a gap between the two can still refund twice when two workers race.

Record the compensation in the saga's trace with the operation ID, so that a replay of the trace finds the same record and takes the same no-op path. Test it the way Section 8 defines it: run the compensation twice against a fake ledger and assert that the world after the second run equals the world after the first, $C_i(C_i(x)) = C_i(x)$, where $C_i$ is the compensation, $x$ is the state before it runs, and the equation says the second run changes nothing.

**Limits.** Idempotency is a property of the service, not of the saga. The saga can pass the operation ID and can retry, but only the service can make the refund conditional on it. A service that cannot check "did I already refund this ID" cannot offer an idempotent compensation, and the saga must route its failures to reconciliation instead.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that the saga actually helps, rather than merely adding compensations?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Build fake reservation, payment, and ticket services with a persistent event log and crash injection before and after each effect and each compensation. Freeze a workload of bookings with a known failure rate at each step, and run two coordinators against the same workload and the same seed: the naive coordinator, which stops at the first failure and compensates nothing, and the saga from [solution.py](solution.py).

For each booking, record the business invariant — no seat held without a ticket, no funds held without a ticket — and whether it held at the end, the number of compensations attempted, the number that failed, and the number of bookings left in `reconcile`. The saga should show zero invariant violations on the runs where all compensations succeed, and a `reconcile` status — never a silent success — on the runs where a compensation fails.

Then inject the unknown-effect case: a ticket step that commits and then loses its acknowledgement, and show that the naive saga reports `compensated` while the seat stays reserved, while a reconciliation-aware variant queries the receipt first and reports the truth. That second result is the honest limit of the chapter: it proves the teaching saga is necessary and not sufficient.

**Limits.** Fake services establish mechanism behavior, not production reliability. They have no real network, no real crashes, no real concurrency, and no measurement of the durable store the orchestrator needs. A real deployment needs the event log, the recovery path, and online evaluation against its own `reconcile` queue — none of which a frozen workload can provide. State these limits in the report, alongside the results.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

A saga is a sequence of local transactions, each paired with a compensating action, and when a later step fails the saga runs the compensations for the steps that already committed, in reverse order, and reports the outcome honestly. Compensation is a new business action in the world, not a rollback: it can fail, be delayed, or arrive twice, so it must be idempotent and its failures must be attempted anyway and reported.

The trace is the saga's evidence: completions, the failure, and every compensation outcome, in order, with a length of $2k - 1$ entries for a failure at step $k$. The statuses describe the world, not the code: `finished` means everything committed, `compensated` means everything was undone, and `reconcile` means a compensation failed and a human must look at the trace.

A step that times out with an unknown effect is in none of those categories until its receipt is queried, and that query is the difference between a teaching saga and a production one. And the cost of a saga is linear in its steps, while the cost of not having one is a seat nobody can sell and money nobody can spend.

**Self-check.** Can you explain the inputs, the state, the outputs, and the three statuses without naming a framework? Can you explain why compensations run in reverse order, and what you would change? Can you write a new assertion, add it to the tests, and show it failing on an incorrect implementation?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 96-saga --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into compensation semantics and reconciliation. Lesson 97 turns from unwinding the work to bounding the time: one shared deadline across the whole call tree, so that waiting consumes the same budget as acting.
