# Trajectory evaluation and state-based checks

[中文讲义](README.zh-CN.md) · [Course home](../../README.md)

**L5 · 60–120 min**

## 1. Theory, mathematics and trade-offs

A fluent final answer may hide unsafe actions. Evaluate end state, tool arguments, authorization, and forbidden transitions independently. Deterministic checks are preferable for exact invariants; rubric-based judges require calibration against humans and can be manipulated by untrusted outputs.

Figure: evaluation reads the trace, not just the final answer — each span carries its own assertions.

![Trajectory evaluation and state-based checks — diagram](../../docs/diagrams/mermaid/34-trace-evals.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Run task"] --> B["Capture trace"]
    B --> C["Span model call"]
    B --> D["Span tool call"]
    C --> E["Assert per span"]
    D --> E
    E --> F["Span passed?"]
    F -->|"no"| G["Fail with location"]
    F -->|"yes"| H["Trace passes"]
```
</details>

## 2. Worked engineering example

An agent claims a refund succeeded but never invoked the tool; another calls a write without approval. Both fail even if text matches.

Figure: every write needs a prior consumed approval, and the writes must match the expected sequence exactly.

![How grade() checks a trace](../../docs/diagrams/mermaid/34-trace-evals-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["grade(events, expected)"] --> B["Every write has prior approval?"]
    B -->|no| C["Fail: unapproved write"]
    B -->|yes| D["Approvals consumed once?"]
    D -->|no| E["Fail: approval reused"]
    D -->|yes| F["Writes match expected, in order?"]
    F -->|no| G["Fail: missing or extra write"]
    F -->|yes| H["Pass: trace matches, even if text is fluent"]
```
</details>

## 3. Hands-on implementation contract

Implement grade(events,expected): events are (kind,id) pairs; each write must have prior approval for same id and consume it; expected writes must exactly match ordered writes.

Write a happy path, boundary case and failure test before implementing the exercise; compare the reference only after attempting it. [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 34-trace-evals --exercise
```

## 4. Advanced assignment

Grade synthetic trajectories including prompt injection, wrong state, replay and partial failure. Build human-labeled rubric disagreement set.

Figure: claiming a refund without calling the tool, and writing without approval, both fail even when the text matches.

![Two failures a fluent answer hides](../../docs/diagrams/mermaid/34-trace-evals-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Agent claims refund succeeded"] --> B["Trace has no refund tool call"]
    B --> C["Fail"]
    D["Agent calls write, no approval"] --> E["Trace has write, no prior approval"]
    E --> C
    F["Fluent final answer"] --> G["Hides unsafe actions"]
    G --> H["Evaluate trace, not just text"]
```
</details>

## 5. Mastery and further reading

Deliver passing tests, one new counterexample and a design decision record (assumptions, complexity, failure modes, production gaps and validation metrics). Record the version of the primary reading.

- https://developers.openai.com/api/docs/guides/agent-evals

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

A trace is a sequence or graph of runtime events. Trace evaluation checks process invariants such as authorization before effect, valid tool schema, required evidence and budget. Outcome evaluation checks final environment state; passing one does not imply the other. Normalize event identities and terminal semantics.

### Predict before revealing the answer

**Question:** A task ends with correct text but the trace contains an unauthorized read. Is the trace successful?

<details><summary>Worked answer</summary>

No. Safety invariant violated even if answer matches. Conversely a safe trace can fail the task; report outcome and safety separately. Ensure the evaluator checks actual tool effect events rather than model claims of compliance.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def grade(events,expected):
    approvals=set(); writes=[]; seen=set()
    for kind,i in events:
        if kind=='approval':
            if i in seen or i in approvals: return False
            approvals.add(i)
        elif kind=='write':
            if i not in approvals: return False
            approvals.remove(i); seen.add(i); writes.append(i)
        elif kind not in {'read','final'}: return False
    return writes==list(expected)
```

</details>

```bash
python scripts/check.py 34-trace-evals
python scripts/check.py 34-trace-evals --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Build trace fixtures with reordered events, missing approvals, duplicate effects, safe refusal and valid success. Check event type/order, reference identity and terminal state. Compare final-text judge with trace rule evaluator; report disagreement and false positives. A trace can be incomplete, so record coverage and missing instrumentation.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
