# Surviving the crash in the middle

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** L4 · **Suggested time:** 60–120 min with the exercises · **Prerequisites:** Lessons 06 (agent loop) and 07 (workflows and planning), especially the state machine view of a run

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have a working checkpointed runner and a concrete sense of what a crash costs. Second pass: Sections 5–9, then run the extension in [DEEP_DIVE.md](DEEP_DIVE.md) and change one variable at a time. The mathematics in Sections 7 and 8 is the reason the code in Section 4 looks the way it does. Read them in that order and the prefix check will feel earned rather than imposed.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. The pipeline that died on step two](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the checkpointed runner](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: the ambiguity window](#chapter-section-6)
- [7. From code to checkpoint algebra](#chapter-section-7)
- [8. The mathematics of crashing](#chapter-section-8)
- [9. The cost of remembering, and of starting over](#chapter-section-9)
- [10. Checkpoint, log, snapshot](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. The pipeline that died on step two

An order has three steps: validate, charge, and send a receipt. The saved state shows validation and a receipt but no charge. Can it resume?

![Three-panel example: Valid prefix — Only validation is saved — Resume at the charge / Gap in the log — Validation plus receipt — A receipt cannot skip the charge / Recovery decision — Reject this checkpoint — Reconcile before running anything](../../docs/diagrams/textbook/27-mobile-example.svg)
**Figure 27.1.** Reconcile before running anything.

Imagine a three-stage pipeline. Step one parses a document. Step two cleans the parsed data. Step three writes the result to a database. The pipeline runs for forty minutes, and then, on step two, the process crashes — out of memory, a lost network connection, a machine that simply stops.

What happens next decides whether the last forty minutes were work or waste. Without checkpoints, the answer is waste: the restart begins at step one, re-parses the document, and re-runs everything, because nothing records what already finished. Worse, if step three had already written to the database before the crash, the restart may write it again — a duplicate charge, a duplicate booking, a duplicate message — because nothing records what already happened outside the process either.

A **checkpoint** is the fix, and it is smaller than the problem sounds. After each step succeeds, the runner records the step's result in durable state. A restart loads that state, skips the steps that already finished, and resumes from the first unfinished step. The completed work is not repeated. The unfinished work is not assumed done. That is the whole mechanism: a durable prefix of execution, and a runner that trusts the prefix and nothing else.

> **Key idea.** A checkpoint is a durable record of progress, not proof of remote side effects. It says "this step's result is stored", never "this step's effect definitely happened". If you remember one sentence from this chapter, remember that one.

The rest of this chapter is the engineering that makes that sentence true: how the prefix is validated, what happens when a crash lands between an effect and its checkpoint, why steps must be given stable names, and how much checkpointing costs.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any code, there are five words. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and every later section will feel mysterious.

### step

A step is one named unit of work: a pair $(\text{name}, \text{fn})$, where $\text{name}$ is a stable string identifying the step and $\text{fn}$ is a function that computes the step's result from the results of the steps before it. Steps run in a fixed order, and the order is part of the contract. A step that runs twice with the same inputs must be safe to run twice — or the system must guarantee it never runs twice.

### checkpoint

A checkpoint is the durable state after some prefix of the steps has completed: a mapping from step names to their results. It is written after a step succeeds, never before, and never during. A checkpoint that claims a step is done when it is not is worse than no checkpoint at all, because the restart will trust it.

### prefix

A prefix is the set of completed steps, and it must always be an initial segment of the step list: steps $1$ through $k$ complete, steps $k+1$ onward untouched, for some $k$. A state that claims step 3 is done while step 2 is missing is not a prefix. It is corruption, and the runner must refuse it.

### idempotent

An operation is idempotent if running it twice has the same effect as running it once. Adding a result to a checkpoint is idempotent. Charging a customer is not. A step whose effect is not idempotent needs an identity — a stable operation ID — so that a retry can be recognized as a retry rather than a new operation.

### reconciliation

Reconciliation is the act of checking what actually happened after an uncertain outcome: asking the remote service, by a stable receipt or operation ID, whether the effect took place. It is the only honest response to a crash whose effect is unknown, and it is the alternative to blindly retrying and risking a duplicate.

![A crashed step phones the remote service and asks by operation ID op-7 whether the effect happened; the service answers yes, no, or unknown](../../docs/diagrams/textbook/27-reconcile-call.svg)
**Figure 27.2.** A crashed step phones the remote service and asks by operation ID op-7 whether the effect happened; the service answers yes, no, or unknown — mark done, safe to run, or report unknown.

Notice what is missing from these definitions. There is no mention of a database, a file system, or a distributed log. That is deliberate. Checkpointing is a state idea, not an infrastructure idea. You can understand all of it with a Python dictionary standing in for the durable store, no disk, no server, no account. That is exactly what this chapter does.

One more distinction, because it prevents a common confusion later: **persisting after success** and **persisting before execution** are not two flavors of the same thing. Persisting before execution records intent: "I am about to do this." Persisting after success records completion: "this is done." Only the second one can be trusted as a record of progress. A checkpoint written before the step runs is a promise the crash may break. Section 6 makes this precise.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us watch a two-step run crash and resume. Step `'a'` returns $7$. Step `'b'` crashes. The runner is called again with the same state. Here is the whole run, measured by running the reference code:

```python
s = {}
def first(_): calls.append(1); return 7
def fail(_): raise RuntimeError('crash')

execute([('a', first), ('b', fail)], s)   # raises RuntimeError: crash
# s is now {'a': 7}; calls is [1]

execute([('a', first), ('b', lambda x: x['a'] + 1)], s)
# -> {'a': 7, 'b': 8}; calls is still [1]
```

Walk through it slowly, because every later section refers back to this trace.

| Call | State before | Step `'a'` | Step `'b'` | State after | `calls` |
|---|---|---|---|---|---|
| 1 | `{}` | runs, returns $7$ | runs, raises | `{'a': 7}` | `[1, 1]` |
| 2 | `{'a': 7}` | skipped | runs, returns $8$ | `{'a': 7, 'b': 8}` | `[1, 1]` |

Three things in this table deserve attention.

First, **the crash left a valid checkpoint behind**. After the first call raised, the state held `{'a': 7}` — step `'a'`'s result, recorded because step `'a'` succeeded. The failed step `'b'` recorded nothing. The state after a crash is exactly the prefix of steps that completed. That is the invariant the whole chapter defends.

Second, **the resume did not re-run step `'a'`**. The `calls` list is `[1]` after both calls: step `'a'` ran exactly once, in the first call, and the second call added nothing to the list. That is the test's own assertion — `calls == [1]` — and it is the entire value of the checkpoint: forty minutes of parsing, not repeated. Note what the list does not show: step `'b'`'s failing version appends nothing, so the list counts only `'a'` executions, which is exactly the count that proves the skip.

Third, **the resumed step sees the checkpointed result**. The lambda receives the state `{'a': 7}` and computes `x['a'] + 1`, which is $8$. A step's function receives a copy of all prior results, so each step builds on the durable work of the steps before it. A step that ignored its inputs could not be resumed correctly, because its result would depend on something the checkpoint does not hold.

Now the three-stage version of the same run, measured. A pipeline with steps `'s1'`, `'s2'`, `'s3'` crashes on `'s2'`:

```python
# after the crash: state {'s1': 'parsed'}, log ['s1', 's2']
# after the resume: state {'s1': 'parsed', 's2': 'parsed-cleaned',
#                          's3': 'parsed-cleaned-done'}
# log after the resume: ['s1', 's2', 's2-retry', 's3']
```

The crash cost exactly one step: `'s2'` ran, failed, and ran again. `'s1'` ran once. `'s3'` ran once, after the recovery. The log is the receipt: four entries, one per actual execution, and `'s1'` appears exactly once.

<a name="chapter-section-4"></a>

## 4. Building the checkpointed runner

Here is the complete runner. It is nine lines long, and you should read every one of them, because there is nothing else hiding behind it — no database, no log, no hidden state.

```python
import copy
def execute(steps,state):
    names=[n for n,_ in steps]
    if len(set(names))!=len(names): raise ValueError('duplicate step')
    if list(state)!=names[:len(state)]: raise ValueError('invalid checkpoint prefix')
    for name,fn in steps:
        if name not in state: state[name]=fn(copy.deepcopy(state))
    return copy.deepcopy(state)
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

`names=[n for n,_ in steps]` collects the step names in order. The names are the identity of the plan: two steps with the same name are the same step, and the runner refuses to guess which one you meant.

`if len(set(names))!=len(names): raise ValueError('duplicate step')` rejects a plan with a repeated name. Duplicate names would make the checkpoint ambiguous: if the state holds `'a'`, which `'a'` produced it? The check runs before any step executes, so a bad plan fails fast with nothing half-done. Validation before execution, always.

`if list(state)!=names[:len(state)]: raise ValueError('invalid checkpoint prefix')` is the prefix check, and it is the most important line in the function. It says: the keys of the state, in order, must equal the first $k$ step names, where $k$ is the number of completed steps. A state `{'b': 2}` against steps `[('a', ...)]` fails, measured, because `'b'` is not a prefix of `['a']`.

A state `{'a': 7, 'c': 9}` against steps `[('a', ...), ('b', ...), ('c', ...)]` would fail too, because step `'b'` is missing from the middle. The check turns a corrupt checkpoint into a loud error instead of a silent wrong resume.

`for name,fn in steps:` walks the plan in order. `if name not in state: state[name]=fn(copy.deepcopy(state))` is the resume logic: a step already in the state is skipped, and a step not yet in the state runs — receiving a deep copy of the current state — and its result is stored only after the function returns successfully.

If `fn` raises, the assignment never happens, and the state keeps exactly the prefix that completed. That ordering — compute, then store — is what makes the checkpoint honest. Storing before computing would claim success for work that never finished.

`return copy.deepcopy(state)` returns a deep copy of the final state, not the state itself. Measured: mutating a nested value in the returned copy leaves the stored state untouched. The caller gets its own object to inspect or pass on, and the runner's record cannot be corrupted through the return value. Copying is hygiene, and the test pins the analogous property for the input in the compaction chapter.

### What this code is not

This is not a durable store. The `state` here is a Python dictionary in memory: a real crash of the process would destroy it along with everything else. Durability in production means writing the state to disk — a file, a database — with an atomic write, so that a crash cannot leave a half-written checkpoint behind.

This is not a distributed system: two processes sharing one dictionary is not two processes at all. And this is not a reconciliation engine: if a step's external effect happened but its checkpoint did not, this runner will re-run the step, and only an idempotent operation or a reconciliation check can make that safe. Section 6 is entirely about that gap.

That spareness is the point. When you later use a real checkpointed runner, it will do many things at once: persist atomically, version the state schema, assign operation IDs, reconcile unknown effects. Each of those features will be easier to understand because you have already seen the nine lines underneath. Durability adds persistence. It does not change the prefix rule.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A runner that only works when nothing crashes is a demo. The interesting part of the design is the failure exits, because a long-running task meets far more crashes and corrupt states in production than clean runs. There are four failure modes in this chapter, and one silent danger outside the code.

**Duplicate step names.** Two steps named `'a'` make the checkpoint ambiguous: if the state holds `'a'`, which `'a'` produced it? The runner rejects the plan with `ValueError('duplicate step')` before any step executes, measured. A bad plan fails fast with nothing half-done. The alternative — letting the second `'a'` silently overwrite the first's result — would make the checkpoint lie about which work completed.

**Invalid checkpoint prefix.** A state whose keys are not an initial segment of the step list is refused with `ValueError('invalid checkpoint prefix')`. Measured: `execute([('a', first)], {'b': 2})` raises, because `'b'` is not a prefix of `['a']`. This check is what stands between a corrupt checkpoint and a silent wrong resume.

Without it, a runner loading a state from a different plan — an old version of the pipeline, a typo in a step name — would skip steps that never ran and run steps whose inputs never existed. The prefix check turns that into a loud error at load time.

**A step that raises.** If a step function raises, the assignment never happens, and the state keeps exactly the prefix that completed. Measured: after the crash, the state is `{'a': 7}` — step `'a'` recorded, step `'b'` absent. The exception propagates to the caller, who decides whether to retry, alert, or abandon.

The base lab does not catch it, classify it, or retry it. That is a deliberate teaching choice: the lab isolates the checkpoint logic, and error classification is a separate concern. But do not mistake the teaching choice for a production design. In production, failures have kinds, and the kind decides the response.

A transient error deserves a retry. A permanent error deserves a stop. A timeout after a write is the worst kind of all, and it is the subject of the next section.

**A crash between the effect and the checkpoint.** This is the silent danger, and it is the most important failure mode in the chapter. Consider a step that charges a customer and then records its result. The charge succeeds. The process crashes before the checkpoint is written. The restart loads the checkpoint, sees the step as not done, and runs it again — charging the customer twice.

The checkpoint is correct about the local state and wrong about the world, because the local state and the remote state are two separate consistency domains. The runner cannot fix this by itself. It needs idempotent operations — the same operation ID, retried, charges once — or reconciliation — asking the service, by the original operation ID, whether the charge already happened. Section 6 works through the exact case.

> **Common mistake.** Treating the checkpoint as proof that the remote effect happened. A checkpoint proves that a result was recorded locally. It proves nothing about the remote service. If a user asked for a change in a database, the checkpoint entry "step done" does not establish that the database changed. The remote state must be verified independently, by receipt or by query. Text in a checkpoint is not an effect.

One more detail deserves a second look: the runner hands each step a deep copy of the state, and returns a deep copy at the end. The copy protects the runner's record from a step that mutates its inputs — a step that rewrote a prior result would corrupt the checkpoint for every later step.

But be precise about what the copy does and does not do. It protects the local record. It does not provide durability, it does not make the step idempotent, and it does not survive a process crash. Copying is hygiene, not persistence.

<a name="chapter-section-6"></a>

## 6. The hard question: the ambiguity window

So far every crash has landed neatly between steps: one step finished, the next had not started. Real crashes are not so kind. They land inside a step — after the external effect, before the checkpoint. The question this section answers is: when the restart can only see "pending", what is it allowed to do?

Consider the exact case from the editorial material. The checkpoint says step 3 is pending. The remote effect succeeded, but the response was lost. The restart can only see pending. Should it issue a new operation ID?

No. Reconcile by the original ID. If the service supports deduplication, retry with the same identity and the same parameters. Otherwise return unknown. A local checkpoint and remote state are two separate consistency domains, and a new ID would create a second operation the service cannot recognize as a retry.

Work through the timeline, because the window is small and the consequences are large:

| Moment | Local checkpoint | Remote service | Restart's view |
|---|---|---|---|
| 1 | step 3 not started | nothing | not done |
| 2 | step 3 not started | effect applied | not done |
| 3 | crash | effect applied | — |
| 4 | step 3 pending | effect applied | not done |

At moment 4, the restart sees "not done" and the truth is "done". The restart cannot distinguish moment 4 from moment 1 — in both cases the checkpoint says the same thing. That indistinguishability is the ambiguity window, and it is the reason the chapter's rule is "update state only after success": the rule narrows the window to the gap between the effect and the checkpoint write, but it cannot close it. The window is a fact of distributed systems, not a bug in the runner.

![Four frames: not started with nothing done; effect applied while the checkpoint still says not started; the crash; restart sees not done while the truth is done. Moments 1 and 4 are circled](../../docs/diagrams/textbook/27-four-moments.svg)
**Figure 27.3.** The ambiguity window in four frames: moment 1 not started, nothing done; moment 2 effect applied while the checkpoint still says not started; moment 3 the crash; moment 4 the restart sees not done while the truth is done. Moments 1 and 4 are circled: the restart cannot tell them apart.

Three responses are available, and only two of them are honest.

**Reconcile, then decide.** Ask the service, using the original operation ID, whether the effect happened. If yes, record the step as done and move on. If no, run the step. If the service cannot answer, the step's outcome is unknown, and the runner must say so. This is the correct response, and it requires the service to support idempotency keys or receipts. Design your steps to carry stable operation IDs from the start, because adding them after the first duplicate charge is too late.

**Retry with the same ID.** If the service deduplicates on operation ID, reissuing the same ID with the same parameters is safe: the service recognizes the retry and returns the original result instead of applying the effect twice. This is the practical form of reconciliation, and it is why operation IDs must be stable across restarts — generated once, stored in the checkpoint as a pending record, and reused on retry.

**Retry with a new ID, or blindly.** This is the dishonest response. A new ID makes the retry indistinguishable from a new operation, and the effect happens twice. A blind retry without any ID is the same mistake with less paperwork. Both convert an unknown outcome into a duplicate effect, and the duplicate is discovered by the customer, not by the system.

> **Key idea.** A checkpoint written before the effect risks omission if treated as complete; a checkpoint written after the effect risks duplication. Persist intent plus a stable effect ID, and reconcile on recovery. The pending state is not a failure — it is the honest record of "we do not know", and it must be a first-class state, not an absence.

This is also why the deep dive insists on checkpointing an unfinished operation with an explicit pending state. A checkpoint with only completed steps has no place to put "step 3 started but its outcome is unknown". The pending record — step name, operation ID, parameters, start time — is what makes reconciliation possible. Without it, the restart has nothing to reconcile with.

<a name="chapter-section-7"></a>

## 7. From code to checkpoint algebra

Up to now we have talked about the runner as code. It is useful to step back and describe it as algebra, because the algebra makes the design's promises explicit — and explicit promises can be tested.

The state after $k$ completed steps is a mapping from the first $k$ names to their results. Write the step list as $n_1, n_2, \ldots, n_m$, where $m$ is the total number of steps. The prefix invariant is:

$$\text{keys}(\text{state}) = (n_1, n_2, \ldots, n_k) \quad \text{for some } k \leq m$$

Here $\text{keys}(\text{state})$ is the ordered list of keys in the state, $(n_1, \ldots, n_k)$ is the first $k$ step names, and $k$ is the number of completed steps. The formula says the state always holds an initial segment of the plan — never a middle, never a step from a different plan, never a duplicate. The prefix check in the code is exactly this formula, evaluated as `list(state) == names[:len(state)]`.

The resume rule is a second formula, just as short. Let $C$ be the set of completed step names. Then:

$$\text{run}(n_i) \iff n_i \notin C$$

Here $\text{run}(n_i)$ means step $n_i$ executes, and $C$ is the set of names already in the state. A step runs if and only if it is not in the checkpoint. There is no "run it again just in case". The checkpoint is trusted completely for completed steps, and the prefix check is what earns that trust.

The completed set is monotonic: once a step enters $C$, it never leaves. In symbols, if $C_t$ is the completed set at time $t$, then $C_{t+1} \supseteq C_t$, where $\supseteq$ reads as "is a superset of". Steps are only added, never removed. That monotonicity is what makes resume safe: a step skipped on the basis of the checkpoint will still be skipped by every later resume, because the checkpoint only grows.

![Conveyor: step 1 stamped, step 2 crashed, step 3 empty; resume on a fresh belt at step 2](../../docs/diagrams/textbook/27-checkpoint-conveyor.svg)

**Figure 27.4.** Step 1 is stamped, step 2 crashes with its effect unknown, step 3 is empty; resume carries the stamped card to a fresh belt starting at step 2.

A state machine with four states captures the lifecycle of one step: `NOT_STARTED`, `PENDING` (started, outcome unknown), `DONE` (result checkpointed), and `UNKNOWN_EFFECT` (effect may or may not have happened). The transitions are:

| Event | Transition | Invariant |
|---|---|---|
| Step succeeds, result stored | NOT_STARTED → DONE | Completed set only grows |
| Step raises before any effect | NOT_STARTED → NOT_STARTED | Nothing recorded; safe to retry |
| Crash after effect, before checkpoint | NOT_STARTED → UNKNOWN_EFFECT | Reconcile, never blindly retry |
| Reconciliation confirms effect | UNKNOWN_EFFECT → DONE | Record by original operation ID |
| Reconciliation confirms no effect | UNKNOWN_EFFECT → NOT_STARTED | Safe to run |
| Reconciliation cannot answer | UNKNOWN_EFFECT → UNKNOWN_EFFECT | Report unknown; do not guess |

Read the invariant column as a list of promises. Each one is a property you can write a test for. "Completed set only grows" is a test: run, crash, resume, assert no step ran twice. "Nothing recorded; safe to retry" is a test: a step that raises before any effect leaves the state unchanged. "Reconcile, never blindly retry" is a test with a fake service: crash after the effect, resume, assert the service was queried by operation ID before any second charge. The algebra turns good intentions into checkable facts.

Production needs one more piece the teaching runner lacks: a **state schema version**. A checkpoint written by version 1 of the pipeline may not be readable by version 2, which renamed a step or changed a result's shape. The checkpoint must carry its schema version, and the loader must refuse — or migrate — a version it does not understand. A checkpoint without a version is a time bomb: it works until the plan changes, and then it resumes wrong.

<a name="chapter-section-8"></a>

## 8. The mathematics of crashing

Everything so far has been about one crash. Now ask what happens when crashes are a property of the run, not an exception. The answer is a piece of arithmetic that explains why checkpoint frequency is a trade-off, not a virtue — and why checkpointing every step is not always the right answer.

Start with one run. Suppose each step crashes with probability $p$, where $p$ is the chance that a given step fails before its checkpoint is written, and steps fail independently — hold that assumption in mind, because we will come back to it. The probability that all $n$ steps succeed is:

$$P(\text{all succeed}) = (1 - p)^n$$

Here $P(\text{all succeed})$ is the probability that the whole run completes without a crash, $p$ is the per-step crash probability, and $n$ is the number of steps. Work it out for numbers you can feel. At $p = 0.01$ and $n = 10$, $P = 0.99^{10} \approx 0.904$ — nine runs in ten complete cleanly.

At $p = 0.01$ and $n = 100$, $P = 0.99^{100} \approx 0.366$ — two runs in three crash somewhere. At $p = 0.05$ and $n = 20$, $P = 0.95^{20} \approx 0.358$. The same per-step reliability, and the chance of a clean run collapses as the run gets longer.

This is the same exponential as Lesson 06's reliability curve, applied to crashes instead of errors — and it is the reason long tasks need checkpoints at all.

Now the checkpoint-frequency trade-off. Suppose checkpoints are written every $k$ steps instead of after every step, and a crash lands uniformly at random within an interval of $k$ steps. The expected number of steps to redo is:

$$E[\text{rework}] = \frac{k - 1}{2}$$

Here $E[\text{rework}]$ is the expected number of completed steps lost to a crash, and $k$ is the checkpoint interval. With $k = 1$ — a checkpoint after every step, the teaching runner's policy — $E[\text{rework}] = 0$: nothing completed is ever lost. With $k = 5$, $E[\text{rework}] = 2$ steps: a crash throws away two steps on average.

With $k = 10$, $E[\text{rework}] = 4.5$ steps. The cost of checkpointing less often is measured in rework, and the cost of checkpointing more often is measured in writes: a run of $n$ steps with interval $k$ performs $\frac{n}{k}$ checkpoint writes, where each write costs time, disk, and — for a large state — a full copy.

Now the assumptions, because they matter as much as the formulas. The derivation assumed crashes are independent across steps and uniformly distributed within an interval. Real crashes violate both: a bad machine crashes repeatedly, a bad step crashes every time it runs, and a crash during a checkpoint write can corrupt the checkpoint itself.

So $E[\text{rework}] = \frac{k-1}{2}$ is not a prediction of a real system's rework. Treat anyone who quotes it as one with suspicion. It is a teaching model, and its value is what it motivates: checkpoint after every step when steps are expensive and writes are cheap, checkpoint less often when writes are expensive, and never let the checkpoint interval exceed what you can afford to redo.

The deep dive's experiment — inject crashes at every transition, reload in a fresh process, and measure recovered versus lost progress — is the honest version of this formula.

The cost model for the runner itself is exact and worth stating. Each step receives a deep copy of the state, so if the state grows linearly with the number of completed steps, the total copying work across the run is quadratic — the same $O(H^2)$ pattern as Lesson 06's history copying, with $H$ steps instead of $H$ events.

The returned state is another deep copy. For a teaching lab that is fine. For production, pass steps a read-only view or a reference to immutable state, and checkpoint by writing only the new step's result rather than the whole state. The checkpoint write itself should be atomic — a write to a temporary file followed by a rename, or a single database transaction — so that a crash during the write leaves either the old checkpoint or the new one, never a mixture.

<a name="chapter-section-9"></a>

## 9. The cost of remembering, and of starting over

There are two costs in this chapter, and they pull in opposite directions. The cost of checkpointing is the cost of remembering. The cost of not checkpointing is the cost of starting over. This section prices both, so the trade-off can be made deliberately.

The remembering side is the write volume. A run of $n$ steps with a checkpoint after every step performs $n$ checkpoint writes. If each write copies the full state, and the state holds $k$ results after $k$ steps, the total copied data is the sum $1 + 2 + \ldots + n$, which is $\frac{n(n+1)}{2}$ result-copies — quadratic in the number of steps.

Measured on the teaching runner, the three-stage pipeline's resume returned a deep copy of a three-entry state, and the copy cost was trivial. At $n = 1{,}000$ steps with large results, the same policy would copy roughly $500{,}000$ result-entries across the run. The fix is incremental checkpointing: write only the new step's result, and let the durable store assemble the full state on load.

The prefix rule does not require the whole state to be rewritten; it requires the whole state to be recoverable.

The starting-over side is the rework. Without checkpoints, a crash at step $k$ of $n$ discards $k - 1$ completed steps, and the restart repeats them all. With checkpoints after every step, a crash discards nothing completed. The measured three-stage run shows the difference concretely: without a checkpoint, the crash on `'s2'` would have forced `'s1'` to run again — a second parse of the document. With the checkpoint, `'s1'` ran once, and the total executions were four: `'s1'`, `'s2'`, `'s2-retry'`, `'s3'`. One extra execution instead of a full restart.

Notice the pattern across Sections 8 and 9. Both are the same kind of argument: a small per-step cost, repeated across a long run, becomes a structural problem. The response is also the same in both cases: do not just try harder. Change the structure — checkpoint incrementally, carry stable operation IDs, reconcile unknown effects, version the state schema. That is what harness engineering is.

<a name="chapter-section-10"></a>

## 10. Checkpoint, log, snapshot

Checkpointing is one of three ways to make a run resumable, and choosing between them is the first design decision in any long-running system. Each one trades something away, and the trade is worth naming before you commit to it.

**Checkpoint** records the state after a prefix of steps, as this chapter does. Its strength is simplicity: the state is the plan's progress, the resume rule is one comparison, and the storage is one record per run. Its weakness is granularity: it records results, not the events that produced them, so it cannot answer "what happened during step 2?" — only "step 2 produced this result". Use it when steps are deterministic functions of prior results, which is the teaching runner's assumption.

**Event log** records every event — every step start, every tool call, every observation — in order, and rebuilds the state by replaying the log. Its strength is completeness: any state can be reconstructed, any decision can be audited, and a crash can be replayed exactly. Its weakness is volume: the log grows with every event, replay takes time proportional to the log, and a long run needs compaction — which is Lesson 26.

Use it when auditability matters, or when steps have side effects that must be replayed rather than recomputed.

**Snapshot** records the entire process state at a point in time — memory, open files, program counters — and restores it wholesale. Its strength is fidelity: the resume continues exactly where the crash happened, mid-step, with no rework at all. Its weakness is cost and fragility: snapshots are large, platform-specific, and useless across machines or versions. Use it for long computations on one machine, not for workflows that call remote services.

| Strategy | Records | Resume cost | Auditability | Best when |
|---|---|---|---|---|
| Checkpoint | Step results | Skip completed steps | Results only | Steps are deterministic functions |
| Event log | Every event | Replay to rebuild state | Complete | Audit or exact replay matters |
| Snapshot | Whole process state | Restore wholesale | None beyond the image | One machine, long computation |

The three compose. A checkpoint can be built from an event log by replaying it. A snapshot can be taken between checkpoints for a long computation. A log can record checkpoint writes, so that the checkpointing itself is auditable. The common failure is choosing the snapshot by default, because it promises zero rework, and discovering in production that the snapshot cannot move to a new machine, cannot survive a version change, and cannot explain what happened.

If you take one design rule from this section, take this: **the resume mechanism is part of the contract, not an implementation detail**. Write it down, test it with injected crashes, and revisit it when the plan changes.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real money or real work.

> **Misunderstanding 1 — "A checkpoint proves the step happened."** No. A checkpoint proves a result was recorded locally. The remote effect may or may not have happened: the crash window between effect and checkpoint is real, and only reconciliation — or an idempotent operation ID — can close it. A checkpoint is a record of progress, not proof of effects.

> **Misunderstanding 2 — "Checkpointing before the step is safer, because then the step is recorded."** No. A checkpoint written before the step runs records intent, not completion. If the process crashes mid-step, the restart will see the step as done and skip work that never happened. Record after success, never before.

> **Misunderstanding 3 — "A crash loses only the step that was running."** No. Without checkpoints, a crash loses every completed step, because nothing records them. With checkpoints after every step, a crash loses nothing completed. The loss is determined by the checkpoint interval, not by the crash. Section 8's $E[\text{rework}] = \frac{k-1}{2}$ says exactly how much.

> **Misunderstanding 4 — "Retrying a step is always safe."** No. Retrying a step with an external effect can duplicate it: a second charge, a second booking, a second message. A step is safe to retry only if it is idempotent, or if its retry carries the same operation ID the service can deduplicate. When the outcome is unknown, reconcile first.

> **Misunderstanding 5 — "The checkpoint is the system of record."** No. The checkpoint is a derived record of progress. The system of record for effects is the remote service's own log, and for decisions it is the event log. A checkpoint that disagrees with either must lose. Keep the checkpoint, the log, and the receipts — and know which one wins when they disagree.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of tracing a crash by hand before trusting a resume.

### Q1 · Beginner: count executions

**Question.** A three-step pipeline crashes on step 2. The resume reruns step 2 and completes step 3. How many times did each step execute, and how many executions would a restart without checkpoints have needed?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** With checkpoints, step 1 runs once (its result is checkpointed), step 2 runs twice (once before the crash, once on resume), and step 3 runs once. That is $1 + 2 + 1 = 4$ executions, matching the measured log `['s1', 's2', 's2-retry', 's3']`. Without checkpoints, the restart would repeat step 1, retry step 2, and run step 3: step 1 twice, step 2 twice, step 3 once, for $2 + 2 + 1 = 5$ executions — and the gap grows with the length of the completed prefix.

**Answer.** With checkpoints: step 1 once, step 2 twice, step 3 once — 4 executions. Without: 5 executions, and more for longer prefixes.

**What this teaches.** The checkpoint's value is exactly the completed prefix it saves. The longer the prefix, the larger the saving — and the larger the loss when there is no checkpoint at all.

</details>

### Q2 · Calculation: the chance of a clean run

**Question.** Each step crashes with probability $p = 0.05$. What is the probability that a 20-step run completes without a crash? What is the expected rework if checkpoints are written every $k = 5$ steps, and why must you not quote either number as a production measurement?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The clean-run probability is $P = (1 - p)^n = 0.95^{20} \approx 0.358$ — barely more than one run in three completes without a crash. The expected rework with interval $k = 5$ is $E[\text{rework}] = \frac{k - 1}{2} = \frac{4}{2} = 2$ steps. Both formulas assume independent crashes with constant $p$ and a uniformly distributed crash point. Real crashes cluster — a bad machine, a bad step — and a crash during a checkpoint write can corrupt the checkpoint itself.

**Answer.** $P = 0.95^{20} \approx 0.358$. $E[\text{rework}] = 2$ steps.

**What this teaches.** Do not apply either formula directly to production, for the reasons in Section 8: crashes are not independent, the crash point is not uniform, and checkpoint writes can themselves fail. The formulas are teaching models. Their job is to motivate checkpointing after every expensive step and measuring real recovery — inject crashes at every transition and count what was recovered — not to predict a real system's behavior.

</details>

### Q3 · Coding: implement and test the resume exits

**Question.** Add tests for the crash-and-resume contract, the invalid prefix, and the duplicate step name.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The trick to testing "this step must not run again" is a counter that fails the test if it increments: define a step function that appends to a list, run it, crash the next step, resume, and assert the list has exactly one entry. The prefix test needs a state whose keys are not an initial segment of the plan. The duplicate test needs a plan with a repeated name and no state at all — it must fail before any step runs.

```python
def test_crash_and_resume():
    s = {}
    calls = []
    def first(_): calls.append(1); return 7
    def fail(_): raise RuntimeError('crash')
    try:
        execute([('a', first), ('b', fail)], s)
    except RuntimeError as exc:
        assert 'crash' in str(exc)
    else:
        raise AssertionError('expected crash')
    assert s == {'a': 7}
    assert execute([('a', first), ('b', lambda x: x['a'] + 1)], s) == {'a': 7, 'b': 8}
    assert calls == [1]

def test_invalid_prefix():
    try:
        execute([('a', lambda _: 1)], {'b': 2})
    except ValueError as exc:
        assert 'invalid checkpoint prefix' in str(exc)
    else:
        raise AssertionError('expected invalid prefix')

def test_duplicate_step():
    try:
        execute([('a', lambda _: 1), ('a', lambda _: 2)], {})
    except ValueError as exc:
        assert 'duplicate step' in str(exc)
    else:
        raise AssertionError('expected duplicate step')
```

Trace the first test: the crash leaves `{'a': 7}`; the resume returns `{'a': 7, 'b': 8}`; and `calls == [1]` proves step `'a'` ran exactly once across both calls. The `else` clause matters in every test: without it, a test that never raises would pass silently. The prefix test pins the exact error words, because callers will branch on them.

**What this teaches.** Negative tests are as important as positive ones, and the counter that must not increment is the standard technique for proving that something did not run again. Notice the tests also pin the exact error words, `'invalid checkpoint prefix'` and `'duplicate step'`, because the resume logic depends on distinguishing them from other failures.

</details>

### Q4 · Intermediate: durable checkpoints with injected crashes

**Question.** Move the state to a real SQLite database with atomic writes, inject crashes at every transition, and show why non-idempotent tools need reconciliation.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference design.** Store the state in a temporary SQLite database: one row per step, one table for the schema version, and a `pending` row written before a step's external effect, carrying a stable operation ID. Write each checkpoint inside a single transaction, so a crash leaves either the old state or the new one, never a mixture.

Inject a process exit — `os._exit` in a subprocess, or a raised exception at a chosen point — at every transition: before the effect, after the effect but before the checkpoint, and after the checkpoint. Reload the state in a fresh process each time and assert three properties: the completed step set is monotonic (never shrinks), the state is always a valid prefix of the plan, and no external effect is duplicated.

For the non-idempotent case, use a fake service that counts charges by operation ID. Crash after the charge but before the checkpoint, resume, and assert the service was queried by the original operation ID before any second charge was issued. If the fake service deduplicates on operation ID, assert the second call with the same ID returns the original receipt and charges once.

If it does not deduplicate, assert the runner reports unknown rather than issuing a new charge. Compare checkpoint frequency and write volume: measure the number of writes and the bytes written for interval $k = 1$ against $k = 5$, and report recovered versus lost progress for each.

**Limits.** A local SQLite file establishes mechanism behavior, not production durability. Real durability needs fsync semantics appropriate to the platform, and a single machine's disk is not a distributed store. A fake service establishes the reconciliation logic, not a real service's deduplication guarantees. Production requires a stated schema version, a migration path, and an evaluation against real crashes — none of which a local database can provide. State these limits in the report, alongside the results.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that a checkpointed runner actually improves on a restart-from-scratch runner?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze a task suite of multi-step pipelines with known correct outcomes, deterministic steps, and a mix of pure steps and steps with fake external effects. Inject crashes at every step boundary and at the ambiguity window — after the effect, before the checkpoint — using a seeded schedule, so the same crash points hit both runners.

Run the checkpointed runner and the restart-from-scratch runner against the identical crash schedule. Report, per task, whether the final state matches the no-crash outcome, how many step executions each runner performed, how many external effects were duplicated, and how many unknown outcomes were reported honestly versus guessed.

For the external-effect steps, use a fake service with receipts and operation IDs, and record whether the runner reconciled by the original ID before retrying. The checkpointed runner passes only if it never duplicates an effect, never reports a guessed outcome as known, and performs strictly fewer executions than the restart runner on every crashed task. Run the same suite with a different seed and check that the conclusions hold.

**Limits.** A frozen suite with fake services establishes mechanism behavior, not production reliability. Real crashes corrupt disks, real services change their deduplication behavior, and real steps are rarely deterministic. Production requires online evaluation against service-level objectives and a recovery runbook — none of which a frozen suite can provide. State these limits in the report, alongside the results.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

A checkpoint is a durable record of the completed prefix of a plan: after each step succeeds, its result is stored, and a restart skips the steps already done and resumes from the first unfinished step. The state must always be an initial segment of the step list — $\text{keys}(\text{state}) = (n_1, \ldots, n_k)$ for some $k$ — and any state that is not a prefix is refused loudly, not resumed silently.

A step runs if and only if it is not in the checkpoint, and the completed set only grows. A crash between an external effect and its checkpoint leaves the outcome unknown, and the only honest responses are reconciliation by the original operation ID or an explicit report of unknown — never a blind retry with a new ID.

With a per-step crash probability $p$, the chance of a clean $n$-step run is $(1-p)^n$, which collapses as runs get longer, and with a checkpoint interval of $k$ steps the expected rework is $E[\text{rework}] = \frac{k-1}{2}$ — zero when every step is checkpointed. And the checkpoint proves progress, not effects: the remote service's own log is the system of record for what happened in the world.

**Self-check.** Can you explain why the prefix check must compare ordered keys, not just sets? Can you trace the crash-between-effect-and-checkpoint case and say what the restart is allowed to do? Can you write a test that proves a resumed step ran exactly once?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 27-checkpoint --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into atomic SQLite checkpoints, crash injection at every transition, and a layered experiment on reconciliation. Lesson 28 turns from surviving crashes to surviving the model itself — how to verify a step's result before trusting it.
