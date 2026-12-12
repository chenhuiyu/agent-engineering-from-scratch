# Evaluation and regression testing

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/14-evaluation/notebook.ipynb)

[中文讲义](README.zh-CN.md) · [Previous lesson](../13-harness/) · [Course home](../../README.md) · [Next lesson](../15-observability/)

**Level:** Advanced · **Suggested time:** 60–120 minutes · **Prerequisites:** earlier lessons, especially the immediately preceding lab

**Foundation reading:** [Extended notes](../../docs/foundations/05-production.md)

## 1. Learn the foundations

Evaluate the task, not the eloquence of the response. Define success before comparing prompts or models. A golden dataset contains inputs, expected outcomes and constraints; hold out cases used for tuning. Measure task success, tool correctness, safety, latency and cost separately. An LLM judge may be useful but can have bias and requires calibration against humans. Report denominator and failure categories, not only an aggregate score.

Figure: evaluation runs fixed tasks through the system and a judge, then reports scores per category — never a single aggregate alone.

![Evaluation and regression testing — diagram](../../docs/diagrams/mermaid/14-evaluation.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Golden tasks"] --> B["Run system"]
    B --> C["Collect outputs"]
    C --> D["Judge scores"]
    D --> E["Scores by category"]
    E --> F["Regression report"]
    F --> G["Pass or fail gate"]
```
</details>

## 2. Walk through a concrete example

Evaluate a deterministic classifier over labeled cases. Keep per-intent counts so a majority-class baseline cannot hide failure on rare intents. The model runner is injected; exceptions count as failures. This is an offline classification eval, not proof of overall agent quality.

Figure: exceptions count as incorrect, per-label totals go in by_label, accuracy is correct over total and None on an empty set; a majority-class baseline hides failure on rare intents.

![evaluate: per-label counts and accuracy — diagram](../../docs/diagrams/mermaid/14-evaluation-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["evaluate predict, cases"] --> B["For each input, expected_label"]
    B --> C["predict raises?"]
    C -->|"yes"| D["Counts as incorrect"]
    C -->|"no"| E["Match expected?"]
    E -->|"yes"| F["correct plus 1"]
    E -->|"no"| D
    F --> G["Per-label totals in by_label"]
    D --> G
    G --> H["accuracy = correct over total"]
    H --> I["Empty set: accuracy None"]
    J["Majority-class baseline"] --> K["Hides failure on rare intents"]
```
</details>

## 3. Read and run the example

The reference implementation is in [solution.py](solution.py). Read it line by line and predict the output for the examples in [test_lab.py](test_lab.py) before running them.

```bash
# From the repository root
python -m unittest discover -s lessons/14-evaluation -p 'test_lab.py' -v
```

## 4. Hands-on lab

Implement evaluate(predict, cases), cases are (input, expected_label). Return {total, correct, accuracy, by_label} where by_label maps label to {total,correct}; accuracy None on empty set; exceptions count as incorrect.

1. Open [exercise.py](exercise.py). Implement the contract without copying the reference solution.
2. Run the same acceptance tests against your work:

```bash
python scripts/check.py 14-evaluation --exercise
```

3. Add at least two negative or boundary cases to the tests. Compare your approach with the reference only after attempting the lab.

## 5. Stretch assignment

Add tool sequence and side-effect checks; calculate paired success differences on the same tasks and record dataset version.

Figure: task success, tool correctness, safety, latency and cost are separate numbers; an LLM judge is useful but biased and needs human calibration, and reports carry the denominator and failure categories.

![Measure five things separately — diagram](../../docs/diagrams/mermaid/14-evaluation-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["One eval run"] --> B["Task success"]
    A --> C["Tool correctness"]
    A --> D["Safety"]
    A --> E["Latency"]
    A --> F["Cost"]
    G["LLM judge"] --> H["Useful but biased"]
    H --> I["Calibrate against humans"]
    J["Report"] --> K["Denominator and failure categories"]
    K --> L["Never a single aggregate alone"]
```
</details>

## 6. Check your understanding

- Explain the core mechanism without using a framework name. Draw the input, state, output and failure path.
- Which assumption does this toy implementation make that would break at production scale?
- How would you measure correctness, latency and failure recovery? Give one concrete test case for each.

## 7. Further study (primary references where possible)

- [OpenAI building agents](https://developers.openai.com/tracks/building-agents)
- [Agent evaluation example: SWE-bench](https://www.swebench.com/)
- [Python unittest](https://docs.python.org/3/library/unittest.html)

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Advanced engineering analysis

Accuracy can improve while a critical subgroup regresses. Report denominators, paired changes and confidence intervals; do not tune on the release test set. For stochastic systems, repeat trials with fixed configuration and document variance.

## Run it

Two ways to run this lesson: locally with `python scripts/check.py 14-evaluation` from the repository root, or click the **Open in Colab** badge at the top to run the interactive notebook in your browser — no setup needed. The notebook shows the histogram of eval scores over 30 repeated trials and a paired A/B comparison by label.

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

An evaluation is a measurable contract for task success. A text judged fluent can still leave the environment unchanged or violate authorization. Separate task outcome, groundedness, safety, cost and latency; trace data helps diagnose but is not always a success oracle. Freeze test data and evaluator before comparing variants.

### Predict before revealing the answer

**Question:** Agent A solves 8/10 but has one unauthorized effect; B solves 7/10 with zero unauthorized effects. Is A automatically better?

<details><summary>Worked answer</summary>

No. A hard safety gate can disqualify A despite higher task success. Define denominators, severity and required confidence; ten cases cannot prove zero population risk. Compare paired successes and failures as well as safety violations.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def evaluate(predict,cases):
    total = correct = 0
    by_label = {}
    for x,y in cases:
        total += 1
        stat = by_label.setdefault(y,{"total":0,"correct":0}); stat["total"] += 1
        try: ok = predict(x) == y
        except Exception: ok = False
        if ok: correct += 1; stat["correct"] += 1
    return {"total":total,"correct":correct,"accuracy":correct/total if total else None,"by_label":by_label}
```

</details>

```bash
python scripts/check.py 14-evaluation
python scripts/check.py 14-evaluation --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Design fixtures with expected final environment state, allowed actions and required evidence. Use deterministic graders where possible, calibrated human/model judges where necessary. Record failure taxonomy and disagreement, compare identical tasks and budgets, freeze release gates and rollback criteria before observing results.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
