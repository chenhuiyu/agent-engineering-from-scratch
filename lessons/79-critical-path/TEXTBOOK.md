# The critical path: what actually sets the finish time

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Core · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lessons 01–02, especially Python data structures; Lesson 07 (workflows and planning) helps but is not required

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have computed a finish time by hand and in code, and you will know exactly which line of the code detects a cycle. Second pass: Sections 5–9, then change one variable at a time — a duration, a dependency, the number of workers — and watch the finish time move or stay put.

The mathematics in Section 8 is the reason the code in Section 4 looks the way it does. Read them in that order and the recurrence will feel earned rather than imposed.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. The renovation that could not be hurried](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the computation](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: where does parallelism actually help?](#chapter-section-6)
- [7. From code to a longest path](#chapter-section-7)
- [8. The mathematics of slack](#chapter-section-8)
- [9. The cost of remembering the order](#chapter-section-9)
- [10. Critical path, list scheduling, serial, PERT](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. The renovation that could not be hurried

Two parallel pipelines take 9 and 6 seconds. Will speeding up the shorter one deliver the report sooner?

![Three-panel example: Two parallel chains — A: 4 + 5 s; B: 6 s — The report waits for both chains. / Speed up the shorter chain — B falls to 3 s — A still holds the finish time at 9 s. / Speed up the longer chain — A falls to 7 s — The finish time drops to 7 s.](../../docs/diagrams/textbook/79-mobile-example.svg)
**Figure 79.1.** The finish time drops to 7 s.

Imagine you are renovating a kitchen. There are four jobs: demolish the old cabinets, which takes 2 days; order the new cabinets, which takes 4 days; install the plumbing, which takes 3 days; and fit the new cabinets, which takes 3 days. The fitting cannot start until both the demolition and the ordering are done. The total work is $2 + 4 + 3 + 3 = 12$ days. How long does the renovation take?

The tempting answer is 12 days, or 12 divided by the number of workers. Both are wrong. The demolition, the ordering, and the plumbing can run in parallel, so the fitting starts as soon as the slowest of its prerequisites finishes — the ordering, at day 4 — and the whole job finishes at day $4 + 3 = 7$. The renovation takes 7 days, not 12, because the finish time is set by the longest chain of dependencies, not by the total amount of work.

That chain has a name: the critical path. It is the sequence of tasks that determines the finish time, and it is the only place where speeding up a task speeds up the project. Shorten the ordering by a day and the project finishes a day earlier. Shorten the demolition by a day and nothing changes, because the demolition was never the bottleneck. Every project has a critical path, and most arguments about deadlines are arguments about which path it is.

> **Key idea.** The finish time is set by the longest chain of dependencies, not by the total amount of work. Speed up a task on the critical path and the project finishes earlier; speed up any other task and nothing changes. If you remember one sentence from this chapter, remember that one.

The same idea shows up wherever an agent plans. An agent that researches, writes, and reviews in sequence finishes when the longest chain finishes, not when the total work is done. A plan with three parallel tool calls finishes when the slowest call returns. Whenever work can overlap, the finish time is a longest path, and this chapter studies that path on graphs so small that every number can be checked by hand.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any formula, there are five ideas. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and the recurrence will look like a magic line.

### task

A task is one unit of work with a known duration, written $d(v)$ for task $v$. Here $d$ stands for duration, $v$ is the task, and $d(v)$ is a number of time units — days, hours, minutes — that the task takes when it runs. Durations are nonnegative and finite, and they are the only numbers the search trusts.

### dependency

A dependency says one task must finish before another starts. Here the dependencies of task $v$ are its predecessors: the tasks that must complete before $v$ can begin. The lab writes them as a dictionary mapping each task to a list of its predecessors, so `{"c": ["a", "b"]}` means c waits for both a and b. A task with no predecessors can start immediately.

### DAG

A DAG is a directed acyclic graph: a set of tasks joined by dependency edges, with no cycles. Here "acyclic" means no task can depend on itself, directly or through a chain — a depends on b, b depends on a is a cycle, and a cycle means the work can never start. The code refuses cyclic graphs, and Section 5 shows how.

### earliest finish

The earliest finish of task $v$, written $EF(v)$, is the earliest time $v$ can complete: its duration plus the latest earliest finish among its predecessors, or just its duration when it has none. In symbols, $EF(v) = d(v) + \max_{p} EF(p)$, where $p$ ranges over the predecessors of $v$, and the maximum is 0 when there are no predecessors. Here $EF$ stands for the earliest finish, $d(v)$ is the task's own duration, and the maximum is the waiting: $v$ cannot finish until its slowest prerequisite has finished.

### critical path

The critical path is the longest chain of dependencies, measured by total duration, from a task with no predecessors to a task with no successors. Here "longest" means the largest sum of durations, and the length of that chain is the makespan: the earliest time the whole project can finish. A task on the critical path has zero slack — any delay delays the project — and a task off it has slack to spare.

Notice what is missing from these definitions. There is no mention of workers, calendars, or deadlines. That is deliberate. The earliest finish is a bound, not a schedule: it assumes unlimited workers and says how early the project *could* finish, not how it *will* finish with the workers you actually have. The definitions work for any project, and the lab uses three tasks so that nothing distracts from the numbers.

One more distinction, because it prevents a common confusion later: the earliest finish is about **time**, not about **order**. A topological order says which tasks come before which; the earliest finish says when each task can complete. Two tasks can be unordered — neither depends on the other — and still have different earliest finishes, because their durations differ. Order is a constraint. Time is a computation.

![Dependency graph: c waits for a and b](../../docs/diagrams/textbook/79-dag-chain.svg)
**Figure 79.2.** The lab project as a dependency graph: c waits for both a and b, and the purple chain order → fit is the critical path, finishing on day 7.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us trace the lab project by hand. The durations are a takes 2, b takes 4, c takes 3, and the dependencies are `{"c": ["a", "b"]}`: c waits for both a and b. The total work is $2 + 4 + 3 = 9$ time units. The question is when the project can finish.

Walk through the computation slowly, because every later section refers back to this trace.

First, find a topological order: an ordering of the tasks where every task comes after its predecessors. One valid order is a, b, c. Another is b, a, c. Either works, because a and b do not depend on each other. The code uses Python's `TopologicalSorter`, which returns one valid order; the exact order it picks does not change the answers.

Then compute the earliest finish for each task in that order, using the recurrence from Section 2. Task a has no predecessors, so $EF(a) = d(a) + 0 = 2 + 0 = 2$. Task b has no predecessors either, so $EF(b) = d(b) + 0 = 4 + 0 = 4$. Task c waits for both: $EF(c) = d(c) + \max(EF(a), EF(b)) = 3 + \max(2, 4) = 3 + 4 = 7$. The function returns `{"a": 2, "b": 4, "c": 7}`.

| Task | Duration | Predecessors | $EF$ computation | $EF$ |
|---|---|---|---|---|
| a | 2 | none | $2 + 0$ | 2 |
| b | 4 | none | $4 + 0$ | 4 |
| c | 3 | a, b | $3 + \max(2, 4)$ | 7 |

The makespan — the earliest time the whole project can finish — is the largest earliest finish, which is 7. The critical path is b, then c: $4 + 3 = 7$, the longest chain. Task a has slack: it finishes at time 2, but c does not need it until time 4, so a could slip by 2 time units without delaying anything.

Task b has no slack: it finishes at time 4, and c starts at time 4. Task c has no slack either: it is the last task, and its finish is the project's finish.

Three things in this table deserve attention.

First, **the maximum is the whole idea**. Task c waits for the *slowest* predecessor, not the fastest, not the average. If the recurrence used the minimum, c would start at time 2 and the answer would be 5 — a fiction, because b is still running at time 2. If it used the sum, c would start at time 6 and the answer would be 9 — the serial answer, which ignores the parallelism.

The maximum is what makes the computation a bound on parallel execution rather than a sum of work.

Second, **the makespan is 7, not 9**. The total work is 9, but two time units of it overlap: a runs while b runs, and a finishes two units before b does. That overlap is free time, bought by parallelism. A plan that serializes everything pays the full 9. A plan that parallelizes where it can pays 7. The difference is the value of knowing the dependencies.

Third, **the slack is visible in the table, even though the code does not compute it**. Task a finishes at 2 and is needed at 4: the gap of 2 is its slack. The code returns only earliest finishes, and slack is derived from them by hand in Section 8. That separation is deliberate: the code computes the bound, and the analysis derives the consequences. Do not confuse the two, or you will think the code knows more than it does.

![Timeline: slack and the critical path](../../docs/diagrams/textbook/79-timeline-slack.svg)
**Figure 79.3.** The same project on a timeline: a finishes at day 2 with slack 2, while b then c form the critical path of length 7.

<a name="chapter-section-4"></a>

## 4. Building the computation

Here is the complete computation. It is nine lines long, and you should read every one of them, because there is nothing else hiding behind it — no scheduler, no worker pool, no hidden state.

```python
def critical_path(durations, deps):
    from graphlib import TopologicalSorter, CycleError
    import math
    if set(deps) - set(durations) or any(p not in durations for ps in deps.values() for p in ps) or any(not math.isfinite(d) or d < 0 for d in durations.values()):
        raise ValueError("invalid DAG")
    try:
        order = list(TopologicalSorter({v: deps.get(v, ()) for v in durations}).static_order())
    except CycleError as e:
        raise ValueError("cycle") from e
    done = {}
    for v in order:
        done[v] = durations[v] + max((done[p] for p in deps.get(v, ())), default=0)
    return done
```

This is the reference implementation in [solution.py](solution.py), reformatted for reading — the logic is identical — and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

The guard clause comes first, before any computation happens. It checks three things in one condition. First, `set(deps) - set(durations)` rejects dependencies keyed by tasks that have no duration: a dependency on a task the project does not know about. Second, `any(p not in durations for ps in deps.values() for p in ps)` rejects predecessors that have no duration: a task waiting for something undefined.

Third, `any(not math.isfinite(d) or d < 0 for d in durations.values())` rejects negative or non-finite durations: a task that takes negative time would break the recurrence, and an infinite duration would poison every maximum after it. All three failures raise `ValueError("invalid DAG")` before a number is ever returned.

The topological sort comes next: `TopologicalSorter({v: deps.get(v, ()) for v in durations}).static_order()`. The dictionary passed in maps every task to its predecessors, with an empty tuple for tasks with no entry in `deps`. The sorter returns an order where every task comes after its predecessors — or raises `CycleError` if no such order exists, which happens exactly when the graph has a cycle.

The code catches that error and re-raises it as `ValueError("cycle")`, so callers see one error type for bad input. The `from e` keeps the original error attached, so the cause is not hidden.

The recurrence is the last block. `done = {}` will hold the earliest finish for each task. For each task `v` in topological order, `done[v] = durations[v] + max((done[p] for p in deps.get(v, ())), default=0)`. Read it as the definition from Section 2: the task's own duration plus the largest earliest finish among its predecessors, or 0 when there are none.

The `default=0` handles the no-predecessor case, so the maximum of an empty sequence is 0 rather than an error. Topological order is what makes this correct: when `v` is processed, all of its predecessors have already been processed, so `done[p]` exists for every `p`. Without the sort, the recurrence would read unfinished values.

The function returns `done`, the map from every task to its earliest finish. It does not return the makespan, the critical path, or the slack. Those are derived from the map, and Section 8 derives them. The function also does not return a schedule: it says when each task *can* finish, not when it *will* run with finite workers. That distinction is the subject of Section 5.

### Trying it with the lab project

Run the lab project through the function and check that the answers match your hand trace:

```python
assert critical_path({"a": 2, "b": 4, "c": 3}, {"c": ["a", "b"]}) == {"a": 2, "b": 4, "c": 7}
assert critical_path({"a": 2, "b": 3, "c": 4}, {"b": ["a"], "c": ["b"]}) == {"a": 2, "b": 5, "c": 9}
assert critical_path({"a": 2, "b": 3, "c": 4}, {}) == {"a": 2, "b": 3, "c": 4}
assert critical_path({"a": 5}, {}) == {"a": 5}
assert critical_path({}, {}) == {}
```

The second assertion is the serial chain: each task waits for the previous one, so the finishes accumulate, $2$, then $2 + 3 = 5$, then $5 + 4 = 9$. The third assertion is the fully parallel case: no dependencies at all, so each task finishes at its own duration, and the makespan is the largest, 4.

The fourth and fifth check the edges: one task finishes at its own duration, and an empty project returns an empty map, not an error. Run them with `python scripts/check.py 79-critical-path --exercise` after implementing [exercise.py](exercise.py).

### What this code is not

This is not a scheduler. It assigns no workers, reserves no resources, and produces no calendar. This is not a planner for a real agent: the durations are exact numbers, the dependencies are given in full, and nothing fails or takes longer than expected. And this is not a production project tool — it computes earliest finishes only, with no latest times, no slack, no resource leveling, and no uncertainty.

That spareness is the point. When you later use critical-path analysis inside an agent — to order tool calls, to find the bottleneck in a multi-step plan, to decide where parallelism helps — it will be this same recurrence with a bigger graph and estimated durations. Each of those additions will be easier to judge because you have already seen the nine lines underneath. The durations change. The recurrence does not.


<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A computation that only works when everything goes right is a demo. The interesting part of the design is what happens when the inputs are wrong, because a bad dependency graph does not raise a gentle warning — it either refuses to run or returns a finish time that no schedule can achieve. There are four failure modes in this chapter, and three of them are loud.

**A cycle.** A task that depends on itself, directly or through a chain, can never start: a waits for b, b waits for a, and neither can go first. The code detects it through the topological sort, which raises `CycleError` when no valid order exists, and re-raises it as `ValueError("cycle")`.

Run it: `critical_path({"a": 1, "b": 1}, {"a": ["b"], "b": ["a"]})` raises `ValueError("cycle")`. A cycle is an error, not a long wait. Code that treated it as a wait would hang forever, and code that silently dropped one edge would compute a finish time for a project that cannot exist.

**An unknown dependency.** A task that waits for something the project does not define is a broken graph: c waits for z, and z has no duration, so c can never be scheduled. The guard clause catches it before the sort: `critical_path({"a": 1}, {"a": ["zz"]})` raises `ValueError("invalid DAG")`. The same guard catches dependencies keyed by unknown tasks and negative or infinite durations. All three are input errors, and all three are caught before any arithmetic happens.

**An empty project.** This is not an error, and the code does not treat it as one. `critical_path({}, {})` returns `{}`. There are no tasks, so there is nothing to finish, and the empty map is the honest answer. The danger here is on the caller's side: code that takes `max(done.values())` to get the makespan will crash on an empty map, because the maximum of nothing is undefined. Check for the empty case at the call site.

**The silent danger: mistaking the bound for a schedule.** This one raises nothing. It returns a map of earliest finishes — all well-formed, all correct as bounds — and the caller treats them as a schedule. Run the lab project with one worker: the earliest finishes say c finishes at 7, but one worker can only do one task at a time, so the real finish is the total work, 9.

The map is not wrong. The assumption behind it — unlimited workers — is wrong for this caller, and the code has no way to know. The same trap applies to the makespan: 7 is the earliest the project *could* finish, not a promise that it *will*. A plan that quotes 7 to a client with one worker has promised something impossible.

Here is the subtlety that makes this failure mode worth a whole section. The bound is tight exactly when the workers are unlimited, and it degrades gracefully as workers are removed — but "gracefully" hides the cliff. With two workers, the lab project still finishes at 7: b and a run in parallel, then c runs alone.

With one worker, it finishes at 9. The makespan jumps from 7 to 9 the moment the second worker disappears, because the parallelism that the bound assumed is gone. That is why Section 6 measures the finish time against the worker count rather than trusting the bound alone.

> **Common mistake.** Quoting the makespan as the delivery date. The makespan assumes unlimited workers, exact durations, and no failures. A real delivery date needs a worker count, a buffer for uncertain durations, and a plan for what happens when a task fails. The bound is the starting point of that conversation, not the end of it.

![One worker: day 9, not day 7](../../docs/diagrams/textbook/79-one-worker.svg)
**Figure 79.4.** Two workers finish on day 7; one worker finishes on day 9. The makespan of 7 assumes unlimited workers.

<a name="chapter-section-6"></a>

## 6. The hard question: where does parallelism actually help?

So far the earliest finish has been a computation you run and trust: 7 for the lab project, 9 for the chain, 4 for the parallel case. But the computation answers a narrower question than it appears to. It says how early the project could finish with unlimited workers. The natural question is where parallelism actually helps — and the honest answer is that it helps only on the critical path's competitors, in a way that is easy to get wrong.

Run one experiment with three projects that share the same three durations — 2, 3, and 4 — but differ in dependencies. The chain runs them in sequence: b waits for a, c waits for b. The parallel project has no dependencies at all. The diamond has a wait for a, then b and c both wait for a, then d waits for both b and c, with durations a 2, b 3, c 5, d 1. Count the total work and the makespan for each, all measured by running the code.

| Project | Total work | Makespan | Critical path |
|---|---|---|---|
| Chain: 2, 3, 4 in sequence | 9 | 9 | a, b, c |
| Parallel: 2, 3, 4, no dependencies | 9 | 4 | c alone |
| Diamond: a 2, b 3, c 5, d 1 | 11 | 8 | a, c, d |

The chain and the parallel project have the same total work, 9, and different makespans, 9 and 4. The work is identical; the dependencies decide the finish time. The diamond has more work, 11, and a makespan of 8 — less than its work, because b and c overlap, but more than the parallel project's 4, because d must wait for both. Parallelism helps exactly where the dependencies allow it, and nowhere else.

Now the counterexample that breaks the naive story "shorten any task and the project finishes earlier." Take the diamond and shorten each task by 1, one at a time, and measure the makespan. Shorten b from 3 to 2: the earliest finishes become a 2, b 4, c 7, d 8 — the makespan stays 8.

Shorten c from 5 to 4: the finishes become a 2, b 5, c 6, d 7 — the makespan falls to 7. Shorten a from 2 to 1: the finishes become a 1, b 4, c 6, d 7 — the makespan falls to 7. Only the tasks on the critical path — a, c, d — move the finish time.

Task b has 2 units of slack, and shortening it spends that slack without touching the makespan. A manager who speeds up the wrong task has bought nothing.

The practical question is not "how long is the project" in the abstract but "which task is the bottleneck." A useful rule is to compute the slack for every task — Section 8 shows how — and sort by it: zero-slack tasks are the critical path, and they are the only ones worth speeding up.

When a task's slack is large, it can slip without consequence, and its workers can be borrowed for the critical path. When every task has zero slack, the project is a chain, and the only way to finish earlier is to shorten the chain itself.

> **Key idea.** Parallelism helps only where the dependencies allow it, and shortening helps only on the critical path. The chain and the parallel project share the same 9 units of work and finish 5 units apart; the diamond's task b can shrink by a third without moving the finish time at all. Measure the slack before you spend effort.

A production plan needs more than either number. It needs a worker count, so the makespan is computed against the workers you have rather than the workers you wish for; a buffer on the critical path, so an uncertain duration does not break the delivery date; and a rule for what happens when a task fails — which tasks are blocked, which can proceed, and who is told.

The nine lines in this chapter are the beginning of that design, not the end of it. Exercise Q5 asks you to run the shortening experiment yourself.

<a name="chapter-section-7"></a>

## 7. From code to a longest path

Up to now we have talked about the computation as code. It is useful to step back and describe it as a longest path, because the longest-path view makes the design's promises explicit — and explicit promises can be tested.

A project is a DAG, and every path through the DAG is a chain of tasks that must run in sequence. The length of a path is the sum of its durations. The makespan is the length of the longest path, and the critical path is the path that achieves it. That is the whole computation, stated as a graph problem: the recurrence does not invent the makespan, it finds the longest path by dynamic programming over a topological order.

The most consequential promise is the topological order, and it deserves its own demonstration. The recurrence reads `done[p]` for every predecessor `p` of `v`, and it is correct only because `p` has already been processed. Consider the diamond: a, b, c, d, with b and c waiting for a, and d waiting for b and c.

A valid order is a, b, c, d. When b is processed, a is done, so $EF(b) = 3 + 2 = 5$. When c is processed, a is done, so $EF(c) = 5 + 2 = 7$. When d is processed, both b and c are done, so $EF(d) = 1 + \max(5, 7) = 8$.

If the order were d, c, b, a instead — d first — the recurrence would read `done[b]` before b was computed, and the answer would be wrong or missing. The sort is not bookkeeping. It is the precondition for every number that follows.

The search maintains one invariant: when a task is processed, its earliest finish is final. No later task can change it, because later tasks in topological order are successors, not predecessors, and a task's earliest finish depends only on its predecessors. That invariant is a property you can write a test for: process the tasks in topological order, and check that each `done[v]` equals its duration plus the maximum of its predecessors' finished values. If the order is wrong, the invariant breaks, and the test fails.

A policy $\pi$ is not involved here either, and that is worth noting. Critical-path analysis is a deterministic computation, not a learned model: given the same durations and dependencies, it returns the same map every time. That determinism is a feature. It means the analysis can be tested exactly, debugged by tracing the recurrence, and trusted to behave the same way in production as it did in the lab.

When an agent replaces exact durations with estimates, the determinism goes away, and the guarantees in Section 8 go with it unless the estimates are also bounded. That trade is examined in the deep dive.

> **Common mistake.** Computing earliest finishes in an arbitrary order instead of a topological one. The recurrence reads predecessors' values, so a task processed before its predecessors reads unfinished numbers. The sort is the proof; the recurrence is just arithmetic.

<a name="chapter-section-8"></a>

## 8. The mathematics of slack

Everything so far has been about one project and a handful of finishes. Now step back and ask why the recurrence gives the longest path, and what slack means. The answer is a short induction, and it deserves a slow reading, because the induction is the reason the topological sort in Section 4 exists.

Fix a DAG with durations $d(v)$ and predecessors for each task. The claim is: after processing in topological order, $EF(v)$ equals the length of the longest path ending at $v$. Here $EF(v)$ is the computed earliest finish, and the longest path is measured by total duration. Prove it by induction over the topological order.

For a task with no predecessors, the longest path ending at it is just itself, with length $d(v)$, and the recurrence gives $EF(v) = d(v) + 0 = d(v)$. That is the base case. For a task $v$ with predecessors, any path ending at $v$ comes through some predecessor $p$, with length equal to the longest path ending at $p$ plus $d(v)$.

By the induction hypothesis, the longest path ending at $p$ has length $EF(p)$, because $p$ comes earlier in the order. So the longest path ending at $v$ has length $d(v) + \max_{p} EF(p)$, which is exactly the recurrence. That is the whole proof, stated in advance; the rest is bookkeeping.

Check the proof against the lab numbers. The longest path ending at a is just a, length 2, and $EF(a) = 2$. The longest path ending at b is just b, length 4, and $EF(b) = 4$. The longest path ending at c goes through b, with length $4 + 3 = 7$, and $EF(c) = 7$.

Every earliest finish equals a longest-path length, exactly as the proof requires. On the diamond, the longest path ending at d goes through c, with length $2 + 5 + 1 = 8$, and $EF(d) = 8$. The alternative through b gives $2 + 3 + 1 = 6$, which is shorter, so the maximum picks the path through c.

Now the second half of the mathematics: slack. The earliest start of task $v$ is $ES(v) = EF(v) - d(v)$, the earliest time $v$ can begin. The latest finish $LF(v)$ is the latest time $v$ can complete without delaying the project, computed backward from the makespan: for a task with no successors, $LF(v)$ is the makespan; for a task with successors, $LF(v)$ is the smallest latest start among its successors, where the latest start is $LS(s) = LF(s) - d(s)$.

Here $LF$ stands for the latest finish, $LS$ for the latest start, and the minimum is the constraint: $v$ must finish before its earliest-deadline successor starts. The slack of $v$ is $LS(v) - ES(v)$, which equals $LF(v) - EF(v)$ — how far $v$ can slip before it delays the project. A task with zero slack is on the critical path.

Compute it for the diamond, where the makespan is 8. The earliest starts and finishes are a 0 to 2, b 2 to 5, c 2 to 7, d 7 to 8. Working backward: d has no successors, so $LF(d) = 8$ and $LS(d) = 7$. Task b's only successor is d, so $LF(b) = LS(d) = 7$ and $LS(b) = 7 - 3 = 4$; its slack is $4 - 2 = 2$.

Task c's only successor is d, so $LF(c) = 7$ and $LS(c) = 7 - 5 = 2$; its slack is $2 - 2 = 0$. Task a's successors are b and c, so $LF(a) = \min(LS(b), LS(c)) = \min(4, 2) = 2$ and $LS(a) = 2 - 2 = 0$; its slack is $0 - 0 = 0$.

The slacks are a 0, b 2, c 0, d 0. The zero-slack tasks — a, c, d — are exactly the critical path, and b is the only task with room to slip. Note that these slack values are derived by hand from the returned earliest-finish map; the code returns only earliest finishes, and the backward pass is analysis, not computation.

Now the assumptions, because they matter as much as the proof. The proof assumed exact durations, unlimited workers, and a fixed dependency graph. Real agent plans violate all three: durations are estimates, workers are finite, and dependencies are discovered as the work proceeds. So the recurrence is not a promise about a real agent's finish time.

It is a teaching model, and its value is what it motivates: find the longest chain, measure the slack, and spend effort where the slack is zero. The proof is the reason the engineering exists. It tells you that a plan with a known critical path is a plan you can reason about, whatever the project, and that the fix for a late project is structural — shorten the critical path — not a louder deadline.

<a name="chapter-section-9"></a>

## 9. The cost of remembering the order

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what the computation costs, and what a naive version would cost instead.

Look again at the code. The topological sort visits every task and every dependency edge once, which costs $O(V + E)$, where $V$ is the number of tasks and $E$ is the number of dependency edges. The recurrence visits every task once and reads each predecessor once, which also costs $O(V + E)$.

The total is $O(V + E)$ time and $O(V + E)$ memory for the graph and the result map. On the lab project, $V = 3$ and $E = 2$, so the cost is invisible. On a project with ten thousand tasks and fifty thousand dependencies, the same linear arithmetic is the entire compute budget — and it is cheap, because the sort does the work once.

The naive version is the interesting comparison. Suppose the earliest finish were computed by recursion without memoization: $EF(v)$ calls $EF(p)$ for every predecessor, and each of those calls recurses again. On a chain the cost is linear, because each task has one predecessor. On a diamond it doubles: d calls b and c, and both call a, so a is computed twice.

On a chain of $k$ diamonds, where each diamond doubles the work, the cost is $O(2^k)$ — exponential in the number of diamonds — because the same tasks are recomputed once per path that reaches them. The topological sort plus the recurrence computes each task once, which is the difference between a computation that finishes and one that does not. Memoization is not an optimization here. It is the algorithm.

The fix for a computation that is too slow is not to stop analyzing. It is to analyze incrementally: when one duration changes, only its successors' earliest finishes can change, so recompute downstream from the change rather than from scratch. The teaching code recomputes everything, because it is the simplest correct behavior — one sort, one pass, no incremental state to get wrong.

Production replaces it with incremental updates, and that replacement is a design decision with its own trade-off: incremental updates save time but make the code harder to read, and harder-to-read code is where stale-value bugs hide.

The worst-case memory is the other half of the cost story. The graph itself costs $O(V + E)$, and the result map costs $O(V)$. There is no way around the graph cost: the analysis must see every dependency to find the longest path. But the result map is optional — if the caller only needs the makespan, the code could keep a running maximum and return one number.

The teaching code returns the full map because the map is the evidence: it lets the caller derive the critical path and the slack, which a single number cannot support.


<a name="chapter-section-10"></a>

## 10. Critical path, list scheduling, serial, PERT

Four ways to plan, one project, and choosing between them is the first design decision in any scheduling problem. They differ in exactly one place: what they assume about workers and durations.

**Serial execution** runs every task one after another, in any order that respects dependencies. It needs one worker and no analysis at all, which makes it the right tool when there is only one worker anyway. Its weakness is the one from Section 3: it pays the full total work, 9 for the lab project, when the dependencies would allow 7. Serial is the safe default, and it is also the most expensive one.

**Critical-path analysis** computes earliest finishes assuming unlimited workers. It is optimal as a bound — no schedule can finish before the makespan — and it needs no worker count at all, which makes it the right tool for finding the bottleneck. Its weakness is everything in Section 5: the bound is not a schedule, and quoting it as a delivery date promises something impossible with finite workers.

**List scheduling** assigns tasks to a fixed number of workers as they become free, prioritizing tasks on the critical path. With two workers, the lab project still finishes at 7: b and a run in parallel, then c runs alone. With one worker, it finishes at 9. List scheduling is the right tool when the worker count is known and the durations are exact: it turns the bound into a schedule.

Its weakness is that a greedy assignment can miss the optimal schedule — the critical path is a lower bound, and list scheduling does not always achieve it.

**PERT** replaces each exact duration with three estimates — optimistic, most likely, pessimistic — and computes an expected duration and a variance for every task. It is the right tool when durations are uncertain, which is to say, in every real project: it turns "the project takes 7 days" into "the project takes 7 days on average, with a standard deviation you can compute."

Its weakness is that the estimates are guesses, and the analysis is only as good as them. A PERT chart built on confident guesses is a confident fiction.

These four compose. A planner can run critical-path analysis to find the bottleneck, list scheduling to assign the workers, and PERT to put a buffer on the result. A system can fall back to serial execution when the worker count drops to one. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Start with serial execution when there is one worker. Add critical-path analysis to find the bottleneck, list scheduling to use the workers you have, and PERT when the durations are uncertain. Add parallelism only where the dependencies allow it.

The common failure is the reverse: quoting the critical-path makespan as a delivery date before checking the worker count, and then discovering on the day that the schedule needed two workers and only one showed up. A bound is not a promise. The schedule is the promise, and the schedule needs workers.

![Four scheduling methods](../../docs/diagrams/textbook/79-four-methods.svg)
**Figure 79.5.** Four ways to schedule the same work: serial, critical path, list schedule, and PERT with uncertain durations.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real money.

> **Misunderstanding 1 — "The critical path is the path with the most tasks."** No. It is the path with the largest total duration. In the diamond, the path through b has three tasks and length $2 + 3 + 1 = 6$; the path through c has three tasks and length $2 + 5 + 1 = 8$. Same task count, different length. Count time, not tasks.

> **Misunderstanding 2 — "Shortening any task shortens the project."** No. Shortening b from 3 to 2 leaves the diamond's makespan at 8, because b has 2 units of slack. Only tasks on the critical path move the finish time. Speed up the wrong task and you have bought nothing.

> **Misunderstanding 3 — "The makespan is achievable with any number of workers."** No. The makespan assumes unlimited workers. With one worker, the lab project finishes at 9, not 7, because one worker can only do one task at a time. The bound is tight only when the workers are unlimited.

> **Misunderstanding 4 — "The earliest finishes are a schedule."** No. They are a bound: they say when each task *can* finish, not when it *will* run. A schedule assigns tasks to workers at specific times, and two tasks with overlapping earliest finishes may still need the same worker. The map is the evidence; the schedule is a separate decision.

> **Misunderstanding 5 — "A cycle just means a long wait."** No. A cycle means the work can never start, and the code raises `ValueError("cycle")` rather than waiting. A cycle is an error in the graph, not a delay in the work. Fix the dependencies; do not wait them out.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of tracing a recurrence by hand before trusting it.

### Q1 · Beginner: compute earliest finishes

**Question.** Durations are a takes 2, b takes 4, c takes 3, and c waits for both a and b. Compute every earliest finish and the makespan by hand.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Task a has no predecessors, so $EF(a) = 2 + 0 = 2$. Task b has no predecessors, so $EF(b) = 4 + 0 = 4$. Task c waits for both: $EF(c) = 3 + \max(EF(a), EF(b)) = 3 + \max(2, 4) = 3 + 4 = 7$. The makespan is the largest earliest finish, which is 7.

**Answer.** The earliest finishes are a 2, b 4, c 7, and the makespan is 7.

**What this teaches.** The maximum is the whole idea: c waits for the slowest predecessor, not the fastest and not the average. If you can compute the finishes, you can find the critical path; if you cannot, you are guessing. Notice that the total work is 9 but the makespan is 7 — the difference is the parallelism the dependencies allow.

</details>

### Q2 · Calculation: slack on the diamond

**Question.** On the diamond — a takes 2, b takes 3, c takes 5, d takes 1; b and c wait for a, d waits for b and c — compute the earliest start, earliest finish, latest start, latest finish, and slack for every task. Which tasks are on the critical path?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Forward pass, from Section 3: $EF(a) = 2$, $EF(b) = 3 + 2 = 5$, $EF(c) = 5 + 2 = 7$, $EF(d) = 1 + \max(5, 7) = 8$. The makespan is 8. The earliest starts are $ES(v) = EF(v) - d(v)$: a 0, b 2, c 2, d 7.

Backward pass, from the makespan: d has no successors, so $LF(d) = 8$ and $LS(d) = 8 - 1 = 7$. Task b's only successor is d, so $LF(b) = LS(d) = 7$ and $LS(b) = 7 - 3 = 4$; its slack is $4 - 2 = 2$. Task c's only successor is d, so $LF(c) = 7$ and $LS(c) = 7 - 5 = 2$; its slack is $2 - 2 = 0$.

Task a's successors are b and c, so $LF(a) = \min(LS(b), LS(c)) = \min(4, 2) = 2$ and $LS(a) = 2 - 2 = 0$; its slack is $0 - 0 = 0$.

**Answer.** The slacks are a 0, b 2, c 0, d 0. The critical path is a, c, d.

**What this teaches.** Slack is derived, not computed by the code: the code returns earliest finishes, and the backward pass turns them into latest times. Zero slack marks the critical path, and the only task with room to slip is b, with 2 units. If you can compute the slack table, you can say where effort helps and where it does not.

</details>

### Q3 · Coding: test the failure exits

**Question.** Add tests for a cycle raising an error, an unknown dependency raising an error, and an empty project returning an empty map.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The cycle test uses a two-task loop: a waits for b, b waits for a, and no topological order exists. The unknown-dependency test waits for a task with no duration. The empty test asserts an empty map rather than an exception, because `{}` is the contract.

```python
try:
    critical_path({"a": 1, "b": 1}, {"a": ["b"], "b": ["a"]})
except ValueError as exc:
    assert "cycle" in str(exc)
else:
    raise AssertionError("expected cycle")
try:
    critical_path({"a": 1}, {"a": ["zz"]})
except ValueError as exc:
    assert "invalid DAG" in str(exc)
else:
    raise AssertionError("expected invalid DAG")
assert critical_path({}, {}) == {}
```

Trace the first block: the guard clause passes — every task has a duration — and the topological sort finds no valid order, so `CycleError` is caught and re-raised as `ValueError("cycle")`. The second block fails earlier, in the guard clause, because zz has no duration. Both raise before any earliest finish is computed, so no partial map is returned.

**What this teaches.** Negative tests are as important as positive ones, and the cycle test is the most important negative test in this chapter: it proves the code detects an impossible project rather than hanging or inventing an order. Notice the `else` clause on each `try`: without it, a test that never raises would pass silently. The `else` turns "nothing happened" into a failure, which is exactly what a negative test must do.

</details>

### Q4 · Intermediate: schedule an agent's plan

**Question.** An agent must research a topic, write a summary, and review it, with durations 3, 5, and 2. The review waits for the writing, and the writing waits for the research. A fourth task, formatting, takes 2 and can run any time. What is the makespan, which tasks are critical, and where would a second worker help?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference design.** The dependencies are: writing waits for research, review waits for writing, formatting waits for nothing. The earliest finishes are research $3$, writing $3 + 5 = 8$, review $8 + 2 = 10$, formatting $2$. The makespan is 10, and the critical path is research, writing, review: $3 + 5 + 2 = 10$. Formatting has slack: it finishes at 2 and is needed by nothing, so its slack is $10 - 2 = 8$ against the makespan — it can slip by 8 units without delaying anything.

A second worker helps only where the dependencies allow parallelism, and here the only parallelism is formatting overlapping the chain. With one worker, the project takes the total work, $3 + 5 + 2 + 2 = 12$. With two workers, one runs the chain while the other runs formatting, and the project finishes at 10. The second worker saves 2 units — exactly formatting's duration — and no more, because the chain itself is serial. Adding a third worker saves nothing: there is nothing left to parallelize.

**What this teaches.** Designing a schedule is designing a dependency graph, and the graph decides where workers help. Write the dependencies down — what waits for what — and compute the slack before assigning workers. A worker assigned to a slack task buys nothing; a worker assigned to the critical path buys time.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that shortening a task actually shortens your project?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze a project suite that covers the cases in this chapter: the lab project, the serial chain, the fully parallel project, the diamond, and a six-task project with two parallel branches. For each project, record the exact durations, the dependency lists, and the worker count. Shorten each task by 1, one at a time, recompute the makespan, and report which shortenings move the finish time and by how much. Compare the measured makespan against the critical-path bound and against the total-work bound for the worker count.

The measured numbers from this chapter are the baseline: on the diamond, shortening b from 3 to 2 leaves the makespan at 8, shortening c from 5 to 4 drops it to 7, and shortening a from 2 to 1 drops it to 7. A claim that "speeding up this task helps" must survive that test: if the task has slack, the makespan does not move, and the effort is wasted.

A claim that "the project finishes at the makespan" must survive the worker test: with one worker the lab project finishes at 9, not 7, because the bound assumes unlimited parallelism.

**Limits.** Fixed small projects establish mechanism behavior, not production performance. Exact durations hide the uncertainty that dominates real projects, and a worker count of one or two hides the queueing that dominates large teams. Production requires duration estimates with ranges, a real worker count, and a plan for task failure — which tasks are blocked, which can proceed, and who is told. State these limits in the report, alongside the results.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

The earliest finish of a task is its duration plus the largest earliest finish among its predecessors, or just its duration when it has none, and the makespan is the largest earliest finish over all tasks. The critical path is the longest chain of dependencies, and it is the only place where speeding up a task speeds up the project: shortening b in the diamond leaves the makespan at 8, while shortening c or a drops it to 7.

A topological order is the precondition for the recurrence, because a task processed before its predecessors reads unfinished numbers, and a cycle means the work can never start. Slack is the gap between the earliest and latest times a task can run, and zero slack marks the critical path — in the diamond, a, c, and d have zero slack and b has 2 units.

The computation costs $O(V + E)$ time, linear in tasks and edges, while a naive recursion without memoization costs $O(2^k)$ on a chain of $k$ diamonds. And the earliest finishes are a bound, not a schedule: with one worker the lab project finishes at 9, not 7, because the bound assumes unlimited parallelism.

**Self-check.** Can you explain the inputs, the state, the outputs, and the termination conditions without naming a framework? Can you compute the earliest finishes and the slack table for the diamond by hand, and say why shortening b changes nothing? Can you write a new assertion, add it to the tests, and show it failing on an implementation that uses the minimum predecessor finish instead of the maximum?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 79-critical-path --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into finite-resource schedules, slack analysis, and layered experiments. Lesson 80 turns from time to memory: the weighted LRU cache, where the question is not which task sets the finish time but which item is worth keeping.
