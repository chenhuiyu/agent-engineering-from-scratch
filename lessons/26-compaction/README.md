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
