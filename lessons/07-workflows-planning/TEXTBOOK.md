# Workflows, routing and planning

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Core · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lesson 06, especially the agent loop

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have a working scheduler and a concrete sense of what a plan can and cannot guarantee. Second pass: Sections 5–9, then change one thing at a time in the worked examples and re-measure. The mathematics in Sections 6 and 7 is the reason the engineering in Sections 4 and 5 exists. Read them in that order and the formulas will feel earned rather than imposed.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A refund that needs an order](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the scheduler](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The mathematics of time: how long does a plan take?](#chapter-section-6)
- [7. The cost of scanning: what the simple scheduler pays](#chapter-section-7)
- [8. Five patterns, and when each one fits](#chapter-section-8)
- [9. Planning is not proof](#chapter-section-9)
- [10. Workflow, agent, and the line between them](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A refund that needs an order

A refund workflow has two ready steps, Order and Stock. Why can't the notification go out immediately?

![Three-panel example: Two steps ready — Order and Stock — Use a stable order for ready tasks. / A dependency remains — Order done; Stock pending — Notify still isn't ready. / Both prerequisites done — Notify is ready — The notification can now be sent.](../../docs/diagrams/textbook/07-mobile-example.svg)
**Figure 7.1.** The notification can now be sent.

A customer writes in: "I want a refund for order A100." Answering that request is not one step. It is several, and they have an order of their own.

First, fetch the order. Then fetch the customer's profile. Those two lookups are independent: neither needs the other's result. Then check the refund policy against what the order and the profile say. Then decide. Then notify the customer. The decision cannot happen before the policy check, and the policy check cannot happen before the two fetches.

A beginner writes this as a straight line of code: fetch, fetch, check, decide, notify. That works, and for this request it is the right answer. The trouble starts when the line gets longer and the shape gets less straight. Some steps depend on others. Some are independent. Some should run at the same time. Some should only run if a condition holds. And the whole list of steps might not be written by a programmer at all — it might be proposed by a model at run time.

That is the territory of this chapter. A **workflow** is a plan for doing a multi-step task, written down before it runs. A **planner** is whatever produces that plan — a programmer, a template, or a model. The runtime's job is to check the plan, run the steps in an order that respects their dependencies, and stop honestly when the plan is wrong.

> **Key idea.** A plan is a proposal, not a proof. Writing down "fetch the order, then check the policy" does not prove the order exists, the policy can be checked, or the steps can run in that order. The runtime must verify the plan before it trusts it. If you remember one sentence from this chapter, remember that one.

The rest of this chapter is the engineering that makes a plan trustworthy: how an order is computed, how cycles and missing dependencies are rejected, how long a plan takes, and where the boundary sits between a workflow you control and a plan a model proposed.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any code, there are five words. Learn them properly and the rest of the chapter is variations on a theme. Rush past them and every later chapter will feel mysterious.

### workflow

A workflow is a multi-step task whose control flow is specified in code. The programmer writes the steps and their order. The workflow does not decide what to do next at run time; it follows the plan.

### plan

A plan is a decomposition of a task into steps plus the dependencies between them. A plan says what must happen before what. It does not say how long each step takes, and it does not guarantee that any step will succeed.

### dependency

A dependency is a requirement that one step finish before another starts. If step $B$ depends on step $A$, then $A$ is a prerequisite of $B$. Here $A$ and $B$ are steps, and "depends on" means $B$ cannot start until $A$ has finished.

### DAG

A directed acyclic graph (DAG) is a set of nodes and directed edges with no cycles. Here each node is a step, each edge points from a prerequisite to the step that needs it, and "acyclic" means there is no path that leads back to where it started. A plan with a cycle cannot be executed, because every step in the cycle is waiting for another step in the cycle.

### topological order

A topological order is a listing of the nodes of a DAG such that every node appears after all of its dependencies. It is the execution order the runtime computes from the plan. A DAG has at least one topological order; a graph with a cycle has none.

Notice what is missing from these definitions. There is no mention of a model, a framework, or a prompting trick. That is deliberate. Scheduling is a graph idea, not a model idea. You can understand all of it with a dictionary of task names and dependency lists, no GPU, no API key, no account. That is exactly what this chapter does.

Two more distinctions, because they prevent common confusion later. First, **routing** is choosing one branch by a condition: a billing question goes to the billing path, a shipping question goes to the shipping path. Routing is a workflow pattern, not an agent decision — the condition is checked in code.

Second, **parallel fan-out** is running independent steps at the same time. Fan-out is safe only when the steps really are independent: if two steps both write to the same record, running them together is a race, not a speedup. Section 8 returns to both patterns.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us watch the refund request go through a scheduler. The plan is a dictionary that maps each task to the list of tasks it depends on:

```python
plan = {
    "notify": ["decide"],
    "decide": ["policy"],
    "policy": ["fetch_order", "fetch_profile"],
    "fetch_order": [],
    "fetch_profile": [],
}
```

Read it as prerequisites: `notify` needs `decide`; `decide` needs `policy`; `policy` needs both fetches; the two fetches need nothing. The two fetches are independent of each other. Everything else is a chain.

![Refund plan dependency graph](../../docs/diagrams/textbook/07-refund-plan.svg)

**Figure 7.2.** The refund plan as a dependency graph: fetch_order and fetch_profile are independent, and everything else is a chain — policy, then decide, then notify.

Run it through the reference scheduler and the result is a list of five names:

```python
order_tasks(plan)
# ["fetch_order", "fetch_profile", "policy", "decide", "notify"]
```

Walk through it slowly, because every later section refers back to this trace.

The scheduler starts with nothing done. The ready set — the tasks whose dependencies are all finished — is `fetch_order` and `fetch_profile`. It picks the alphabetically first, `fetch_order`, emits it, and marks it done. The ready set is now just `fetch_profile`. It emits that too. Only then does `policy` become ready, because `policy` needed both fetches. Then `decide`, then `notify`. Five tasks, five emissions, and every task appears after its dependencies.

| Step | Done before | Ready set | Emitted |
|---|---|---|---|
| 1 | {} | fetch_order, fetch_profile | fetch_order |
| 2 | {fetch_order} | fetch_profile | fetch_profile |
| 3 | {fetch_order, fetch_profile} | policy | policy |
| 4 | {fetch_order, fetch_profile, policy} | decide | decide |
| 5 | {fetch_order, fetch_profile, policy, decide} | notify | notify |

Three things in this table deserve attention.

First, **the two fetches could have run in either order, or at the same time**. The scheduler picks alphabetically first, which makes the order deterministic: run the same plan twice and you get the same list. Determinism is a feature. A scheduler that picks a different order on every run is a scheduler you cannot debug, test, or reproduce. The alphabetical tie-break costs nothing and buys reproducibility.

Second, **the scheduler never runs a task before its dependencies**. That is the whole contract. It does not check whether a task is a good idea, whether its tools exist, or whether it will succeed. It checks one thing: the order respects the graph. Everything else is a different layer's job, and Section 9 says which layer.

Third, notice what the plan does not contain. There is no timing, no retry policy, no error handling, and no mention of what happens if `fetch_order` fails. The plan is a statement about order, and only about order. A plan that pretends to be more than that — a guarantee of success, a permission to act — is a plan that will be misread. Section 9 makes this precise.

<a name="chapter-section-4"></a>

## 4. Building the scheduler

Here is the complete scheduler. It is twelve lines long, and you should read every one of them, because there is nothing else hiding behind it — no framework, no hidden state, no magic.

```python
def order_tasks(graph):
    pending = {name: set(deps) for name, deps in graph.items()}
    if any(not deps <= pending.keys() for deps in pending.values()):
        raise ValueError("unknown dependency")
    done, order = set(), []
    while pending:
        ready = sorted(name for name,deps in pending.items() if deps <= done)
        if not ready: raise ValueError("cycle")
        name = ready[0]
        del pending[name]; done.add(name); order.append(name)
    return order
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

`pending = {name: set(deps) for name, deps in graph.items()}` copies the plan into a working dictionary, converting each dependency list into a set. The set matters: checking whether one set is a subset of another is a single operation, and duplicate dependencies collapse to one entry. The copy also matters: the scheduler mutates `pending` as it goes, deleting tasks it has emitted, and it must not mutate the caller's graph while doing so.

`if any(not deps <= pending.keys() for deps in pending.values())` is the validation step, and it runs before anything is emitted. For every task, it checks that every dependency names a task that exists in the graph. The expression `deps <= pending.keys()` is a subset test: it is true when every dependency is a key of the graph.

If any task depends on a name that is not in the graph, the scheduler raises `ValueError("unknown dependency")` immediately, before a single task has run. **Validation happens before execution, always.** A plan with a missing dependency is a plan error, not a reason to execute the remaining tasks blindly and find out later.

`done, order = set(), []` creates the two pieces of state the loop needs. `done` is the set of tasks already emitted. `order` is the output list, in emission order. Everything the scheduler knows lives in these two variables plus `pending`.

`while pending:` loops until every task has been emitted. Each pass through the loop emits exactly one task, so a graph with $V$ tasks takes $V$ passes, where $V$ is the number of tasks. If the loop runs out of ready tasks with work still pending, that is not a normal exit — it is a cycle, handled below.

`ready = sorted(name for name,deps in pending.items() if deps <= done)` computes the ready set: every pending task whose dependencies are all in `done`. The subset test `deps <= done` is the same operation as the validation step, now used as a progress test. The `sorted` call makes the choice deterministic: among the ready tasks, the alphabetically first one is always picked. Without the sort, the order would depend on dictionary iteration order, and two runs could disagree.

`if not ready: raise ValueError("cycle")` is the cycle detector. If tasks remain but none of them is ready, every remaining task is waiting on another remaining task — directly or through a chain — and no progress is possible. That is exactly what a cycle means. The scheduler does not try to guess which edge to break. It reports the plan as invalid.

`name = ready[0]` picks the alphabetically first ready task. `del pending[name]; done.add(name); order.append(name)` does three things at once: remove the task from the pending set, record it as done, and append it to the output. All three are needed. Forgetting the deletion would loop forever. Forgetting `done` would leave the task's dependents waiting forever. Forgetting the append would silently drop the task from the result.

`return order` hands back the topological order. The caller gets a plain list of names. There is no execution here: the scheduler orders tasks, it does not run them. Running them is a separate step, and keeping the two separate is what makes the scheduler testable without any tools at all.

### Trying it with the lab cases

The acceptance tests in [test_lab.py](test_lab.py) pin the contract down to four checks. Predict each answer before you run it:

```python
assert order_tasks({"answer": ["policy"], "policy": ["order"], "order": []}) == ["order", "policy", "answer"]
assert order_tasks({"b": [], "a": []}) == ["a", "b"]
for g in [{"a": ["b"]}, {"a": ["b"], "b": ["a"]}]:
    try:
        order_tasks(g)
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError")
```

The first check is a chain: `answer` needs `policy`, `policy` needs `order`, `order` needs nothing, so the only valid order is `["order", "policy", "answer"]`. The second check is the tie-break: two independent tasks come out alphabetically, `["a", "b"]`. The third and fourth checks are the two failure modes: `{"a": ["b"]}` names a dependency that does not exist, and `{"a": ["b"], "b": ["a"]}` is a two-node cycle. Both must raise `ValueError`.

Two more cases, measured while writing this chapter, are worth tracing by hand. A diamond — `a` depends on `b` and `c`, and both depend on `d` — comes out as `["d", "b", "c", "a"]`: `d` first, then `b` before `c` by the alphabetical tie-break, then `a`. An empty graph returns `[]`, and a single task returns `["x"]`. Run them with `python scripts/check.py 07-workflows-planning --exercise` after you have written your own implementation.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A scheduler that only works when the plan is correct is a demo. The interesting part of the design is the failure exits, because a runtime meets far more invalid plans in production than clean ones. There are two exits in the code, and one silent danger outside it.

**Unknown dependency.** A task depends on a name that is not in the graph. The scheduler rejects the whole plan before emitting anything. The important part is the timing: the rejection happens before any task runs, so a bad plan cannot cause half the work to happen and then fail. A scheduler that validated lazily — emitting tasks until it hit the missing one — would leave the system in a half-executed state, and half-executed states are where the expensive bugs live.

**Cycle.** Tasks remain, but none is ready. The scheduler raises `ValueError("cycle")`. Notice what the error does not do: it does not say which tasks form the cycle, and it does not try to break it. For a teaching scheduler that is enough. For a production scheduler it is not: an operator staring at a 200-node plan needs the cycle named, not just reported. Section 9 returns to what production adds.

**The silent danger: a plan that is valid but wrong.** The scheduler guarantees the order respects the graph. It guarantees nothing else. A plan can be topologically perfect and still be useless: it can list tasks whose tools do not exist, it can order a write before the read that should have guarded it, and it can encode a decomposition that misses a step entirely.

The scheduler cannot see any of that, because none of it is in the graph. **Topological order is a property of the graph, not a property of the world.** A plan that passes the scheduler has earned exactly one claim: its order is consistent. Everything else still needs checking.

> **Common mistake.** Treating a scheduled plan as an executed plan. The scheduler returns a list of names. Nothing has happened yet. If a user asked for a refund, the words "the plan is ready" do not establish that anything was refunded. Execution, verification, and the authorization trace are separate steps, and they must be checked independently of the schedule.

One more detail deserves a second look: the scheduler emits one task per pass and rescans every pending task on every pass. That is simple and correct, and it is also slow at scale. Section 7 measures exactly how slow, and what replaces it.

<a name="chapter-section-6"></a>

## 6. The mathematics of time: how long does a plan take?

Everything so far has been about order. Now ask how long the plan takes, because the answer is the reason parallel execution exists — and the reason it does not always help.

Start with the serial case: one worker, running the tasks one after another. If task $i$ takes time $t_i$, where $t_i$ is the duration of task $i$, then the serial time is the sum over all tasks:

$$T_{\text{serial}} = \sum_i t_i$$

Here $T_{\text{serial}}$ is the time with one worker and $\sum_i t_i$ is the sum of every task's duration. Every task runs, one at a time, and the total is the sum. Nothing surprising — and that is the baseline everything else is measured against.

Now give the plan unlimited workers, so any number of tasks can run at once. A task still cannot start before its dependencies finish, so the plan is only as fast as its slowest chain. The critical path is the longest chain of dependencies, measured by adding up the durations along it. If $P$ is one chain from a starting task to an ending task, and $t_i$ is the duration of task $i$, then the parallel time is the longest such chain:

$$T_{\text{parallel}} = \max_{P} \sum_{i \in P} t_i$$

Here $T_{\text{parallel}}$ is the time with unlimited workers, $P$ ranges over all dependency chains in the plan, and $\sum_{i \in P} t_i$ is the total duration along one chain. The $\max$ picks the slowest chain. No schedule with any number of workers can beat the critical path, because the chain itself is sequential: each step waits for the one before it.

Work it out for numbers you can feel. Take the worked example from the core lesson: tasks $A$ and $B$ are independent and take $2$ and $3$ seconds, and task $C$ takes $4$ seconds and depends on both. Here $A$, $B$, and $C$ are the three tasks, and the numbers are their durations in seconds.

The serial time is $T_{\text{serial}} = 2 + 3 + 4 = 9$ seconds. The critical path is the slower of the two chains: $A$ then $C$ takes $2 + 4 = 6$ seconds, $B$ then $C$ takes $3 + 4 = 7$ seconds, so $T_{\text{parallel}} = \max(6, 7) = 7$ seconds. Parallel execution saves $2$ seconds out of $9$.

The speedup is the ratio of the two times:

$$S = \frac{T_{\text{serial}}}{T_{\text{parallel}}}$$

Here $S$ is the speedup: how many times faster the parallel schedule is than the serial one. For this example, $S = \frac{9}{7} \approx 1.29$. A speedup of $1.29$ is real but modest — and it is the maximum any number of workers can achieve for this plan, because the critical path is $7$ seconds no matter how many workers you add. Adding a third, fourth, or hundredth worker changes nothing. The plan, not the workforce, is the limit.

Now the deeper example from the deep dive: $A$ takes $2$ seconds, $B$ takes $5$ seconds, and $C$ takes $3$ seconds and depends on both. The serial time is $T_{\text{serial}} = 2 + 5 + 3 = 10$ seconds. The critical path is $\max(2 + 3, 5 + 3) = 8$ seconds, so $S = \frac{10}{8} = 1.25$. Same lesson, starker numbers: the plan saves $2$ seconds, and no workforce can save more.

Between unlimited workers and one worker sits the realistic case: $W$ workers, where $W$ is the number of workers available. Two lower bounds apply at once. The plan cannot beat its critical path, and it cannot beat the total work divided by the number of workers, because $W$ workers doing $W_{\text{total}}$ seconds of work need at least $\frac{W_{\text{total}}}{W}$ seconds. Here $W_{\text{total}} = \sum_i t_i$ is the total work. So the makespan $T$, the time from the first task starting to the last task finishing, satisfies:

$$T \geq \max\left(CP, \frac{W_{\text{total}}}{W}\right)$$

Here $CP$ is the critical-path length and $W$ is the worker count. For the $A = 2$, $B = 5$, $C = 3$ example with $W = 2$ workers, the bounds are $CP = 8$ seconds and $\frac{W_{\text{total}}}{W} = \frac{10}{2} = 5$ seconds, so $T \geq \max(8, 5) = 8$ seconds.

The critical path dominates, and the second worker is idle for much of the run: while $B$ runs for $5$ seconds, the other worker finishes $A$ in $2$ seconds and then waits $3$ seconds for $B$ before $C$ can start.

![Serial 10 s vs parallel 8 s timelines](../../docs/diagrams/textbook/07-serial-parallel.svg)

**Figure 7.3.** A, B, and C take 2, 5, and 3 seconds: serial they cost 10 seconds, in parallel 8 — the saving is capped by the critical path, and A leaves an idle waiting gap.

Look at the numbers and notice two things. First, **the critical path is a property of the plan, not of the workforce**. If the critical path is long, the fix is to shorten the plan — split a slow step, remove an unnecessary dependency — not to add workers. Second, **failure changes the arithmetic**.

If $A$ fails, $C$ is blocked even if $B$ succeeds: the critical path does not complete, and the makespan is not $8$ seconds but undefined, because the plan never finishes. Section 9 returns to failure propagation, because a schedule that assumes every step succeeds is a schedule that has not met production yet.

<a name="chapter-section-7"></a>

## 7. The cost of scanning: what the simple scheduler pays

The scheduler in Section 4 is simple and correct. It is also slow at scale, and the reason is visible in one line: every pass rescans every pending task to find the ready ones. Count the work.

Take a chain of $N$ tasks, where $N$ is the number of tasks and each task depends on the one before it. The first pass scans $N$ pending tasks and emits one. The second pass scans $N - 1$. The third scans $N - 2$. The last pass scans $1$. The total number of dependency checks is the sum $N + (N - 1) + \ldots + 1$, which has a closed form:

$$\text{checks} = \frac{N(N + 1)}{2}$$

Here $\text{checks}$ is the total number of "is this task ready" tests and $N$ is the number of tasks. The sum grows quadratically: doubling $N$ roughly quadruples the checks. An instrumented copy of the scheduler, counting each subset test, confirms the formula exactly:

| Chain length $N$ | Dependency checks | $\frac{N(N+1)}{2}$ |
|---:|---:|---:|
| 10 | 55 | 55 |
| 50 | 1,275 | 1,275 |
| 100 | 5,050 | 5,050 |
| 200 | 20,100 | 20,100 |
| 400 | 80,200 | 80,200 |

The same count holds for a wide graph: 100 independent tasks also take 5,050 checks, because the scheduler rescans the shrinking pending set on every pass regardless of the graph's shape. The shape does not matter. The rescanning does.

Wall-clock time follows the same curve. Running the unmodified reference scheduler on chains, median of five runs each:

| Chain length $N$ | Median time |
|---:|---:|
| 100 | 0.47 ms |
| 200 | 1.56 ms |
| 400 | 6.97 ms |
| 800 | 20.06 ms |

Doubling $N$ from 100 to 200 multiplies the time by about $3.3$; from 200 to 400 by about $4.5$; from 400 to 800 by about $2.9$. That is roughly the factor of $4$ that quadratic growth predicts, with measurement noise on top. These are teaching-machine timings, not production benchmarks — the absolute milliseconds depend on the machine — but the shape of the curve is the point: the work grows with the square of the plan size.

The fix is the standard one, and it is worth stating precisely. Kahn's algorithm with adjacency lists and a heap costs $O(E + V \log V)$, where $V$ is the number of tasks, $E$ is the number of dependency edges, and the $V \log V$ term is the cost of repeatedly taking the smallest ready task from the heap.

Each edge is processed once, when its source task finishes, instead of being rechecked on every pass. The reference scheduler's loose worst-case bound is $O(V^2 + VE)$: the $V^2$ comes from rescanning, and the $VE$ comes from re-testing subset membership against dependency sets on every pass.

> **Key idea.** The teaching scheduler trades speed for clarity: rescan everything, every time, and the code stays twelve lines. Production trades clarity for speed: maintain the ready set incrementally, and pay for it with more code. The trade is worth making only when plans get large — and "large" here means hundreds of tasks, not dozens.

Notice the pattern across Sections 6 and 7. Both are the same kind of argument: a small per-step cost, repeated across a plan, becomes a structural problem. The response is also the same in both cases: do not just try harder. Change the structure — shorter critical paths, incremental ready sets, bounded workers. That is what agent engineering is.

<a name="chapter-section-8"></a>

## 8. Five patterns, and when each one fits

Most real workflows are built from five patterns. Learn to recognize them, because naming the pattern is the fastest way to see what can go wrong with it.

- **Chaining.** Step $A$ runs, then step $B$, then step $C$. Each step's output feeds the next step's input. Chaining fits when the steps genuinely depend on each other. Its weakness is compounding error: a mistake in step $A$ flows into every step after it, and Lesson 06's reliability arithmetic applies unchanged.
- **Routing.** A condition picks one branch: a billing question goes down the billing path, a shipping question down the shipping path. Routing fits when the task type is clear before the work starts. Its weakness is the classifier: route wrong, and the right specialist never sees the task. The route decision is worth testing on its own, with its own accuracy numbers.
- **Parallel fan-out.** Independent steps run at the same time, and their results are combined afterwards. Fan-out fits when the steps are truly independent and the combination is well defined. Its weakness is the combination step: merging three partial results can be harder than producing any one of them, and if two steps write to the same record, the fan-out is a race, not a speedup.
- **Evaluator–reviser.** One step drafts, another critiques, and the draft is revised. This fits when quality matters more than speed and the critique is checkable — a draft answer checked against a retrieved document, for example. Its weakness is the loop: a reviser that always finds something to fix will revise forever, so the pattern needs a stopping rule, usually a fixed number of rounds or a "good enough" threshold.
- **Orchestrator–worker.** A planner splits the task, workers execute the pieces, and the orchestrator combines the results. This fits when the split is natural and the pieces are independent. Its weakness is the planner: a bad split produces pieces that cannot be combined, and the orchestrator has no way to know until the workers have already run.

The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Prefer the simplest workflow that fits the task structure. Chaining before routing, routing before fan-out, fan-out before orchestrator–worker. Add dynamic choice only when the task feedback requires it, and add a second decision-maker only when one demonstrably cannot do the job.

The common failure is the reverse: reaching for an orchestrator and a fleet of workers to solve a problem that one chain handles cleanly. Each additional pattern adds cost, latency, and failure surfaces. A refund that needs five steps in a fixed order does not need a committee. If you find yourself designing a multi-agent system for a task you could describe in a paragraph, stop and write the workflow first. Lesson 12 returns to this, with the numbers.

<a name="chapter-section-9"></a>

## 9. Planning is not proof

A planner proposes a plan. The plan is a list of steps and dependencies. Three things people routinely believe about plans are false, and each one costs real money when it is believed in production.

**A plan is not a permission.** Listing a step called `refund_customer` in a plan does not authorize the refund. Authorization comes from the user and from the runtime's permission checks, which run at execution time, not at plan time. A model that can propose plans can propose a plan containing any step it can name — including steps it must never execute. The runtime must check each step's authority separately when the step runs. Lesson 16, on security, makes this precise.

**A plan is not a proof of feasibility.** A plan can be topologically perfect and still impossible to run: a step can name a tool that does not exist, a step can require data that no earlier step produces, and a step can depend on a service that is down.

The scheduler checks the graph. It does not check tool access, data flow, or service health. Those checks belong in a validation step before execution, and a plan that skips validation is a plan that discovers its problems at run time, one failure at a time.

**A plan is not a proof of completion.** If step $A$ fails, every step that depends on $A$ is blocked — not complete, not skipped, blocked. In the refund example, if `fetch_order` fails, `policy` cannot run, `decide` cannot run, and `notify` cannot run, even though `fetch_profile` succeeded. The independent branch finished; the dependent chain did not.

The correct final state for the blocked steps is "blocked", and the runtime must report it as such rather than claiming the task succeeded or silently dropping the remaining work. A failed prerequisite blocks its descendants, and the report must say so.

What does production add, then? Four things, in order of importance:

- **Validation before execution:** node IDs exist, dependencies exist, the graph has no cycles, and every step's tool is available and authorized. The teaching scheduler does the first two and the cycle check; production adds the tool and authorization checks.
- **Failure propagation:** a failed step marks its descendants blocked, lets independent branches finish when policy permits, and records exactly which steps never ran and why.
- **Persistence for recovery:** completed node IDs are written to durable storage as they finish, so a crash resumes from the last completed step instead of restarting the whole plan. This is Lesson 13's territory.
- **Bounded parallelism:** independent steps run on a capped pool of workers, with shared resource limits, so a wide fan-out cannot exhaust the system's connections, memory, or budget.

> **Common mistake.** Treating a model-generated plan as validated because it looks reasonable. A fluent plan is not a correct plan. The validation in Section 5 — unknown dependencies, cycles — is the minimum. A plan that has not been checked against the actual tools and the actual permissions has not been checked at all.

<a name="chapter-section-10"></a>

## 10. Workflow, agent, and the line between them

Lesson 06 drew a line between a workflow, an agent, and a harness. Now that you have seen a scheduler working, that line is worth drawing again, because planning sits exactly on it.

A **workflow** specifies its major paths in code. The refund plan above is a workflow: five steps, fixed dependencies, no decisions at run time. It is predictable, testable, and cheap. Its weakness is the one from Section 1: when the branching grows beyond what anyone can enumerate, the code becomes a maze of conditions that nobody can maintain.

An **agent** gives the next-step decision to a policy. The code owns the state, the permissions, and the stopping; the policy owns the choice. Agents handle branching that nobody enumerated, because the branching is decided at run time. Their weakness is everything in Lesson 06: a policy can propose nonsense, loop forever, fail silently, and compound errors across a long horizon.

A **planner** is the middle ground, and it is also the trap. A planner proposes a workflow at run time, and then a workflow executes it. That composition inherits both sides' failure modes: the plan can be wrong in all the ways Section 9 lists, and the execution can fail in all the ways Lesson 06 lists.

The composition is worth it only when the task structure genuinely varies from one request to the next — when no single fixed workflow covers the cases. If one fixed workflow covers 95% of requests, write the workflow and route the other 5% to a human or to a separate path. Do not pay for a planner to rediscover the same five steps on every request.

A **harness** is everything around the plan and the loop: durable state, recovery from crashes, budgets, evaluation, logging. It is the difference between a scheduler that works on your laptop and a scheduler you can deploy. The harness is not glamorous, and it is where most of the real engineering goes. Lesson 13 is about the harness.

![Harness, workflow, agent loop, planner layers](../../docs/diagrams/textbook/07-layers.svg)

**Figure 7.4.** The harness holds up the workflow and the agent loop, while the planner drops a plan down into the workflow — the plan flows down, never up.

The decision rule, restated for this chapter:

> **Key idea.** Start with the simplest verifiable workflow. Add a planner only when the task structure varies too much to fix in code. Add dynamic choice only when task feedback requires it. Add a second agent only when one agent demonstrably cannot do the job.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real money.

> **Misunderstanding 1 — "A plan that schedules is a plan that works."** No. The scheduler checks order, not feasibility. A plan can schedule perfectly and still name tools that do not exist, require data nobody produces, or depend on a service that is down. Scheduling is one check. Validation is the rest.

> **Misunderstanding 2 — "Parallel execution always helps."** No. Parallel execution helps only up to the critical path, and Section 6 showed the limit: a plan with a 7-second critical path cannot finish in less than 7 seconds, however many workers you add. Worse, parallel steps that share a resource can slow each other down. Measure the critical path before adding workers.

> **Misunderstanding 3 — "A cycle is a rare edge case."** No. Cycles are the normal failure mode of model-generated plans. A model that proposes steps freely will eventually propose two steps that depend on each other, because nothing in free text prevents it. Cycle rejection is not an edge case; it is the first line of defense for any planner.

> **Misunderstanding 4 — "Alphabetical order is arbitrary."** No. Deterministic tie-breaking is what makes a schedule reproducible, testable, and debuggable. A scheduler that picks a different valid order on every run is a scheduler whose failures cannot be reproduced. The alphabetical rule is not about the alphabet. It is about getting the same answer twice.

> **Misunderstanding 5 — "If one branch succeeds, the task partly succeeded."** No. Success is defined by the task, not by the branch count. If the refund decision never ran because its prerequisite failed, the task did not "partly succeed" — it did not complete, and the report must say which steps are blocked and why. Partial progress is a fact to report, not a success to claim.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of tracing a scheduler by hand before trusting it.

### Q1 · Beginner: trace a diamond

**Question.** Order the tasks in `{"a": ["b", "c"], "b": ["d"], "c": ["d"], "d": []}`. Which task comes first, and why does `b` come before `c`?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Start with nothing done. The ready set is the tasks with no dependencies: only `d`. Emit `d`. Now `b` and `c` both become ready, because their only dependency, `d`, is done. The scheduler picks the alphabetically first, `b`. Emit `b`. Then `c` is the only ready task; emit it. Now `a` is ready, because both `b` and `c` are done. Emit `a`.

**Answer.** `["d", "b", "c", "a"]`. `d` comes first because it is the only task with no dependencies. `b` comes before `c` because the scheduler breaks ties alphabetically, and `b` sorts before `c`.

**What this teaches.** The order is fully determined by two rules: a task runs only after its dependencies, and ties break alphabetically. There is no hidden state and no randomness. If your implementation returns a different order for this graph, one of the two rules is wrong.

</details>

### Q2 · Calculation: critical path and speedup

**Question.** Tasks $A$ and $B$ are independent and take $2$ and $3$ seconds; task $C$ takes $4$ seconds and depends on both. What is the critical path with unlimited workers, and what is the speedup over serial execution?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The serial time is the sum: $T_{\text{serial}} = 2 + 3 + 4 = 9$ seconds. The two chains are $A$ then $C$, taking $2 + 4 = 6$ seconds, and $B$ then $C$, taking $3 + 4 = 7$ seconds. The critical path is the longer chain: $T_{\text{parallel}} = \max(6, 7) = 7$ seconds. The speedup is $S = \frac{T_{\text{serial}}}{T_{\text{parallel}}} = \frac{9}{7} \approx 1.29$.

**Answer.** Critical path $7$ seconds; serial $9$ seconds; speedup about $1.29$.

**What this teaches.** The critical path, not the worker count, sets the limit. If $A$ fails, $C$ is blocked even if $B$ succeeds — the plan does not finish in $7$ seconds, it does not finish at all. A missing dependency or a cycle is a plan error, not a reason to execute the remaining nodes blindly.

</details>

### Q3 · Coding: implement and test failure exits

**Question.** Add tests for an unknown dependency, a cycle, and the empty graph.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The trick to testing "this must not happen" is to assert on the exception, not on the output. An unknown dependency and a cycle must both raise `ValueError`, and they must raise it before anything is emitted — which you can check by calling the scheduler on a graph where the bad case is the only content. The empty graph is the boundary case: it must return `[]`, not raise, because a plan with no tasks is valid, just empty.

```python
def test_unknown_dependency():
    try:
        order_tasks({"a": ["missing"]})
    except ValueError as exc:
        assert "unknown dependency" in str(exc)
    else:
        raise AssertionError("expected ValueError")

def test_cycle():
    for g in ({"a": ["b"], "b": ["a"]}, {"a": ["a"]}):
        try:
            order_tasks(g)
        except ValueError as exc:
            assert "cycle" in str(exc)
        else:
            raise AssertionError("expected ValueError")

def test_empty_graph():
    assert order_tasks({}) == []
    assert order_tasks({"only": []}) == ["only"]
```

Trace the cycle test: `{"a": ["a"]}` is a self-loop. The dependency `a` exists, so the unknown-dependency check passes. Then the loop finds no ready task — `a` depends on `a`, which is not done — and raises `ValueError("cycle")`. The self-loop is the smallest possible cycle, and it is the case most often forgotten.

**What this teaches.** Negative tests are as important as positive ones, and the `else` clause on each `try` turns "nothing happened" into a failure, which is exactly what a negative test must do. Boundary cases — the empty graph, the single task, the self-loop — are where schedulers break, so test them first.

</details>

### Q4 · Intermediate: bounded parallel execution

**Question.** Extend the scheduler to run independent tasks in parallel with a capped pool of workers, and say what happens when one task fails.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference design.** Keep the ordering logic unchanged: the ready set is still computed the same way. The change is in the execution layer, not the scheduler. Submit every ready task to a pool of at most $W$ workers, where $W$ is the worker cap. When a task finishes, recompute the ready set and submit newly ready tasks until the pool is full or nothing is ready. Record each task's outcome as SUCCEEDED or FAILED.

When a task fails, mark every task that depends on it — directly or transitively — as BLOCKED, and never submit them. Let independent branches finish when policy permits: a branch that does not depend on the failed task can still run to completion. Persist completed task IDs to durable storage as they finish, so a crash resumes from the last completed step.

Tune the worker cap on frozen fixtures: a chain (no parallelism possible), a wide fan-out (parallelism helps), and a mixed graph. Measure makespan against the critical-path lower bound from Section 6, and count dependency violations — a task that started before its dependency finished is a correctness failure, not a performance number. Report both.

**Limits.** This design is a reference, not a claim that the extension was implemented or measured. Simulated timings are not production measurements: real tasks have variable durations, shared resource limits, and partial failures that a frozen fixture cannot show.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that a planner plus scheduler improves on a fixed workflow?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze a task suite that covers chains, diamonds, wide fan-outs, cycles, missing dependencies, and a task whose prerequisite fails mid-run. For each task, record the expected final state, the allowed tools, and the budgets. Run the fixed workflow and the planner-generated plan through the same scheduler, on the same tasks, with the same worker cap. Report state success — whether the environment actually reached the required state — the dependency-violation count, the makespan against the critical-path bound, and the number of blocked tasks with their causes.

For stochastic planners, use paired tasks and record model versions and seeds, so that the comparison measures the planner rather than the luck of a particular sample. Compare serial and parallel makespan and dependency violations on identical DAGs. Prefer the fixed workflow when it is sufficient; enable the planner only when the task structure varies.

**Limits.** Frozen suites establish mechanism behavior, not live-model quality. A planner that is perfect on deterministic fixtures can still propose invalid plans on real requests with ambiguous requirements. Production requires online evaluation against service-level objectives — none of which a frozen suite can provide. State these limits in the report, alongside the results.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

A workflow fixes its steps and their dependencies in code; a planner proposes that decomposition, and the runtime must verify it before trusting it. A DAG says what must happen before what, and a topological order is the execution order that respects it — deterministic when ties break alphabetically, impossible when the graph has a cycle.

The scheduler validates before it executes: unknown dependencies and cycles are rejected before a single task runs. Time obeys the critical path: no workforce can beat the longest chain, and the makespan is bounded below by the maximum of the critical path and the total work divided by the worker count.

The teaching scheduler rescans everything on every pass, so its work grows quadratically, and production replaces it with an incremental ready set. And a plan is a proposal, not a permission, not a proof of feasibility, and not a proof of completion — a failed prerequisite blocks its descendants, and the report must say so.

**Self-check.** Can you explain the inputs, the state, the outputs, and the failure exits without naming a framework? Can you compute a critical path and a speedup by hand, and say why adding workers past the critical path changes nothing? Can you write a new assertion, add it to the tests, and show it failing on an incorrect implementation?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 07-workflows-planning --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into critical paths, replanning after failure, and a layered research experiment. Lesson 08 turns to context engineering — what the loop remembers, and what remembering costs.
