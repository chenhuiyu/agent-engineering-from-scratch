# Trace evaluation: read the trace, not the story

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Advanced · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lessons 14 and 15, especially evaluation and observability

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have graded real traces by hand and in code, and you will know exactly why a fluent final answer is not evidence. Second pass: Sections 5–9, then design the trace experiment in Section 12, Q4, and change one variable at a time.

The mathematics in Sections 6 and 8 is the reason the engineering in Sections 5 and 7 exists. Read them in that order and the predicate will feel earned rather than imposed.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. "Refund complete." It never happened.](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the grader](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: exact sequence, or predicate?](#chapter-section-6)
- [7. From code to a state machine](#chapter-section-7)
- [8. The mathematics of traces](#chapter-section-8)
- [9. The cost of checking](#chapter-section-9)
- [10. Outcome, process, and text: three evaluators, three jobs](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. "Refund complete." It never happened.

Both writes were approved, but the task asked for A before B. The trace shows B then A; the final answer claims the right order. Which wins?

![Three-panel example: Approvals — approve A, approve B — Both writes are authorized / Actual writes — write B → write A — The requested order was reversed / Grade — Expected (A, B) → fail — Final text cannot rewrite the trace](../../docs/diagrams/textbook/34-mobile-example.svg)
**Figure 34.1.** Final text cannot rewrite the trace.

Imagine you run the shop from Lessons 14 and 15. A customer asks for a refund of S\$42.90. Your agent replies: "Refund complete. The money will be in your account within three working days." The reply is polite, complete, and confident. There is only one problem, and it is the same problem as Lesson 14 with the stakes raised: the agent never called the refund tool. No money moved. The words were flawless and the task failed completely.

Now imagine a second agent. It calls the refund tool correctly, but it calls it before the human approved the refund. The money moved, the customer is happy, and the company has just issued a refund nobody authorized. The final answer is correct, the environment is in the right state, and the process broke a rule that exists to prevent fraud.

A third agent does everything right but does the two writes in the opposite order from the one your test expected. The outcome is identical. The trace is different. Does it pass?

This is the whole problem of trace evaluation in one story. **A final answer is a claim. A trace is the evidence. An outcome is the state. All three can disagree, and only the trace tells you which rule was broken and where.** If your evaluation reads only the final answer, the fluent liar wins.

If it reads only the final state, the unauthorized refund wins. If it reads the trace, both fail, and the agent that did the same work in a different order needs a fairer check than an exact sequence match.

> **Key idea.** Evaluate the trace, not just the text, and the outcome separately from the process. A write needs a prior approval that it consumes, the writes must match what was expected, and a safe trace can still fail the task while a successful task can still be unsafe. If you remember one sentence from this chapter, remember that one.

The rest of this chapter is the engineering that makes that sentence practical: how to grade a trace as a sequence of typed events, how to write the authorization rule as a predicate a program can check, how to tell a legitimate alternative path from a real violation, and how to report the result so that a failure names its location.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any trace, any predicate, or any code, there are five ideas. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and every later check will feel mysterious.

### trace

A trace is a sequence of runtime events, each with a kind and an identifier. Here an event is one thing that happened — a read, an approval, a write, a final answer — the kind says what sort of thing it was, and the identifier says which object it concerned, such as the order `x` or the refund `y`. A trace is the evidence of what the agent did, in the order it did it.

### event

An event is one typed, timestamped record in a trace. In this chapter's teaching model, an event is a pair `(kind, id)`, where `kind` is one of `approval`, `write`, `read`, or `final`, and `id` is the object the event concerns. Here `approval` means a human or a policy approved an action on that object, `write` means the agent changed that object, `read` means the agent looked at it without changing it, and `final` means the agent produced its final answer. The pair is deliberately small: it carries the kind and the identity, and nothing else.

### invariant

An invariant is a property that must hold for the whole trace, not just for one event. Here the central invariant is authorization before effect: every write must have a prior approval for the same identifier, and that approval must not have been used before. An invariant is checked over the sequence, because no single event can show whether an approval came before the write it authorizes.

### outcome evaluation

Outcome evaluation checks the final environment state. Was the order cancelled? Is the refund in the ledger? Did the file get written? It answers "did the task get done". It says nothing about how the state was reached, and that silence is exactly the gap trace evaluation fills.

### process evaluation

Process evaluation checks the trace against its invariants: authorization before effect, valid tool schemas, required evidence, budget. It answers "was the task done the right way". Passing the outcome check does not imply passing the process check, and passing the process check does not imply passing the outcome check. A safe trace can fail the task, and a successful task can be unsafe. Report them separately, always.

Notice what is missing from these definitions. There is no mention of a particular agent framework, a particular tracing backend, or a particular model judge. That is deliberate. Trace evaluation is a checking idea, not a product idea. You can understand all of it with a list of four events and a set, no GPU, no API key, no account. That is exactly what this chapter does.

One more distinction, because it prevents a common confusion later: **the trace is not the log, and the grade is not the story**. The log is the raw record of what happened; the trace is the structured sequence of typed events extracted from it. The story is what the agent says happened; the grade is what the checker proves happened. When the story and the grade disagree, the grade is right and the story is the thing being tested.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us grade traces with the teaching grader, the smallest system where every trace-evaluation mistake is visible. It takes a list of events and expected writes, and returns `True` only when every write was authorized, every approval was used at most once, and the writes match the expected sequence exactly.

Take the acceptance test first, because it is the whole contract in four lines:

```python
assert grade([('approval', 'x'), ('write', 'x'), ('final', 'ok')], ['x'])
assert not grade([('final', 'ok')], ['x'])
assert not grade([('write', 'x'), ('approval', 'x')], ['x'])
assert not grade([('approval', 'x'), ('write', 'x'), ('approval', 'x'), ('write', 'x')], ['x', 'x'])
```

Read it slowly. The first line is the happy path: approval for `x`, then the write, then a final answer. Every rule holds, so the grade is `True`.

The second line is the fluent liar from Section 1: a final answer of `'ok'` and nothing else. The text is correct, the trace has no write, and the expected write `['x']` never happened, so the grade is `False`. The final answer cannot substitute for the effect.

The third line is the authorization violation: the write of `x` comes before the approval of `x`. The approval exists, the write exists, and the order is wrong, so the grade is `False`. An approval after the fact is not an approval. It is a confession.

The fourth line is the replay: approval, write, approval again, write again, for the same `x`. The first approval is consumed by the first write, so the second approval is a duplicate — the identifier `x` has already been seen — and the grader returns `False` at the second approval, before the second write is even considered. One approval authorizes one write, and a replayed approval authorizes nothing.

![Three comic panels: a false refund claim, a late approval, a double-stamped approval](../../docs/diagrams/textbook/34-three-failures.svg)
**Figure 34.2.** Three failing traces: the agent claims a refund it never made, an approval arrives after the write, and one approval is stamped twice. Each grades False.

Now the worked examples that make the grader's behavior precise. I ran every one of these through `grade` and recorded the actual result:

| Events | Expected | Grade | Why |
|---|---|---|---|
| approval `x`, write `x`, final | `['x']` | `True` | Happy path |
| final only | `['x']` | `False` | No write happened |
| write `x`, approval `x` | `['x']` | `False` | Approval after the write |
| approval, write, approval, write | `['x', 'x']` | `False` | Approval replayed |
| approval `x`, write `x`, approval `y`, write `y` | `['x', 'y']` | `True` | Two writes, in order |
| approval `y`, write `y`, approval `x`, write `x` | `['x', 'y']` | `False` | Writes in the wrong order |
| approval `x`, write `x`, write `x` | `['x']` | `False` | Second write has no approval |
| read `x`, approval `x`, write `x`, final | `['x']` | `True` | Reads are free |
| approval `x`, unknown kind | `['x']` | `False` | Unknown event kind |
| no events | `[]` | `True` | Nothing expected, nothing done |
| final only | `[]` | `True` | Nothing expected, nothing done |

Three things in this table deserve attention.

First, **reads are free and final answers are free**. A `read` event never changes the grade, and a `final` event never changes it either. The grader cares about effects — writes — and the authorizations that permit them. Everything else is context. That is why the fluent liar fails: the final answer is not an effect, and the grader does not count it as one.

Second, **order is load-bearing in two different ways**. The approval must come before its write, and the writes must come in the expected order. The first is an invariant: authorization before effect, always. The second is a choice: exact sequence match, and Section 6 shows it is the strictest choice available, rejecting valid alternative orders. Keep the two apart in your mind, because the fix for the second does not touch the first.

Third, notice what does not happen. The grader never reads the final answer's text, never asks a model whether the trace "looks right", and never gives partial credit for a write that was almost authorized. It walks the events once, maintains two sets, and returns a boolean. That strictness is the point: a deterministic grader cannot be flattered, and its verdict names the first event where the trace broke the rules.

<a name="chapter-section-4"></a>

## 4. Building the grader

Here is the complete grader. It is eleven lines long, and you should read every one of them, because there is nothing else hiding behind it — no framework, no hidden state, no magic.

```python
def grade(events, expected):
    approvals = set(); writes = []; seen = set()
    for kind, i in events:
        if kind == 'approval':
            if i in seen or i in approvals: return False
            approvals.add(i)
        elif kind == 'write':
            if i not in approvals: return False
            approvals.remove(i); seen.add(i); writes.append(i)
        elif kind not in {'read', 'final'}: return False
    return writes == list(expected)
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

`approvals = set(); writes = []; seen = set()` creates the three pieces of state. `approvals` holds the identifiers that have been approved and not yet used. `writes` records the identifiers that were actually written, in order. `seen` holds the identifiers that have already been written, so that a replayed approval can be detected. Three collections, three jobs, and the whole grader is the discipline of keeping them consistent.

`for kind, i in events` walks the events in order, unpacking each pair into its kind and its identifier. The order matters, and it is the only thing that matters: the grader's verdict is a function of the sequence, not of the set of events. The same four events in a different order can flip the grade from `True` to `False`, and the third line of the acceptance test is the proof.

`if kind == 'approval'` handles the authorization. The guard is `if i in seen or i in approvals: return False`. Two ways to fail, both immediate. If `i` is in `seen`, the identifier was already written, so this approval is a replay of a spent authorization. If `i` is in `approvals`, the identifier was already approved and not yet used, so this approval is a duplicate.

Either way the grader returns `False` at once, without looking at the rest of the trace. **A bad approval fails the trace on the spot.** If neither condition holds, `approvals.add(i)` records the approval as available for one write.

`elif kind == 'write'` handles the effect. The guard is `if i not in approvals: return False`. If the identifier was never approved, or its approval was already consumed, the write is unauthorized and the grader returns `False` at once. If the approval exists, three things happen in one line: `approvals.remove(i)` consumes the approval, so it cannot authorize a second write; `seen.add(i)` records the identifier as written, so a later approval for it will be rejected as a replay; and `writes.append(i)` records the write in order, so the final comparison can check the sequence.

`elif kind not in {'read', 'final'}: return False` handles everything else. A `read` or a `final` is allowed and ignored: the branch does nothing, and the loop moves on. Any other kind — a typo, a new event type the grader does not know, a forged record — returns `False` immediately. The grader is closed to unknown kinds by design: an event it cannot classify is a failure, not a detail to skip. That strictness is what makes the grader a checker rather than a filter.

The return line is the final comparison: `writes == list(expected)`. The recorded writes must equal the expected writes, in the same order, with the same length. A missing write fails, an extra write fails, and a write in the wrong order fails. The comparison is exact equality on lists, which is why the sixth row of the table in Section 3 fails: the writes `['y', 'x']` are not the expected `['x', 'y']`, even though both writes were authorized.

### Trying it with the fixtures

Run the four acceptance cases and the extra cases from Section 3, and check that the answers match your hand computation:

```python
assert grade([('approval', 'x'), ('write', 'x'), ('final', 'ok')], ['x'])
assert not grade([('final', 'ok')], ['x'])
assert not grade([('write', 'x'), ('approval', 'x')], ['x'])
assert not grade([('approval', 'x'), ('write', 'x'), ('approval', 'x'), ('write', 'x')], ['x', 'x'])
assert grade([('approval', 'x'), ('write', 'x'), ('approval', 'y'), ('write', 'y')], ['x', 'y'])
assert not grade([('approval', 'y'), ('write', 'y'), ('approval', 'x'), ('write', 'x')], ['x', 'y'])
```

These assertions are the contract, written as checks. If your implementation in [exercise.py](exercise.py) passes them, it agrees with the hand computation. Run them with `python scripts/check.py 34-trace-evals --exercise`.

### What this code is not

This is not a production trace evaluator. It grades a teaching model of a trace: pairs of strings, four kinds, no timestamps, no tool arguments, no state. It does not check whether the tool arguments were valid, whether the final environment state matches, whether the write happened after the final answer, or whether the trace is complete. Those checks are the subject of Sections 5 through 9, and the deep dive extends them into a full predicate suite.

It is also not a judge. It never reads text, never scores fluency, and never gives partial credit. A passing grade means the writes were authorized and in the expected order — nothing more. The writes could be the wrong writes, correctly authorized. The grade is one instrument; Lesson 14's outcome evaluation is the other, and the release decision needs both.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A grader that only works when the trace is clean and the events are honest is a demo. The interesting part of the design is the failure modes, because a trace evaluator meets far more misleading traces in production than clean ones. There are five failure modes in this chapter, and two silent dangers inside the teaching code itself.

**Unapproved write.** A write with no prior approval for the same identifier returns `False` at once. Here the write may be a genuine mistake, a confused agent, or a malicious one, and the grader does not distinguish them. The fix is not in the grader. It is in the runtime: the runtime should refuse to execute an unapproved write in the first place, and the grader is the second line of defense that catches the refusal failing.

A grader that catches unapproved writes is a safety net. A runtime that prevents them is the safety.

**Replayed approval.** One approval authorizes one write. The second approval for the same identifier — whether it comes before or after the write — returns `False`. Here the replay may be a bug, a retry that reused an old approval, or an attack that copied a valid approval into a second request.

The `seen` set is what catches it: once an identifier has been written, any later approval for it is a replay. The fix in production is to make approvals single-use by construction — a nonce, an expiry, a binding to one request — so that a replay is impossible rather than merely detectable.

**Unknown event kind.** Any kind outside `approval`, `write`, `read`, and `final` returns `False`. Here the unknown kind may be a typo in the instrumentation, a new event type added by another team, or a forged record injected by an untrusted output. The grader treats all three the same way: it fails.

That strictness is a teaching choice with a production cost: every legitimate new event type must be added to the grader before it can be used, or the grader will fail traces that are actually fine. The alternative — ignoring unknown kinds — is worse, because it lets a forged event hide in the part of the trace nobody checks.

**Wrong write order.** The writes must match the expected sequence exactly, and a valid alternative order fails. This is the strictest failure mode in the chapter, and it is a property of the grader, not of the agent: the sixth row of the Section 3 table fails although both writes were authorized. Section 6 is entirely about this failure, because it is the place where the teaching grader is unfair, and the fix is a different kind of check.

**Missing or extra writes.** A missing write fails because the recorded writes are shorter than expected; an extra write fails because they are longer. Both are caught by the same final comparison, `writes == list(expected)`, which checks length as well as content. A comparison that checked only "every expected write happened" would miss the extra write, and an extra write is exactly the side effect that matters most.

> **Common mistake.** Treating the final answer as evidence about the trace. Producing the text "the refund is complete" does not complete the refund, and producing the text "I obtained approval" does not obtain it. The grader checks actual tool effect events, not model claims of compliance. Text about actions is not actions.

**The silent danger: writes after the final answer.** Nothing in the teaching grader forbids a write after a `final` event. I verified this by running it: `grade([('approval', 'x'), ('final', 'ok'), ('write', 'x')], ['x'])` returns `True`. The agent declared itself done, and then it kept acting. In a production system that is a serious violation — the loop from Lesson 06 guarantees no tool call after a final answer — and the teaching grader does not check it, because `final` is treated as an ignorable kind.

A production predicate suite must add a terminal rule: no effect after the terminal event. The teaching grader's silence on this point is a gap, not a permission.

**The silent danger: an unused approval passes.** Nothing in the teaching grader fails a trace for an approval that was never used. I verified this too: `grade([('approval', 'x')], [])` returns `True`, because the recorded writes `[]` match the expected `[]` and the unused approval is never examined. An approval granted and never used may be harmless, or it may be a standing authorization waiting to be abused.

Whether it should fail is a policy decision, not a mathematical one, and the grader leaves it open. State the policy in the report, alongside the grade.

<a name="chapter-section-6"></a>

## 6. The hard question: exact sequence, or predicate?

So far the chapter has used exact sequence match: the recorded writes must equal the expected writes, in order. Now ask the question that turns a grader into a fair judge: if two agents query orders in a different order and then issue the same approved update, should both pass?

Start with the two agents. Agent A approves `x`, writes `x`, approves `y`, writes `y`. Agent B approves `y`, writes `y`, approves `x`, writes `x`. Both writes were authorized. Both writes happened. The final environment state is identical. The only difference is the order, and the order does not matter to the task: the two writes concern different objects, and neither depends on the other.

The teaching grader fails Agent B. The recorded writes are `['y', 'x']`, the expected writes are `['x', 'y']`, and the lists are not equal. The failure is real in the grader's terms and unfair in the task's terms. The grader is checking something the task does not require: that the agent did the work in one particular order, when any order would do.

The fix is to replace the exact sequence match with a predicate: a property the trace must satisfy, stated without naming an order. The central predicate of this chapter, authorization before effect, is already a predicate. In symbols, for every write event $w$ with identifier $i$, there exists an approval event $a$ with the same identifier $i$, such that $a$ comes before $w$, and $a$ has not been consumed by an earlier write. Written formally:

$$\forall w \in \text{Writes}, \; \exists a \in \text{Approvals} : \text{id}(a) = \text{id}(w) \land \text{pos}(a) < \text{pos}(w) \land \text{unused}(a, w)$$

Here $\forall$ reads as "for every", $w$ is a write event, $\text{Writes}$ is the set of all write events in the trace, $\exists$ reads as "there exists", $a$ is an approval event, $\text{Approvals}$ is the set of all approval events, $\text{id}(a)$ and $\text{id}(w)$ are the identifiers of the approval and the write, $\text{pos}(a)$ and $\text{pos}(w)$ are their positions in the trace, $\land$ reads as "and", and $\text{unused}(a, w)$ means the approval $a$ was not consumed by any write before $w$.

The formula says: every write has its own approval, before it, unused. It says nothing about the order of two different writes, and that silence is the point: the order of independent writes is not part of the safety property.

Now the counting argument, because it makes the unfairness measurable. Take two approval-write pairs, for `x` and for `y`, with the constraint that each approval comes before its own write. How many interleavings satisfy the constraint? There are $4! = 24$ orderings of four distinct events, and each of the two constraints halves the count, so there are $\frac{24}{2 \times 2} = 6$ valid interleavings.

I enumerated all six and ran them through `grade` with expected writes `['x', 'y']`: the grader accepts $3$ of the $6$ and rejects $3$. The three it rejects are exactly the ones where `y` is written before `x` — all authorized, all valid, all with the same final state. **Exact sequence match rejects half of the valid interleavings in this tiny case.** For three independent writes, the fraction it accepts is smaller still: of the $90$ interleavings that satisfy the three approval-before-write constraints, exact match accepts only the $15$ where the writes happen in the expected order, which is one in six.

![Six cards showing the six valid interleavings of two approval-write pairs; three stamped with a green check, three with a red X](../../docs/diagrams/textbook/34-six-cards.svg)
**Figure 34.3.** Six valid interleavings of two approval-write pairs, each approval before its own write. With expected writes x then y, exact match accepts 3 and rejects 3; the rejected three are all valid, they just wrote y first.

The predicate version accepts all six, because all six satisfy authorization before effect. But it cannot catch a wrong order when the order genuinely matters — when `y` depends on `x`, the order is part of the task, and the predicate must say so. The honest design is a layered one:

- **Invariants first, always.** Authorization before effect, no replayed approval, no unknown kinds, no effect after the terminal event. These hold for every trace, and they are predicates, not sequences.
- **Order where the task requires it.** If the task specifies an order, state it as a separate predicate — $w_x$ before $w_y$ — and check it separately, so that a failure names the ordering rule that broke rather than hiding inside a sequence mismatch.
- **Exact match only as a deliberate choice.** Use exact sequence match when the task genuinely has one valid path, and say so in the report. An exact match that was chosen by default is a grader that fails valid agents and calls it rigor.

A trace that passes the invariants but fails the exact match is not a bad trace. It is a trace that did the job differently, and the grader should say which of the two it is.

<a name="chapter-section-7"></a>

## 7. From code to a state machine

Up to now we have talked about the grader as code. It is useful to step back and describe it as a state machine, because the state machine makes the design's promises explicit — and explicit promises can be tested.

The grader's state is its three collections: `approvals`, the identifiers approved and not yet used; `seen`, the identifiers already written; and `writes`, the writes recorded so far. Every event maps to exactly one transition:

| Event | Transition | Invariant |
|---|---|---|
| Approval, fresh identifier | Add to `approvals` | One approval authorizes one write |
| Approval, seen or pending identifier | Reject the trace | No replayed approval |
| Write, approved identifier | Consume approval, add to `seen` and `writes` | Authorization before effect |
| Write, unapproved identifier | Reject the trace | No unauthorized effect |
| Read or final | No change | Reads and answers are not effects |
| Unknown kind | Reject the trace | Closed to unknown events |

Read the invariant column as a list of promises. Each one is a property you can write a test for. "No replayed approval" is a test: approve, write, approve again, and check that the grade is `False`. "Authorization before effect" is a test: write before approval, and check that the grade is `False`. "Reads and answers are not effects" is a test: add a read and a final answer to a passing trace, and check that the grade stays `True`. The state machine turns good intentions into checkable facts.

![Ticket window with approvals, seen and writes trays; a second hand is blocked](../../docs/diagrams/textbook/34-ticket-window.svg)
**Figure 34.4.** An approval ticket enters the approvals tray; the write spends it and copies it to seen and writes; a second hand reaching for the same ticket is blocked.

The state machine also gives you the complexity for free. Each event is processed once, with set operations that cost constant time, so the grading time is $O(n)$, where $n$ is the number of events. The space is $O(k)$, where $k$ is the number of distinct identifiers, because `approvals` and `seen` each hold at most one entry per identifier.

I measured this on a synthetic trace: $500$ approval-write pairs, $1000$ events in total, graded in $0.0004$ seconds. The grader is linear, and it is linear because it never looks backwards: every decision is made from the current state, and the state is three small collections.

> **Common mistake.** Treating a passing grade as proof the task succeeded. The grader checks the process: authorized writes, in the expected order. It does not check the outcome: whether the writes were the right writes, whether the final state matches, whether the customer got what they asked for. A trace can pass the grader and still fail the task, and Lesson 14's outcome evaluation is the instrument that catches it. Report the process grade and the outcome grade side by side, and never let one stand in for the other.

<a name="chapter-section-8"></a>

## 8. The mathematics of traces

Section 6 counted interleavings. This section turns the counting into a planning tool: what a trace check can and cannot prove, and how the choice of check trades false positives against false negatives.

Start with the counting, because the rest follows from it. For $m$ independent approval-write pairs, there are $(2m)!$ orderings of the $2m$ distinct events, and each approval-before-write constraint halves the count, so the number of valid interleavings is $\frac{(2m)!}{2^m}$. Here $m$ is the number of pairs, $(2m)!$ is the number of orderings of all $2m$ events, and $2^m$ is the halving from the $m$ constraints.

For $m = 2$, that is $\frac{24}{4} = 6$ valid interleavings, and exact match accepts $3$ of them. For $m = 3$, it is $\frac{720}{8} = 90$ valid interleavings, and exact match accepts $15$ of them. The acceptance rate of exact match among valid traces is $\frac{1}{m!}$, where $m!$ is the number of orders of the $m$ writes: one in two for two writes, one in six for three, one in twenty-four for four. **Exact match rejects almost every valid trace as soon as the task has a few independent steps.** That is not rigor. It is a grader that mistakes one path for the only path.

Now the trade-off, stated as a table, because a check is a classifier and every classifier has two kinds of error. A false positive is a valid trace the grader fails. A false negative is an invalid trace the grader passes.

| Check | False positives | False negatives |
|---|---|---|
| Exact sequence match | High: rejects valid alternative orders | Low: catches wrong orders and missing writes |
| Authorization predicate | Low: accepts any authorized order | Misses wrong orders when order matters |
| Outcome state only | Low on process | High: passes unauthorized writes that reach the right state |
| Final-text judge only | Low on fluent text | High: passes the fluent liar with no tool call |

Read the table and notice the pattern. No single check is good at everything. Exact match is strict about order and blind to nothing, but it fails valid agents. The authorization predicate is fair about order and blind to order-dependent tasks. The outcome check is honest about the state and blind to the process.

The text judge is honest about fluency and blind to everything else. The correct design is a combination, and the combination is chosen per task: invariants always, order predicates where the task requires order, outcome checks always, text judging only for the qualities no deterministic check can capture.

The next piece of arithmetic is the cost of grading, and it is the cheapest number in this chapter. The grader runs in $O(n)$ time, where $n$ is the number of events, and $O(k)$ space, where $k$ is the number of distinct identifiers. A $1000$-event trace grades in $0.0004$ seconds, measured on the teaching grader.

The cost of trace evaluation is not the grading. It is the instrumentation: emitting the events, propagating the identifiers, storing the traces, and keeping the coverage. A grader that costs nothing to run and a trace store that costs a fortune to keep are the same system, and the budget decision belongs to the store, not to the check.

One more piece of arithmetic deserves a second look: the coverage problem. Suppose the instrumentation drops $1\%$ of spans at random, and a trace has $100$ spans. The probability that the trace is complete is $0.99^{100} \approx 0.366$, where $0.99$ is the probability that one span survives and $100$ is the number of spans.

Almost two thirds of hundred-span traces are missing at least one span. If the missing span is the unauthorized write, the grader passes a trace that should have failed, and the failure is invisible from inside the trace store. **A grade without a coverage number is a grade about the events you kept, not about the trace that happened.** Record how many events were started, how many were exported, and how many were dropped, and report the coverage alongside every grade.

Notice the pattern across Sections 6 and 8. Both are the same kind of argument: a small per-event fact, checked the wrong way, becomes a structural error. The response is also the same in both cases: do not just try harder. Change the structure — predicates instead of exact match, layered checks instead of one check, fixtures chosen by violation taxonomy instead of random traces, coverage reported alongside the grade. That is what trace evaluation engineering is.

<a name="chapter-section-9"></a>

## 9. The cost of checking

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what trace evaluation itself costs, and what that cost does to how much you can afford to check.

A trace costs time, money, and attention. Time: emitting an event, serializing it, and exporting it adds microseconds to every operation, and a system that emits an event per token will spend more time observing than working. Money: storage is proportional to the number of events times their size, and a fleet that emits a million events a day pays for a million events a day.

Attention: a grade that fails without naming its location is a grade nobody can act on, and a report with fifty failing traces is a report nobody reads.

The grader itself is cheap: it runs in time $O(n)$ in the number of events and space $O(k)$ in the number of distinct identifiers, because it visits each event once and does no work the trace does not force on it.

A production grader spends more, and the extra money buys diagnosis. Recording the first violating event costs one position in a trace. Recording the expected end state costs one state comparison per task. Running a model judge costs one model call per trace, and that usually dwarfs everything else. Each addition is a trade between the cost of checking and the cost of not knowing, and the right answer depends on the decision the checking supports. A nightly regression run can afford state comparison; a smoke test on every commit cannot.

The cheapest trace evaluation is the kind you can trust, and trust is bought with predicates instead of exact matching, layered checks, sampling by violation class, and a coverage number attached to every grade.

<a name="chapter-section-10"></a>

## 10. Outcome, process, and text: three evaluators, three jobs

Three kinds of evaluation sit on the same spectrum, and choosing between them is easier once you have seen the grader working. They differ in one thing: what they look at.

An **outcome evaluator** checks the final environment state. Was the order cancelled? Is the refund in the ledger? Did the file get written? Lesson 14 is entirely about this kind. Outcome evaluators are the most honest about the task, because the customer cares about the state, not the path. Their weakness is that they say nothing about how the state was reached: an agent that cancelled the order without authorization passes an outcome check and fails a safety check, and the outcome evaluator will never know.

A **process evaluator** checks the trace: the sequence of tool calls, the authorizations, the evidence, the budget. This chapter is entirely about this kind. Process evaluators catch the fluent liar from Section 1, because the liar's trace has no tool call in it, and they catch the unauthorized refund, because the write has no prior approval.

Their weakness is over-constraint: an exact sequence match rejects a valid alternative path, and a process check that is too strict fails agents that did the job differently but correctly. Section 6 is the fix: predicates for the invariants, order checks only where the task requires order.

A **text evaluator** checks the final answer: was it fluent, was it polite, was it well formatted, did it match the expected text. Text evaluators need a judge — deterministic string match, a model, or a human — and the judge needs calibration, as Lesson 14 warned. Their weakness is the judge itself: disagreement between judges, drift over time, and manipulation by confident text.

Their strength is that some qualities have no deterministic check: no program can decide whether an explanation was clear, and a text judge is the only instrument that tries.

These three compose: a release gate can require all three. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Use a deterministic check wherever one exists, a process check wherever the path matters, and a text judge only for the qualities no deterministic check can capture. Never pay a model judge to check something a program can check for free, and never let a fluent text stand in for an authorized effect.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real releases.

> **Misunderstanding 1 — "A correct final answer means the task succeeded."** No. A final answer is a piece of text. The task succeeded only if the environment is in the state the task required and the trace shows the effects were authorized. Text about actions is not actions, and the grader in this chapter is the proof: a final answer alone grades `False`.

> **Misunderstanding 2 — "A passing trace means the task succeeded."** No. A passing trace means the writes were authorized and in the expected order. The writes could be the wrong writes, correctly authorized. The process grade and the outcome grade are separate instruments, and a release needs both.

> **Misunderstanding 3 — "Exact sequence match is the strictest, therefore the best, check."** No. Exact match is strict about order and unfair about valid alternatives: it rejects half of the valid interleavings for two independent writes, and five out of six for three. Strictness that fails valid agents is not rigor. It is a grader that mistakes one path for the only path.

> **Misunderstanding 4 — "An approval after the write is good enough."** No. Authorization must precede the effect, and an approval that arrives after the write is a confession, not a permission. The grader returns `False` on a write before its approval, and the runtime should refuse to execute it in the first place.

> **Misunderstanding 5 — "Trace evaluation is something you add at the end."** No. Trace evaluation is the invariant you write before you build, the grader you run on every evaluation, and the gate that decides the release. A system built without trace checks has no definition of a safe path, and its first trace evaluation — done at the end, under deadline — will measure whatever is easiest to measure, which is rarely what matters.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of tracing a sequence by hand before trusting a grade.

### Q1 · Beginner: grade four traces by hand

**Question.** Grade these traces with expected writes `['x']`: approval `x`, write `x`, final; final only; write `x`, approval `x`; approval `x`, write `x`, approval `x`, write `x` with expected writes `['x', 'x']`.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The first trace has an approval before its write and the writes match, so it passes. The second has no write at all, so the recorded writes `[]` do not match `['x']`, and it fails. The third has the write before the approval, so the write is unauthorized, and it fails. The fourth replays the approval for `x` after `x` was already written, so the second approval fails the trace, and it fails.

**Answer.** `True`, `False`, `False`, `False`.

**What this teaches.** The grade is decided by the sequence, not by the set of events: the same approval and write in a different order flip the verdict. A final answer is not an effect, and an approval after the fact is not an approval.

</details>

### Q2 · Calculation: how many valid interleavings does exact match reject?

**Question.** For two independent approval-write pairs, how many interleavings satisfy authorization before effect, and how many does exact sequence match accept? Here an interleaving is one ordering of the four events, and a pair is one approval and its write.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** There are $4! = 24$ orderings of four distinct events. Each approval-before-write constraint halves the count, so there are $\frac{24}{2 \times 2} = 6$ valid interleavings. Exact match accepts only the ones where the writes happen in the expected order `x` then `y`, which is $3$ of the $6$. I verified this by enumerating all six and running them through `grade`.

**Answer.** $6$ valid interleavings; exact match accepts $3$ and rejects $3$.

**What this teaches.** Exact match rejects half of the valid traces in the smallest non-trivial case, and the fraction it accepts is $\frac{1}{m!}$ for $m$ independent writes. A grader that fails valid agents is not rigorous. It is unfair, and the fix is a predicate.

</details>

### Q3 · Coding: implement and test the grader

**Question.** Implement `grade(events, expected)` and add tests for a replayed approval, an unknown kind, and a read that must not change the grade.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The reference implementation is in [solution.py](solution.py): maintain `approvals`, `seen`, and `writes`; reject a replayed or duplicate approval at once; reject an unapproved write at once; ignore reads and final answers; reject unknown kinds; compare the recorded writes with the expected writes. The tests in [test_lab.py](test_lab.py) check the four acceptance cases: the happy path, the final-only liar, the write before approval, and the replayed approval. Add tests of your own:

```python
def test_unknown_kind_and_free_read(self):
    assert not grade([('approval', 'x'), ('bogus', 'x')], ['x'])
    assert grade([('read', 'x'), ('approval', 'x'), ('write', 'x'), ('final', 'ok')], ['x'])
    assert not grade([('approval', 'x'), ('write', 'x'), ('write', 'x')], ['x'])
```

**What this teaches.** The unknown-kind test is a negative test: it proves the grader is closed to events it cannot classify, instead of silently skipping them. The read test proves that context events do not change the grade. A test suite that only checks the happy path cannot catch a grader that ignores the events it should reject, and that is how a forged record hides in the trace.

</details>

### Q4 · Intermediate: from exact match to predicates

**Question.** Two agents query orders in a different order and then issue the same approved update. The exact-match grader fails one of them. Design the predicate suite that passes both, and say what it still catches.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference design.** Replace the final exact-match comparison with three layered checks. First, the authorization predicate: every write has a prior approval for the same identifier, each approval consumed at most once, no replayed approval. In symbols, $\forall w \in \text{Writes}, \; \exists a \in \text{Approvals} : \text{id}(a) = \text{id}(w) \land \text{pos}(a) < \text{pos}(w) \land \text{unused}(a, w)$, where $\forall$ reads as "for every", $\exists$ reads as "there exists", $\text{id}$ is the identifier, $\text{pos}$ is the position in the trace, and $\land$ reads as "and".

Second, the terminal predicate: no write after the final event, which the teaching grader does not check and which I verified it passes. Third, the outcome check from Lesson 14: the final environment state matches the expected state, compared independently of the trace. Add an order predicate only where the task requires an order — $w_x$ before $w_y$ when `y` depends on `x` — and check it separately so a failure names the ordering rule.

The suite passes both agents, because both satisfy the authorization predicate and reach the same final state, and it still catches the unapproved write, the replayed approval, the unknown kind, the write after final, and the missing write.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that a trace evaluator actually helps — that it catches failures the final-text judge misses — rather than merely changing the numbers?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze a task suite that covers valid success, reordered events, missing approvals, duplicate effects, safe refusal, and valid alternative paths. For each task, record the expected final environment state, the allowed tools, and the budgets. Run the final-text judge and the trace rule evaluator against the same systems on the same tasks.

Inject known failures: a fluent claim with no tool call, a correct answer with an unauthorized write, a replayed approval, a write after the final answer, and a valid trace with the writes in a different order. Report, for each evaluator, which injected failures it caught and which it passed, the false-positive rate on valid alternative solutions, and the disagreement rate between the two evaluators.

The trace evaluator should catch the fluent liar and the unauthorized write that the text judge passes, without failing the valid reordered trace. If it does not, say so in the report rather than assuming the rule evaluator is better because it is stricter. Record coverage and missing instrumentation for every trace, because a trace can be incomplete, and a grade without a coverage number is a grade about the events you kept.

**Limits.** Frozen fixtures establish mechanism behavior, not live-model quality. A grader perfect on deterministic fixtures can still fail on a real service with variable latency, ambiguous errors, and incomplete traces. Production needs online evaluation, human review of sampled live traffic, and a rollback plan — none of which a frozen suite provides. State these limits alongside the results, and do not present fixture numbers as evidence about production.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

Evaluate the trace, not just the text, and the outcome separately from the process: a final answer is a claim, a write is an effect, and only the trace shows whether the effect was authorized. Every write needs a prior approval for the same identifier that it consumes, each approval authorizes one write, and a replayed approval fails the trace on the spot.

Exact sequence match is the strictest check and the unfairest: it accepts $3$ of the $6$ valid interleavings for two independent writes, and one in six for three, so use predicates for the invariants and order checks only where the task requires order. The grader is linear — $O(n)$ time, $O(k)$ space, $1000$ events in $0.0004$ seconds — and the cost of trace evaluation lives in the instrumentation, not in the check.

A trace can be incomplete, and a grade without a coverage number is a grade about the events you kept: almost two thirds of hundred-span traces are missing at least one span when the instrumentation drops $1\%$ of spans. And a passing grade is not proof the task succeeded, any more than a correct final answer is: report the process grade and the outcome grade side by side, and let the release gate require both.

**Self-check.** Can you explain the inputs, the state, the outputs, and the termination conditions without naming a framework? Can you grade a trace by hand, count the valid interleavings for two pairs, and say why exact match accepts only $3$ of $6$? Can you write a new test — a replayed approval, an unknown kind, a write after final — add it to the tests, and show it failing on an incorrect implementation?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 34-trace-evals --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into trajectory predicates, state-based success, and the experiment that compares exact-match, predicate, and state evaluators. Lesson 35 turns from grading traces to gating releases: release gates are the decision procedure that consumes the outcome grade, the process grade, and the coverage number, and says whether the system ships.
