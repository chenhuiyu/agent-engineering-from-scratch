# Context compaction and evidence preservation

[中文讲义](README.zh-CN.md) · [Course home](../../README.md)

**L3 · 60–120 min**

## 1. Theory, mathematics and trade-offs

Compaction should preserve task goals, decisions, constraints, unresolved work, and references to original evidence. Summaries are lossy and can invent facts; do not elevate them to policy. Prefer durable event logs with derived views. This lab compacts only explicitly designated events, not model-written summaries.

Figure: when history outgrows the budget, a summary replaces the raw turns — key facts survive, verbatim text does not.

![Context compaction and evidence preservation — diagram](../../docs/diagrams/mermaid/26-compaction.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Long history"] --> B["Budget exceeded?"]
    B -->|"no"| C["Keep as is"]
    B -->|"yes"| D["Summarize old turns"]
    D --> E["Keep key facts"]
    E --> F["Compacted context"]
    F --> G["Continue task"]
```
</details>

## 2. Worked engineering example

Keep pinned policy and latest order state; older status events are replaced by the newer event with the same key. Unkeyed observations remain.

Figure: pinned and unkeyed events survive; for each key only the latest non-pinned event survives, in original order.

![How compact(events) decides what survives](../../docs/diagrams/mermaid/26-compaction-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["compact(events)"] --> B["Event pinned?"]
    B -->|yes| C["Keep"]
    B -->|no| D["Event has key?"]
    D -->|no| C
    D -->|yes| E["Latest per key?"]
    E -->|yes| C
    E -->|no| F["Drop older event"]
    C --> G["Preserve original order"]
    F --> G
```
</details>

## 3. Hands-on implementation contract

Implement compact(events): each event is a dict with optional key and pinned; keep all pinned/unkeyed events and latest nonpinned per key, preserving original order.

Write a happy path, boundary case and failure test before implementing the exercise; compare the reference only after attempting it. [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 26-compaction --exercise
```

## 4. Advanced assignment

Create a long-horizon task and evaluate loss of constraints after multiple compactions; compare retrieval of event IDs against full history.

Figure: pinned policy and latest state survive compaction; a lossy summary must never be elevated to policy.

![What compaction keeps — and what summaries must not become](../../docs/diagrams/mermaid/26-compaction-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Long history"] --> B["Pinned policy + latest order state"]
    A --> C["Older status events, same key"]
    B --> D["Compacted context"]
    C --> E["Replaced by newer event"]
    E --> D
    D --> F["Continue task"]
    G["Model-written summary"] --> H["Lossy: can invent facts"]
    H --> I["Never elevate a summary to policy"]
```
</details>

## 5. Mastery and further reading

Deliver passing tests, one new counterexample and a design decision record (assumptions, complexity, failure modes, production gaps and validation metrics). Record the version of the primary reading.

- https://www.anthropic.com/research/effective-context-engineering-for-ai-agents

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

Compaction compresses old history into a smaller representation; it is lossy unless every detail is retained. Separate immutable constraints, pending effects, verified facts and optional narrative. A summary is not an authoritative ledger. Compression can remove negation, revision or provenance even if text remains fluent.

### Predict before revealing the answer

**Question:** The user says "never submit without approval," then ten unrelated messages arrive. A summary says "prepare submission." Is it safe to execute?

<details><summary>Worked answer</summary>

No. The mandatory approval condition has disappeared. Keep approval state separately as a trusted field; summary may shorten narrative only. Missing necessary facts require recovery or explicit failure, not optimistic interpretation.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def compact(events):
    seen=set(); kept=[]
    for e in reversed(events):
        k=e.get('key')
        if e.get('pinned') or k is None: kept.append(e.copy())
        elif k not in seen: seen.add(k); kept.append(e.copy())
    return list(reversed(kept))
```

</details>

```bash
python scripts/check.py 26-compaction
python scripts/check.py 26-compaction --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Build long histories containing negations, corrections, pending actions and irrelevant turns. Compare FIFO, free summaries and structured state plus summaries at matched token budgets. Verify preserved constraints and source IDs against an oracle; apply several rounds to measure drift. Reject if mandatory state alone exceeds budget.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
