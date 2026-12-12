# Model cascades and quality-cost frontiers

[中文讲义](README.zh-CN.md) · [Course home](../../README.md)

**L5 · 60–120 min**

## 1. Theory, mathematics and trade-offs

A cascade routes easy tasks to a cheap model and escalates uncertain tasks to a stronger model. Expected cost C=c_small+P(escalate)c_large, while latency includes serial escalation. Confidence thresholds need calibration on representative data; a cheap model may be confidently wrong. Pareto-optimal options are not dominated simultaneously in quality, latency and cost.

Figure: a router matches each task to a model — cheap and fast for easy tasks, large and careful for hard ones.

```mermaid
graph TD
    A["Task arrives"] --> B["Router scores task"]
    B --> C["Easy task?"]
    C -->|"yes"| D["Small model"]
    C -->|"no"| E["Large model"]
    D --> F["Answer"]
    E --> F
    F --> G["Log cost and quality"]
```

## 2. Worked engineering example

A small model costs 1, large 5, escalation rate 20%; expected cost is 2, versus 5 for always-large. This is illustrative, not measured.

## 3. Hands-on implementation contract

Implement frontier(options): each option has id, quality (maximize), cost and latency (minimize). Return sorted non-dominated IDs.

Write a happy path, boundary case and failure test before implementing the exercise; compare the reference only after attempting it. [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 36-model-routing --exercise
```

## 4. Advanced assignment

Sweep thresholds on dev traces, choose under quality and safety constraints, then report held-out quality and actual cost.

## 5. Mastery and further reading

Deliver passing tests, one new counterexample and a design decision record (assumptions, complexity, failure modes, production gaps and validation metrics). Record the version of the primary reading.

- https://developers.openai.com/cookbook/topic/agents
