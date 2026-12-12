# Durable workflow checkpoints

[中文讲义](README.zh-CN.md) · [Course home](../../README.md)

**L4 · 60–120 min**

## 1. Theory, mathematics and trade-offs

A checkpoint records completed work and enough state to resume. Persist after successful steps, not before; a crash between external execution and checkpoint still creates ambiguity. This lab assumes pure deterministic functions. Real workflows need a durable store, versioned state and reconciliation.

Figure: each step persists its state before moving on, so a crash resumes from the last checkpoint instead of restarting.

![Durable workflow checkpoints — diagram](../../docs/diagrams/mermaid/27-checkpoint.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Run step"] --> B["Persist checkpoint"]
    B --> C["Advance"]
    C --> D["Crash?"]
    D -->|"no"| A
    D -->|"yes"| E["Load checkpoint"]
    E --> F["Verify state"]
    F --> G["Resume next step"]
```
</details>

## 2. Worked engineering example

A three-stage pipeline fails on step 2. Resume reuses step 1 result and executes step 2 again.

Figure: the checkpoint after step 1 is reused; only step 2 is re-executed.

![Three-stage pipeline: crash on step 2, resume](../../docs/diagrams/mermaid/27-checkpoint-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
sequenceDiagram
    participant R as Runner
    participant S as State store
    R->>R: step 1 ok
    R->>S: checkpoint after step 1
    R->>R: step 2 fails
    Note over R: crash
    R->>S: load checkpoint
    S-->>R: step 1 result
    R->>R: skip step 1, rerun step 2
    R->>S: checkpoint after step 2
    R->>R: step 3 ok
```
</details>

## 3. Hands-on implementation contract

Implement execute(steps, state): steps is ordered (name, fn) pairs; fn receives a copy of prior results; skip completed names and update state only after success.

Write a happy path, boundary case and failure test before implementing the exercise; compare the reference only after attempting it. [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 27-checkpoint --exercise
```

## 4. Advanced assignment

Persist state atomically in SQLite, inject crashes at every transition, and document why non-idempotent external tools need reconciliation.

Figure: a crash after the external effect but before the checkpoint leaves the resume unsure whether the step ran.

![The ambiguity window: crash between effect and checkpoint](../../docs/diagrams/mermaid/27-checkpoint-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Execute step"] --> B["External effect happens"]
    B --> C["Crash before checkpoint"]
    C --> D["Resume sees step as not done"]
    D --> E["Re-run duplicates the effect"]
    F["Rule: update state only after success"] --> G["Gap remains: effect vs checkpoint"]
    E --> G
    G --> H["Needs idempotent tools + reconciliation"]
```
</details>

## 5. Mastery and further reading

Deliver passing tests, one new counterexample and a design decision record (assumptions, complexity, failure modes, production gaps and validation metrics). Record the version of the primary reading.

- https://www.anthropic.com/research/effective-harnesses-for-long-running-agents

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

A checkpoint is a durable record of progress, not proof of remote side effects. An atomic write makes the local state all-or-nothing; a crash may occur before or after commit. State schema/version and operation IDs allow a new process to resume. Checkpointing an unfinished operation requires an explicit pending state.

### Predict before revealing the answer

**Question:** Checkpoint says step 3 pending; remote effect succeeded but response was lost. Restart can only see pending. Should it issue a new ID?

<details><summary>Worked answer</summary>

No. Reconcile by original ID; if the service supports deduplication, retry with the same identity and parameters. Otherwise return unknown. A local checkpoint and remote state are two separate consistency domains.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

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

</details>

```bash
python scripts/check.py 27-checkpoint
python scripts/check.py 27-checkpoint --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Use a real temporary SQLite database or atomic replace with fsync appropriate to platform; inject process exits around writes and reload in a fresh process. Validate schema version, completed step monotonicity and pending operation identity. Compare replayed effects against fake receipts; report recovery and lost progress.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
