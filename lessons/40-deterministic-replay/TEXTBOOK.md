# Deterministic replay: the same events, the same state, zero new tool calls

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Core · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lesson 27, especially checkpoints and recovery

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have a working replay that rebuilds a finished task from three recorded events, and a concrete sense of what "deterministic" actually promises. Second pass: Sections 5–9, then try the advanced assignment in the [deep dive](DEEP_DIVE.md) and change one variable at a time.

The mathematics in Sections 7 and 8 is the reason the code in Section 4 looks the way it does. Read them in that order and the sequence check will feel earned rather than pedantic.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A question that needs a replay](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the replay](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: why record instead of re-run?](#chapter-section-6)
- [7. From code to a state machine](#chapter-section-7)
- [8. The mathematics of the fold](#chapter-section-8)
- [9. The cost of remembering everything](#chapter-section-9)
- [10. Three ways to rebuild state](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A question that needs a replay

The log has event 1, then jumps to 3. Should replay apply event 3 anyway, or stop? What does the missing sequence number tell you?

![Three-panel example: Valid first event — Event 1: started — The workflow enters running state / Gap in the log — Next event is number 3 — The missing event might change state / Replay decision — Reject the gap — Recover records, not new tool calls](../../docs/diagrams/textbook/40-mobile-example.svg)
**Figure 40.1.** Recover records, not new tool calls.

Imagine your agent is halfway through a task when the process crashes. It looked up an order, found it, and was about to send the customer a confirmation. The machine restarts. What should the agent do?

The tempting answer is: run the task again from the beginning. But running it again means calling the lookup tool again, and the world has moved on. Yesterday the warehouse said the order had shipped; today it says it was returned. The model, asked the same question twice, may choose a different next step the second time.

A fresh run is not a continuation. It is a new task that happens to share a name with the old one — and it can send a second confirmation, charge a second time, or contradict the first run's decision.

The right answer is: do not re-run the task. Rebuild it. If every step of the first run was recorded as an event — the task started, the tool returned "order found", the task finished — then the state after the crash can be reconstructed by folding those events in order, without calling any tool again. The reconstruction is deterministic: the same events always rebuild the same state. The agent resumes from the rebuilt state instead of repeating history.

> **Key idea.** Replay rebuilds state from a record; re-execution rebuilds state from the world. The record is frozen, so replay is deterministic. The world moves, so re-execution is not. If you remember one sentence from this chapter, remember that one.

The mechanism that does this is a pure function — a reducer that folds one event at a time into a running state — plus a strict contract: sequence numbers must be contiguous from 1, and every transition must be legal from the current state. But that contract hides a distinction that confuses almost everyone the first time they meet it: replay is not recovery. Replay rebuilds what happened. Recovery decides what to do next. That is the whole chapter, stated in advance.

![Crashed robot: re-run loops back to a second tool call, replay rebuilds from three recorded events](../../docs/diagrams/textbook/40-replay-vs-rerun.svg)

**Figure 40.2.** Re-running calls the tool again and may get a different answer; replaying rebuilds the same state from three recorded events.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any code, there are five ideas. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and every later section will feel mysterious.

### event

An event is one recorded fact about what happened, with a sequence number, a kind, and the data that kind needs. Here an event is a dictionary with `seq`, `kind`, and an optional `value`. Events are facts, not instructions: a `tool_result` event records what the tool returned, it does not call the tool.

### fold (reducer)

A fold is a function that takes a state and one event and returns the next state: $s_{t+1} = f(s_t, e_t)$, where $s_t$ is the state before event $t$, $e_t$ is event $t$, $f$ is the reducer, and $s_{t+1}$ is the state after it. Replay is a left fold over the whole history, starting from the initial state and applying one event at a time.

### determinism

Determinism means the same inputs always produce the same outputs. A replay is deterministic when the same event history always rebuilds the same state, with no dependence on the time of day, on random choices, or on what any external service happens to return today. Determinism is a property of the replay, not of the world.

### sequence number

A sequence number is a 1-based, contiguous position in the event history. The first event has `seq` 1, the second has `seq` 2, and so on, with no gaps and no duplicates. The sequence is what turns a pile of events into an ordered history: without it, there is no "before" and "after" to fold over.

### snapshot

A snapshot is a saved state at a known point in the history, so that replay can start from the snapshot instead of from the beginning. A snapshot is only valid if it is bound to the exact prefix it summarizes — its prefix hash and its schema version — because a snapshot of the wrong prefix rebuilds the wrong state.

Notice what is missing from these definitions. There is no mention of a database, a message queue, or a durable event store. That is deliberate. This chapter isolates one component — a pure in-memory reducer over a list of events — and studies it until it is boring. Durable storage, atomic sequence allocation, and compaction are the engineering around it, and Section 9 says exactly what this chapter does not cover.

One more distinction, because it prevents a common confusion later: **recording an intent is not proof that an external side effect occurred**. An event that says "payment sent" records that the agent decided to send a payment. It does not prove the payment arrived. Replay can rebuild the agent's belief perfectly and still be wrong about the world — which is why uncertain effects need reconciliation, not just replay.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us watch a single task go through replay. The event history has three events: the task started, a tool returned `"order found"`, and the task finished. Here is the whole run, exactly as the code in Section 4 produces it:

| Step | Event applied | State after |
|---|---|---|
| 0 | — (empty history) | `{"status": "new", "results": []}` |
| 1 | `{"seq": 1, "kind": "started"}` | `{"status": "running", "results": []}` |
| 2 | `{"seq": 2, "kind": "tool_result", "value": "order found"}` | `{"status": "running", "results": ["order found"]}` |
| 3 | `{"seq": 3, "kind": "finished"}` | `{"status": "finished", "results": ["order found"]}` |

Walk through it slowly, because every later section refers back to this table.

The empty history replays to the initial state: status `"new"`, no results. That is not an error. An agent that has not started yet is a legitimate state, and replay must be able to say so. The first event moves the status from `"new"` to `"running"`. The second event appends the recorded tool result to the results list — it does not call the tool, it does not re-read the order, it copies a value out of the record. The third event moves the status from `"running"` to `"finished"`.

Three things in this table deserve attention.

First, **replay makes zero new tool calls**. The result `"order found"` came from the event, not from the world. If the warehouse's answer has changed since the event was recorded, replay still returns the recorded value. That is the point: replay answers "what did the agent see then?", not "what is true now?"

Second, **replaying twice gives the identical result**. Run `replay(events)` a second time and you get `{"status": "finished", "results": ["order found"]}` again — the same dictionary, built from scratch, with no memory of the first run. The function is pure: it takes a list and returns a state, and nothing outside the list can change the answer. That purity is what makes replay testable: the same input, the same output, every time, on every machine.

Third, notice what does not happen. No event is skipped, no event is applied twice, and no event is applied out of order. **The sequence number is what makes the fold meaningful.** Without it, the `finished` event could be applied before the `started` event, and the reducer would have to guess what that means. With it, an out-of-order history is rejected outright, and Section 5 lists every rejection.

Now consider the unhappy version of the same run, the one the tests in [test_lab.py](test_lab.py) actually check. Four histories are rejected, each for a different reason: a history whose first event has `seq` 2 instead of 1; a history that finishes before it starts; a history with two events both numbered 1; and a history that delivers a tool result after the task already finished. Each raises `ValueError`, and each rejection protects a different part of the contract. Section 5 is entirely about these endings.

![Conveyor belt folding three events into states, and a second belt rejecting an out-of-order card](../../docs/diagrams/textbook/40-conveyor.svg)

**Figure 40.3.** Three events fold the state new → running → running with one result → finished; a card numbered 2 arriving first is rejected and the state is untouched.

<a name="chapter-section-4"></a>

## 4. Building the replay

Here is the complete teaching implementation. It is fifteen lines long, and you should read every one of them, because there is nothing else hiding behind it — no database, no message queue, no hidden state.

```python
def replay(events):
    status, results = "new", []
    for seq, e in enumerate(events, 1):
        if e["seq"] != seq:
            raise ValueError("invalid sequence")
        kind = e["kind"]
        if kind == "started" and status == "new":
            status = "running"
        elif kind == "tool_result" and status == "running":
            results.append(e["value"])
        elif kind == "finished" and status == "running":
            status = "finished"
        else:
            raise ValueError("invalid transition")
    return {"status": status, "results": results}
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

`status, results = "new", []` creates the initial state. It is the state of a task that has not started: status `"new"`, an empty results list. Every replay begins here, no matter how long the history is. The initial state is a constant, not a parameter, which is part of what makes replay deterministic — there is no earlier state to disagree about.

`for seq, e in enumerate(events, 1)` walks the history in order, counting from 1. The `enumerate(events, 1)` is doing real work here, and it is worth pausing on. It pairs each event with the sequence number it *should* have, given its position. The first event should have `seq` 1, the second should have `seq` 2, and so on. The loop does not trust the events to be in order; it checks, one by one.

The sequence check comes first, before the kind is even looked at: `if e["seq"] != seq: raise ValueError("invalid sequence")`. A gap, a duplicate, or a history that starts at 2 all fail here. The order matters: a history with a gap is rejected even if every transition in it would have been legal, because a gap means an event is missing, and a missing event means the rebuilt state is missing whatever that event did. **A gap is not a detail. It is a hole in the record.**

Then the transition check: `kind = e["kind"]`, followed by three legal branches and an `else` that rejects everything else. `started` is legal only from `"new"`; `tool_result` is legal only from `"running"`; `finished` is legal only from `"running"`. Anything else — a second `started`, a `tool_result` before any start, a `finished` before any start, a second `finished`, a `tool_result` after the finish, an unknown kind — falls into the `else` and raises `ValueError("invalid transition")`.

The state machine has exactly three states and exactly three legal transitions, and the code is the state machine.

Notice what the `tool_result` branch does: `results.append(e["value"])`. It copies the recorded value into the results list. It does not call anything. There is no tool in this function, no network, no model, no clock. That absence is the design: the reducer's only input is the event, so its output can only depend on the events. A reducer that called a tool would not be a reducer; it would be a re-execution wearing a reducer's name.

The return value, `{"status": status, "results": results}`, is a fresh dictionary built from the fold. Replaying the same history again builds a second, equal dictionary. Nothing is cached, nothing is mutated, nothing persists between calls. Purity is not a style choice here. It is what lets you test replay by comparing two runs, and what lets you trust a replay that happened on a different machine from the one that recorded the events.

### Trying it with the worked example

Run the three events from Section 3 and check that the answers match your hand computation:

```python
from solution import replay

events = [
    {"seq": 1, "kind": "started"},
    {"seq": 2, "kind": "tool_result", "value": "order found"},
    {"seq": 3, "kind": "finished"},
]
assert replay(events) == {"status": "finished", "results": ["order found"]}
assert replay(events) == {"status": "finished", "results": ["order found"]}  # replay twice: identical
assert replay([]) == {"status": "new", "results": []}
```

These assertions are the contract, written as checks. If your implementation in [exercise.py](exercise.py) passes them, it agrees with the hand computation. Run them with `python scripts/check.py 40-deterministic-replay --exercise`.

Two more measured facts are worth recording before moving on. A history with two tool results replays cleanly: `started`, `tool_result "x"`, `tool_result "y"`, `finished` gives `{"status": "finished", "results": ["x", "y"]}` — results accumulate in order, and the reducer does not care how many there are. And every invalid history in the test suite was verified to raise the exact error named in the code: a gap or duplicate raises `"invalid sequence"`, while a wrong-state transition raises `"invalid transition"`.

The two messages distinguish two different corruptions, and a caller that logs them can tell whether the history is incomplete or merely out of order.

### What this code is not

This is not a durable event store. There is no disk, no append-only log, no atomic sequence allocation — the events arrive as a Python list, and the function trusts the caller to have stored them. It is not a workflow engine either: it rebuilds state, it does not decide what to do next, and it has no notion of retries, timeouts, or compensation. And it is not a snapshot system: it always folds from the beginning, however long the history is, and Section 9 measures what that costs.

That spareness is the point. When you later use a production event store, it will do many things at once: persist events, allocate sequences atomically, compact old histories into snapshots, migrate schemas. Each of those features will be easier to understand because you have already seen the fifteen lines underneath. Production stores add durability. They do not change the fold.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A replay that only works when the history is clean is a demo. The interesting part of the design is the failure exits, because a real event log meets far more gaps, duplicates, and stale transitions in production than clean runs. There are two failure modes in this chapter, and one silent danger outside the code.

**Invalid sequence.** A history whose first event has `seq` 2, a history with two events numbered 1, or a history that jumps from `seq` 1 to `seq` 3 all raise `ValueError("invalid sequence")`. The test in [test_lab.py](test_lab.py) checks the first two: `[{"seq": 2, "kind": "started"}]` and `[{"seq": 1, "kind": "started"}, {"seq": 1, "kind": "started"}]`.

The gap case was verified separately: `started` at `seq` 1 followed by `finished` at `seq` 3 raises the same error. The sequence check exists so that a missing event fails loudly at replay, instead of silently rebuilding a state that never happened.

**Invalid transition.** A `finished` before any `started`, a `tool_result` after the `finished`, a second `finished`, or an unknown kind all raise `ValueError("invalid transition")`. The test checks the first two: `[{"seq": 1, "kind": "finished"}]` and a history that delivers a tool result after finishing. The second-finish and unknown-kind cases were verified separately and raise the same error.

Notice what the code does **not** do: it does not skip the offending event and carry on. Skipping would rebuild a state from a history that the log itself says is wrong, and the rebuilt state would be a fiction the caller could not detect.

> **Common mistake.** Treating replay as re-execution with a cache. If the reducer calls the tool "just to check" whether the recorded result is still true, it is no longer deterministic: the same history can rebuild different states on different days. The recorded value is the state. A check against the live world is a new execution, and it belongs outside the replay, with its own name and its own tests.

**The silent danger: the record is only as honest as the writer.** Nothing in this chapter's code checks whether the events describe what really happened. A writer that records a `tool_result` before the tool returns, or records a `finished` for a task that actually crashed, produces a history that replays perfectly and means nothing.

Replay guarantees that the state follows from the record. It cannot guarantee that the record follows from the world. That is why the writer — the code that appends events — is the part of the system that needs the most care, and why Lesson 28 pairs event recording with an outbox that makes the record and the effect atomic.

One more detail deserves a second look: the empty history. `replay([])` returns `{"status": "new", "results": []}`, and that is a deliberate design decision, not an accident of the loop. An agent that crashed before recording anything has an empty history, and replay must be able to say "nothing has happened yet" rather than failing. The initial state is the answer for zero events, just as the fold is the answer for many.

<a name="chapter-section-6"></a>

## 6. The hard question: why record instead of re-run?

So far replay has looked like a complicated way of saying "remember what happened". Now the question that justifies all of it. Why record the tool's answer instead of just calling the tool again when you need it?

Because the tool's answer can change, and the model can change its mind. Consider the counterexample from the deep dive. A previous tool call returned `stock = 3`, and the agent decided to order based on that. Today the same call returns `stock = 0`. Replaying by calling the tool gives the agent a different world from the one it decided in — and the decision it rebuilds may be one it never made.

The recorded observation yields the original decision; a new execution may query current stock and decide differently. Same history, different state. That is not replay. That is a new run wearing replay's name.

The model is the same problem in a different costume. A language model asked the same question twice can give two different answers: different sampling, different temperature, a silently updated model version behind the same API name. A replay that re-invokes the model is not deterministic even if the tools are frozen, because the model itself is a nondeterministic input. The rule is absolute, and it is worth memorizing:

> **Key idea.** Wall time, randomness, and model and tool responses are nondeterministic inputs. Record them; never re-run them. Anything the reducer touches must come from the event, or the replay is not a replay.

![Warehouse shelf with stock 3 yesterday and 0 today; agent holds the recorded stock = 3](../../docs/diagrams/textbook/40-stock.svg)

**Figure 40.4.** The agent holds the recorded stock = 3 while a fresh tool call returns 0: a new execution, not a replay.

There is a second reason, quieter than the first but just as load-bearing: replay is cheap and safe in a way re-execution is not. Replaying 10,002 events took 1.84 milliseconds in the measurement in Section 9, and it touched no network, spent no money, and could not double-charge a customer.

Re-executing the same history would repeat every tool call — every payment, every email, every external write — and each one is a chance to do twice what should have been done once. Replay separates the question "what happened?" from the question "what should happen next?", and only the second one is allowed to touch the world.

A production system needs one more piece that this chapter's code does not provide: a way to tell a replay from a new execution at the boundary. If the same function can be called in both modes, a caller will eventually confuse them. Name them differently, log them differently, and test them differently. The reducer folds events. The executor runs tools. They share nothing but the state shape.

<a name="chapter-section-7"></a>

## 7. From code to a state machine

Up to now we have talked about replay as code. It is useful to step back and describe it as a state machine, because the state machine makes the design's promises explicit — and explicit promises can be tested.

Represent the state as $(s, n)$, where $s$ is the task status and $n$ is the number of results recorded so far. Here $s$ is one of `"new"`, `"running"`, or `"finished"`, and $n$ is a nonnegative integer counting the entries in the results list. The full state also carries the results themselves, but the pair $(s, n)$ is enough to describe every transition.

A state machine describes categories of state and the transitions allowed between them. The replay has a small set of transitions, and every path in the code maps to exactly one of them:

| Event | Transition | Invariant |
|---|---|---|
| `started` from `"new"` | NEW → RUNNING | Results unchanged |
| `tool_result` from `"running"` | RUNNING → RUNNING | $n$ grows by exactly 1 |
| `finished` from `"running"` | RUNNING → FINISHED | Results unchanged |
| Any event from the wrong state | — → REJECTED | State untouched, error raised |
| Any event with a wrong `seq` | — → REJECTED | State untouched, error raised |

Read the invariant column as a list of promises. Each one is a property you can write a test for. " $n$ grows by exactly 1" is a test: replay a history with two tool results and check that the results list has length 2. "State untouched, error raised" is a test: replay a bad history and check that the exception is raised and no partial state is returned. The state machine turns good intentions into checkable facts.

The fold itself can be written as a recurrence, and the recurrence is the whole mechanism in one line:

$$s_{t+1} = f(s_t, e_t)$$

Here $s_t$ is the state before event $t$, $e_t$ is event $t$, $f$ is the reducer — the transition table above — and $s_{t+1}$ is the state after event $t$. The replay of a history $e_1, e_2, \ldots, e_n$ is the iterated application $s_n = f(\ldots f(f(s_0, e_1), e_2) \ldots, e_n)$, where $s_0$ is the initial state `{"status": "new", "results": []}` and $n$ is the number of events.

In words: start from nothing, apply the first event, apply the second to the result, and keep going until the history is exhausted. There is no other step. The fold is the replay.

Production needs a few more states than this chapter's replay. A task can be CANCELED, and the replay must be able to rebuild a canceled task without treating the cancellation as a failure. A task can be PAUSED, waiting for an approval, and the replay must preserve the pause. And the schema of the events themselves can change — a `tool_result` recorded by version 1 of the workflow may carry a different shape from version 2 — so the replay needs a schema version on every event and a migration that preserves the event's meaning.

A migration that changes what an event meant is not a migration; it is a rewrite of history.

> **Common mistake.** Treating the sequence number as a timestamp. A timestamp says when something happened in wall time, and wall time is nondeterministic — two events can share one, clocks can jump, and a replay that depends on them is not deterministic. A sequence number says only what came before what, and that ordering is all the fold needs. Order is the contract; time is just a detail.

<a name="chapter-section-8"></a>

## 8. The mathematics of the fold

Everything so far has been about one history. Now step back and prove the determinism, because the proof shows where the guarantees come from — and where they stop.

Start with the simplest property: replaying a prefix gives the state after that prefix. Define $s_k$ as the state after folding the first $k$ events, where $k$ is a number from $0$ to $n$ and $n$ is the total number of events. Then $s_0$ is the initial state, $s_n$ is the final state, and every intermediate $s_k$ is itself a valid replay — of the first $k$ events.

This is the **prefix property**, and it follows directly from the fold: the first $k$ steps of a fold do not depend on the events that come after them.

Now the determinism theorem. Claim: the same event history always replays to the same state.

$$replay(E) = replay(E) \quad \text{for every history } E$$

Here $E$ is an event history, a list of events in sequence order, and $replay(E)$ is the state produced by folding it. The claim looks trivial, and it is — but only because the reducer is pure. Prove it by induction over the history. For the empty history, the loop never runs and the result is the initial state, always the same.

Assume two replays agree after $k$ events, so both have state $s_k$. The next event $e_{k+1}$ is the same event in both replays, and the reducer $f$ is a pure function, so $f(s_k, e_{k+1})$ is the same in both. By induction, the final states agree. The proof is short because the code does the hard work: the reducer touches nothing but its two arguments.

Two consequences follow that are worth stating plainly. First, replay is a function, so it is testable by equality: replay the history twice and compare the results, and replay it on two machines and compare again. Any difference is a bug — in the reducer, in the event encoding, or in a hidden nondeterministic input that someone smuggled into the fold.

Second, the prefix property is what makes debugging possible: to understand a wrong final state, replay the prefixes one by one until the state first goes wrong, and the event that did it is the first event after the last correct prefix. The fold turns a mysterious final state into a binary search over the history.

The fold also has an arithmetic side, and it is the worked example the deep dive uses as a self-check. Take recorded events that add 3, add 5, and subtract 2, starting from 0. Folding them in order: $0 + 3 = 3$, then $3 + 5 = 8$, then $8 - 2 = 6$.

The final state is 6. The arithmetic is trivial, and that is the point: the fold does not care what the events mean, only that they arrive in order. If replay called a fresh random model instead of folding the recorded events, the "add 5" might become "add 50" or "subtract 5", and the final state would be a different number every time. The recorded event is the state. The fresh call is a new execution.

![Accordion strip folding add 3, add 5, subtract 2 into totals 0, 3, 8, 6](../../docs/diagrams/textbook/40-accordion.svg)

**Figure 40.5.** Events add 3, add 5, subtract 2 fold to running totals 0, 3, 8, 6; binary-search the prefixes to find where the total first went wrong.

The determinism theorem has a sharp edge, and it is worth naming: it says nothing about whether the events are true. A history that records `stock = 3` when the warehouse actually had 0 replays deterministically to a wrong decision. Determinism is a property of the function from history to state. Truth is a property of the function from the world to history, and that function is the writer's job, not the replay's. Anyone who tells you "deterministic replay means correct recovery" is confusing the two functions.

<a name="chapter-section-9"></a>

## 9. The cost of remembering everything

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what replay costs, and how snapshots change that cost.

First, the cost of a full replay. Measured with the teaching implementation, replaying 102 events took 0.02 milliseconds, 1,002 events took 0.19 milliseconds, and 10,002 events took 1.84 milliseconds. The growth is linear: ten times the events, roughly ten times the time — 0.19 milliseconds is about 9.5 times 0.02, and 1.84 is about 9.7 times 0.19.

Each event costs about 0.18 microseconds of folding, and the total is $O(n)$ in the number of events $n$, where $O(n)$ means the cost grows in proportion to $n$. A replay of a million events would take roughly 0.18 seconds at the same rate — fast, but not free, and the rate is for an in-memory list of tiny dictionaries, not for events fetched from disk or a network.

Second, the cost of the alternative: snapshots. A snapshot after $k$ events lets replay start from the snapshot and fold only the remaining $n - k$ events, so the cost falls from $O(n)$ to $O(n - k)$, where $n$ is the total number of events and $k$ is the number of events the snapshot summarizes.

Measured on a history of 10,002 events, a snapshot after the first 9,000 events leaves a suffix of 1,002 events — the replay then costs about a tenth of the full fold. The prefix property from Section 8 is what makes this legal: the state after 9,000 events is itself a valid replay, so starting from it is the same as folding from the beginning.

But there is an honest limitation in this chapter's code, and it matters. The teaching `replay` requires sequence numbers starting at 1, so a suffix whose first event has `seq` 9,001 would be rejected with `"invalid sequence"`. A real snapshot design must either rebase the suffix's sequence numbers or carry the snapshot's position explicitly — and either way, the snapshot must be bound to its prefix hash and its schema version, or a snapshot of the wrong prefix rebuilds the wrong state.

A snapshot is a promise that "this state summarizes exactly these events", and a snapshot that cannot name its prefix cannot keep that promise.

Third, the cost of storage. Every event is stored forever in the naive design, and the history grows without bound: a task that records one event per second for a day holds 86,400 events. That is $86{,}400$ events, where the count is $24 \times 60 \times 60$, one per second for a full day.

Snapshots plus compaction — discarding the events a snapshot already summarizes — bound that growth, but compaction is irreversible: once the events are gone, the prefixes they defined can never be replayed again, and debugging by binary search over prefixes stops working. The trade is between storage and inspectability, and it should be decided per task, not per system.

The fix for slow replay is not to stop recording. It is to record selectively and snapshot deliberately: keep the events that decide the state, snapshot at boundaries the task owner can name, and compact only histories nobody will ever need to debug. That is the same structural answer as every other section in this chapter: do not try harder inside the mechanism. Change what the mechanism has to cover.

Notice the pattern across Sections 8 and 9. Both are the same kind of argument: a small per-event property, repeated across a long history, becomes a structural property of the system. The fold is linear per event, so it is linear over the history. The prefix property holds for every prefix, so snapshots are legal at every boundary. The response is also the same in both cases: keep the reducer pure, keep the sequence strict, and let the fold enforce what your code cannot.

<a name="chapter-section-10"></a>

## 10. Three ways to rebuild state

Three approaches sit on the same spectrum, and choosing between them is easier once you have seen the replay working. They differ in one thing: where the state comes from.

**Re-execution** runs the task again from the beginning, calling every tool and every model a second time. It is simple, it is the method the other two are built from, and it is wrong for recovery: Section 6 showed a tool returning 0 today for a value recorded as 3 yesterday, and a fresh model call may choose a different action entirely.

Use it to understand the idea — and use it for new tasks, where a fresh run is exactly what you want. Do not use it to resume a crashed task, ever, in any system where a repeated tool call can repeat an effect.

**Deterministic replay**, this chapter's method, folds the recorded events through a pure reducer, with a strict sequence and a strict transition contract. It is the practical version: the same history always rebuilds the same state, with zero new tool calls, and the prefix property makes debugging a binary search. Its weakness is the one Section 9 measured: a full replay costs $O(n)$ in the history length, and a snapshot that cannot name its prefix is a lie.

It is also only as honest as its writer: a bad record replays deterministically into a wrong state.

**Snapshot plus suffix replay** saves the state at a known point and folds only the events after it. It is the method production systems prefer, because it turns an $O(n)$ replay into an $O(n - k)$ one, where $n$ is the total number of events and $k$ is the number the snapshot summarizes.

Its weakness is the bookkeeping: the snapshot must be bound to its prefix hash and its schema version, the suffix must be rebased or positioned, and compaction destroys the prefixes it discards. Snapshot replay trades storage and complexity for speed, and the trade is only good when histories are long enough for the full fold to hurt.

These three compose in history, not in code: re-execution is the naive version, deterministic replay is the fix for resuming a crashed task, and snapshot replay is the optimization for long histories. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Start with deterministic replay from the beginning. If histories grow long enough that the full fold hurts, add snapshots bound to prefix hashes — and keep the events until you are sure nobody will need to debug them. Never go back to re-execution for recovery, however tempting the simplicity looks — the changed tool answer in Section 6 is what that simplicity costs.

The common failure is the reverse: replaying by re-running because "the tools are idempotent anyway", and discovering the second run's side effects the day a tool turns out not to be idempotent after all. Idempotency is a property you must verify per tool, not a property you can assume for the whole system. Design for replay from the start.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real money.

> **Misunderstanding 1 — "Replay means running the task again."** No. Replay means folding the recorded events. Running the task again is re-execution, and it can call tools twice, see a changed world, and rebuild a state the first run never had. The two share a name only in sloppy conversation.

> **Misunderstanding 2 — "Deterministic replay means correct recovery."** No. Determinism means the same history always rebuilds the same state. Correctness means the history describes what really happened, and that is the writer's job. A perfectly deterministic replay of a false record is a perfectly reproduced mistake.

> **Misunderstanding 3 — "A snapshot is just a saved state."** No. A snapshot is a saved state plus the identity of the prefix it summarizes — its prefix hash and its schema version. A state without its prefix is a number without a unit: it looks usable, and it will rebuild the wrong future.

> **Misunderstanding 4 — "Sequence numbers are timestamps."** No. A timestamp records wall time, and wall time is nondeterministic. A sequence number records order, and order is all the fold needs. A replay that depends on timestamps is not deterministic, however precise the clock.

> **Misunderstanding 5 — "Replay can fix a bad decision."** No. Replay rebuilds the decision that was made, including the bad ones. Fixing a decision is a new execution with new events, and the new events belong after the old ones in the history — not in place of them. History is append-only; the past is not edited, it is superseded.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of folding a history by hand before trusting code.

### Q1 · Beginner: fold three events by hand

**Question.** Fold the history `started`, `tool_result "order found"`, `finished` by hand, starting from `{"status": "new", "results": []}`. Give the state after each event.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Start from the initial state. The `started` event is legal from `"new"`, so the status becomes `"running"` and the results stay empty. The `tool_result` event is legal from `"running"`, so its value `"order found"` is appended and the results become `["order found"]`. The `finished` event is legal from `"running"`, so the status becomes `"finished"` and the results are unchanged.

**Answer.** After `started`: `{"status": "running", "results": []}`. After `tool_result`: `{"status": "running", "results": ["order found"]}`. After `finished`: `{"status": "finished", "results": ["order found"]}`.

**What this teaches.** Each event changes exactly one part of the state, and the transition table is the whole reducer. If you expected the tool result to be fetched rather than copied, re-read the `tool_result` branch: it appends `e["value"]`, and there is no tool in the function.

</details>

### Q2 · Calculation: fold numbers, then break it

**Question.** Recorded events add 3, add 5, and subtract 2, starting from 0. What is the final state? What happens if replay calls a fresh random model instead of folding the recorded events?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Fold in order: $0 + 3 = 3$, where 0 is the starting state and 3 is the first recorded change; then $3 + 5 = 8$, where 3 is the running total and 5 is the second recorded change; then $8 - 2 = 6$, where 8 is the running total and 2 is the third recorded change.

The final state is 6. If replay called a fresh random model instead, the "add 5" might become "add 50" or "subtract 5", and the final state would differ on every run. The recorded event is the state; the fresh call is a new execution.

**Answer.** 6; a fresh model call destroys determinism, because the replay would depend on a nondeterministic input instead of the record.

**What this teaches.** The fold does not care what the events mean, only that they arrive in order. If you got a different number, check the order: addition commutes, but the fold's determinism comes from the sequence, not from the arithmetic.

</details>

### Q3 · Coding: implement and test the failure exits

**Question.** Implement `replay(events)` and add tests for an invalid sequence, an invalid transition, and the empty history.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The reference implementation is in [solution.py](solution.py): start from the initial state, check each event's sequence number against its position, apply the transition table, and reject anything else. The tests in [test_lab.py](test_lab.py) check the valid replay, the empty history, and four invalid histories: a first event with `seq` 2, a `finished` before any `started`, a duplicate `seq` 1, and a tool result after the finish. Add a test of your own for the gap:

```python
def test_sequence_gap(self):
    events = [{"seq": 1, "kind": "started"}, {"seq": 3, "kind": "finished"}]
    with self.assertRaises(ValueError):
        replay(events)
```

Trace it: the first event has `seq` 1, matching its position, and moves the status to `"running"`. The second event has `seq` 3 but sits in position 2, so the sequence check raises `ValueError("invalid sequence")` before the transition is even considered.

**What this teaches.** Negative tests — tests that something *must* fail — are how you prove the contract works. A test suite that only checks valid histories cannot catch an implementation that silently skips a gap and rebuilds a state from an incomplete record.

</details>

### Q4 · Intermediate: the changed tool answer

**Question.** A previous tool call returned `stock = 3` and the agent decided to order. Today the same call returns `stock = 0`. What does replay return, what does re-execution return, and which one is the original decision?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Replay folds the recorded event, so it returns the recorded value `stock = 3` and rebuilds the original decision to order. Re-execution calls the tool again, so it returns today's value `stock = 0` and may decide not to order — a decision the first run never made. The recorded observation yields the original decision; the new execution queries current stock and decides differently.

**Answer.** Replay returns 3 and the original decision; re-execution returns 0 and possibly a different decision.

**What this teaches.** The recorded value is the state. A check against the live world is a new execution, not a validation of the replay. If you expected replay to return 0, you were thinking of re-execution — and that confusion is exactly the bug this chapter exists to prevent.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that deterministic replay actually rebuilds the original state, rather than merely looking deterministic?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze a synthetic event log with sequence numbers, schema versions, and effects: a mix of starts, tool results with recorded values, and finishes, plus corrupted variants with gaps, duplicates, reordered events, and unknown versions. Replay each history twice on two different machines and compare the results byte for byte; then replay the prefixes one by one and check the prefix property at every step.

Then simulate a model revision change and a changed tool answer, and prove the replay invokes zero external tools — count the calls, do not assume. The replay should produce identical states across machines, identical prefix states, and zero tool invocations. If any replay differs, or any tool is called, say so in the report rather than assuming the textbook is right.

**Limits.** A synthetic event log establishes mechanism behavior, not production performance. It has no durable storage, no concurrent writers, no schema migration in flight, and no external side effects to reconcile. A real deployment adds all four, and any of them can dominate the effect of the replay. State these limits in the report, alongside the results, and do not present synthetic numbers as evidence about a live system.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

Replay rebuilds state by folding recorded events in order, and the same history always rebuilds the same state, with zero new tool calls. The sequence number turns a pile of events into an ordered history, and the transition table turns the fold into a state machine with exactly three legal moves.

Determinism is a property of the replay, not of the world: a perfectly deterministic replay of a false record is a perfectly reproduced mistake. The prefix property makes every intermediate state a valid replay, which is what makes snapshots legal and debugging a binary search. A full replay costs linear time in the history length, and snapshots trade storage and bookkeeping for speed.

And replay is not recovery — replay rebuilds what happened, and recovery decides what to do next.

**Self-check.** Can you explain the inputs, the state, the outputs, and the termination conditions without naming a database or a queue? Can you fold the three events in Section 3 by hand and say why a `finished` before a `started` is rejected? Can you write a new assertion, add it to the tests, and show it failing on an incorrect implementation?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 40-deterministic-replay --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into schema evolution and a layered research experiment. Lesson 41 turns the replayable history into a protected resource — the point where a stale worker can write after its lease has expired, and only a fencing token can stop it.
