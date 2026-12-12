# Model cascades and quality-cost frontiers

[中文讲义](README.zh-CN.md) · [Course home](../../README.md)

**L5 · 60–120 min**

## 1. Theory, mathematics and trade-offs

A cascade routes easy tasks to a cheap model and escalates uncertain tasks to a stronger model. Expected cost C=c_small+P(escalate)c_large, while latency includes serial escalation. Confidence thresholds need calibration on representative data; a cheap model may be confidently wrong. Pareto-optimal options are not dominated simultaneously in quality, latency and cost.

Figure: a router matches each task to a model — cheap and fast for easy tasks, large and careful for hard ones.

![Model cascades and quality-cost frontiers — diagram](../../docs/diagrams/mermaid/36-model-routing.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Task arrives"] --> B["Router scores task"]
    B --> C["Easy task?"]
    C -->|"yes"| D["Small model"]
    C -->|"no"| E["Large model"]
    D --> F["Answer"]
    E --> F
    F --> G["Log cost and quality"]
```
</details>

## 2. Worked engineering example

A small model costs 1, large 5, escalation rate 20%; expected cost is 2, versus 5 for always-large. This is illustrative, not measured.

Figure: with a small model at 1, a large model at 5 and a 20 percent escalation rate, expected cost is 2.

![Cascade math: expected cost 2 vs always-large 5](../../docs/diagrams/mermaid/36-model-routing-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Small model cost 1"] --> C["Expected cost"]
    B["Large model cost 5"] --> C
    D["Escalation rate 20 percent"] --> C
    C --> E["C = 1 + 0.2*5 = 2"]
    E --> F["vs always-large: 5"]
    F --> G["Save 60 percent when routing works"]
```
</details>

## 3. Hands-on implementation contract

Implement frontier(options): each option has id, quality (maximize), cost and latency (minimize). Return sorted non-dominated IDs.

Write a happy path, boundary case and failure test before implementing the exercise; compare the reference only after attempting it. [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 36-model-routing --exercise
```

## 4. Advanced assignment

Sweep thresholds on dev traces, choose under quality and safety constraints, then report held-out quality and actual cost.

Figure: an option beaten on quality, cost and latency at once is dominated; the rest form the frontier.

![Pareto frontier: dominated options drop out](../../docs/diagrams/mermaid/36-model-routing-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Options: quality, cost, latency"] --> B["Option X dominated?"]
    B -->|yes: another option is better on all three| C["Drop X"]
    B -->|no| D["Keep X on frontier"]
    C --> E["frontier(options)"]
    D --> E
    E --> F["Return sorted non-dominated IDs"]
    G["Cheap model confidently wrong"] --> H["Confidence thresholds need calibration"]
    H --> F
```
</details>

## 5. Mastery and further reading

Deliver passing tests, one new counterexample and a design decision record (assumptions, complexity, failure modes, production gaps and validation metrics). Record the version of the primary reading.

- https://developers.openai.com/cookbook/topic/agents

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

A router chooses among models or a cascade based on task features and constraints. Routing saves expected cost only when cheap-model success and escalation behavior justify it. Confidence is not truth; routing thresholds need held-out calibration and guardrails for high-risk tasks.

### Predict before revealing the answer

**Question:** Cheap model costs1, expensive costs5, 30% escalate after cheap attempt. Expected cascade cost? Compare direct expensive.

<details><summary>Worked answer</summary>

1+.3*5=2.5 vs5, assuming every task starts cheap and escalation cost additive. This says nothing about quality; false non-escalation may reduce success. Latency distribution also includes both stages for escalated tasks.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def frontier(options):
    def dominates(a,b):
        return a['quality']>=b['quality'] and a['cost']<=b['cost'] and a['latency']<=b['latency'] and (a['quality']>b['quality'] or a['cost']<b['cost'] or a['latency']<b['latency'])
    return sorted(a['id'] for a in options if not any(dominates(b,a) for b in options))
```

</details>

```bash
python scripts/check.py 36-model-routing
python scripts/check.py 36-model-routing --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Freeze tasks, measure cheap/expensive outputs and calibrated risk features. Sweep threshold on validation, compare cost-quality Pareto and p95, preserve safety class overrides. Report incorrect accepted cheap answers, escalation rate and actual task outcomes on heldout. Avoid using test labels to route.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
