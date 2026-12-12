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
