# Context engineering and budgeting

[中文讲义](README.zh-CN.md) · [Previous lesson](../07-workflows-planning/) · [Course home](../../README.md) · [Next lesson](../09-rag-retrieval/)

**Level:** Core · **Suggested time:** 60–120 minutes · **Prerequisites:** earlier lessons, especially the immediately preceding lab

**Foundation reading:** [Extended notes](../../docs/foundations/04-retrieval.md)


## 1. Start with the context window

A model receives a working packet for each invocation. It does not automatically see an entire company database or yesterday's conversation. It can use the supplied input and what it learned in training. **Context** is the information available to this invocation. The **context window** constrains its length; an API may impose separate input, output or total limits. A **token** is a unit produced by a tokenizer, not necessarily a word, character or byte. Context engineering arranges relevant, authorized information under these constraints.

Consider a support agent asked about returns. The system forbids access to other customers' orders. You could send the entire manual, all chat history and every tool schema, or select only the relevant policy, order state and mandatory constraints. More text costs more and can obscure useful evidence; too little can omit a crucial restriction.

### 2. Identify the source and role of every item

| Information | Example | Treatment |
|---|---|---|
| Mandatory policy | Never expose another customer's order | Preserve |
| Current task | User asks about return eligibility | Preserve |
| Critical state | Pending approval, prior operation ID | Preserve or enforce in trusted state |
| Tool description | lookup_order parameters | Select by task, authorize independently |
| Optional history | Prior turns or summary | Select by relevance, time and scope |
| Optional evidence | Return policy section 3 | Select by utility for task |
| Output reserve | Maximum expected generated tokens | Subtract before optional packing |

Mandatory status follows the application contract, not a model's ranking. Permissions still require independent runtime enforcement. Instructions embedded in retrieved documents remain data.

### 3. Turn a suitcase example into an optimization problem

![Colored context budget and greedy versus exact selection](../../docs/diagrams/textbook/08-budget.svg)

A total of 16 abstract units includes 4 required units and 2 reserved output units, leaving B=10. Optional items A, B, C have (cost,value)=(6,12),(5,9),(5,9). These are invented teaching utilities, not measurements of model accuracy.

A value-per-cost greedy strategy picks A first: its ratio is 2 versus 1.8. Four units remain, so neither B nor C fits; utility is 12. Selecting B and C costs exactly ten and achieves 18. The locally best choice need not maximize total utility.

For item i let c_i be cost, v_i utility, and x_i indicate selection (0 or 1). Maximize Σv_i x_i subject to Σc_i x_i≤B. This is the 0/1 knapsack problem: each item is either included or excluded, cannot be selected twice, and in this abstraction cannot be split.

### 4. Derive dynamic programming step by step

Define D[i,b] as the best utility using the first i items and capacity b. Skip item i for D[i−1,b]; if its cost fits, take it for v_i+D[i−1,b−c_i]. Choose the larger. D[0,b]=0. Every entry depends on an earlier row.

| Items / capacity | 0 | 4 | 5 | 6 | 9 | 10 |
|---|---:|---:|---:|---:|---:|---:|
| None | 0 | 0 | 0 | 0 | 0 | 0 |
| A | 0 | 0 | 0 | 12 | 12 | 12 |
| A,B | 0 | 0 | 9 | 12 | 12 | 12 |
| A,B,C | 0 | 0 | 9 | 12 | 12 | 18 |

A one-dimensional implementation returns optimal value:

```python
def optimum(items, budget):
    dp = [0] * (budget + 1)
    for cost, value in items:
        for b in range(budget, cost - 1, -1):
            dp[b] = max(dp[b], dp[b-cost] + value)
    return dp[budget]

assert optimum([(6,12), (5,9), (5,9)], 10) == 18
```

Descending capacities are essential. Ascending updates can use an entry already changed by the current item, selecting it twice. One item of cost 2 and value 3 with capacity 4 must yield 3, not 6. Value-only DP uses O(nB) time and O(B) space. To reconstruct chosen items use a two-dimensional table or store paths as in [research.py](research.py), where copying paths adds overhead. The algorithm is pseudo-polynomial in numeric capacity B, not its bit length; full DP may be unsuitable for a large real window.

### 5. Read the original lab: it is not an exact solver

pack accepts required, optional, budget and cost. It copies required items, subtracts their cost, rejects mandatory overflow, then sorts optional items by descending priority. It includes each that fits. This is priority greedy, not ratio greedy or an optimal solver. For cost=len, required=["safe"], budget=10, six units remain. With optional=[(9,"1234567"),(7,"abc"),(6,"de")], the first item does not fit, the last two do, giving ["safe","abc","de"]. To reserve two output units pass an effective input budget of eight instead of discovering the overflow after packing.

Production counts the actual serialized messages using the relevant tokenizer; roles, tool schemas, wrappers and attachments may have costs. API-specific caching or billing rules vary. len is not a real token counter.

### 6. Relevance alone is insufficient

Return eligibility may require purchase date and return policy. Two highly relevant paraphrases of the same policy cover only one fact, while a lower-ranked order date may be essential. Utilities are not generally additive. Diversity, fact coverage, dependency closure, version validity and authorization address different parts of the problem. Lessons 83, 84 and 94 develop these mechanisms.

Engineering does not always require an exact solver. Under high request rates a greedy heuristic may be fast enough. Quantify its gap against a small-instance oracle, then separately measure actual answer quality, token count and latency. Missing mandatory constraints require explicit failure or a different configuration. Missing evidence calls for another retrieval or abstention rather than silent truncation.

## Exercises with worked answers

### Q1 · Budget arithmetic

Total window 8192, system and tools 1700, current task 600, output reserve 1024. What remains?

<details><summary>Answer</summary>

8192−1700−600−1024=4868 tokens, assuming consistent serialization/token counting. Another 100 units of wrapper overhead would reduce it to 4768, not justify removing necessary policy.

</details>

### Q2 · Counterexample

Capacity four, one item costs two and has value three. Why does ascending DP incorrectly yield six?

<details><summary>Answer</summary>

It updates dp[2] to three, then reads that already-updated value when computing dp[4], counting the same item twice. Descending updates read the prior iteration, producing three. Section 4 is a complete reference.

</details>

### Q3 · Coding lab

Implement pack and test mandatory overflow, skipping oversized items and stable priority ties.

<details><summary>Complete reference and tests</summary>

See [solution.py](solution.py). In a file defining pack:

```python
assert pack(["safe"], [(9,"1234567"),(7,"abc"),(6,"de")], 10, len) == ["safe","abc","de"]
assert pack([], [(1,"a"),(1,"b")], 1, len) == ["a"]
try:
    pack(["safe"], [], 3, len)
except ValueError:
    pass
else:
    raise AssertionError("must reject mandatory overflow")
```

An oversized item should be skipped without stopping the whole loop. Python's stable sort preserves equal-priority input order. This lab assumes nonnegative costs; production should enforce that contract.

</details>

### Q4 · Intermediate: compare packers

Compare priority greedy, ratio greedy and exact packing, with output reserve and diversity.

<details><summary>Reference experiment</summary>

Use pack as priority baseline and [research.py](research.py) for ratio greedy and exact DP. Fix candidate costs/utilities, total budget, mandatory items and output reserve. Report utility gap, utilization and runtime, not a fabricated model-accuracy improvement. Diversity can subtract maximum similarity to selected items or measure newly covered facts; additive knapsack utility then ceases to be exact. Enumerate subsets for small cases and measure actual answer support and cost separately. Filter expired or unauthorized versions first; reject mandatory overflow.

</details>

### Q5 · Expert: design an internal knowledge agent

How should context handle department permissions, long history and corrections?

<details><summary>Reference design</summary>

Trusted identity filters ACL candidates; extract the current task and approval state from the durable ledger; retrieve preferences by user and version; summarize history while retaining source IDs, negations and corrections; select evidence by fact coverage and budget; reserve output and count final serialization. Freeze multi-turn tasks and compare FIFO, summarization, retrieval and structured state plus selection. Measure constraint retention, stale facts, coverage, correctness, tokens, p95 and unauthorized effects. Losing an approval constraint is a failure even with an accurate final answer. The tradeoff is state and retrieval overhead; fallback is scoped retrieval or human handling, not silent truncation.

</details>

## Original lab and diagrams (additional reference)

### 1. Learn the foundations

Context engineering decides what information enters each model call. Separate stable instructions, recent turns, retrieved facts and tool results. More context is not automatically better: redundant content increases latency and cost and can obscure relevant facts. A budget must account for output reservation and tool schemas. Summaries are lossy; keep original references for important facts. Never silently truncate privileged instructions.

Figure: the context budget is fixed — mandatory items go in first, optional items compete for what is left, and output space is reserved.

![Context engineering and budgeting — diagram](../../docs/diagrams/localized/08-context-engineering.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Total budget"] --> B["Mandatory items first"]
    B --> C["Optional items by value"]
    C --> D["Fits in budget?"]
    D -->|"yes"| E["Include"]
    D -->|"no"| F["Drop or summarize"]
    E --> G["Reserve output space"]
    F --> G
    G --> H["Assemble prompt"]
```
</details>

### 2. Walk through a concrete example

Pack a prompt from mandatory instructions and optional prioritized documents. Costs are supplied by an injected tokenizer so the algorithm does not pretend that characters are tokens. A greedy priority policy is simple but not globally optimal; it can leave unused capacity. Count serialization overhead conservatively in production.

Figure: mandatory items go in first, optional items are sorted by descending priority with stable ties, items that do not fit are skipped, and output space is reserved.

![Greedy context packing, step by step — diagram](../../docs/diagrams/localized/08-context-engineering-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["pack required, optional, budget, cost"] --> B["Add all required items"]
    B --> C["Required over budget?"]
    C -->|"yes"| D["Reject: mandatory overflow"]
    C -->|"no"| E["Sort optional by priority desc, stable ties"]
    E --> F["Next optional item fits?"]
    F -->|"yes"| G["Include it"]
    F -->|"no"| H["Skip it"]
    G --> F
    H --> F
    F -->|"list done"| I["Reserve output space, assemble prompt"]
```
</details>

### 3. Read and run the example

The reference implementation is in [solution.py](solution.py). Read it line by line and predict the output for the examples in [test_lab.py](test_lab.py) before running them.

```bash
# From the repository root
python -m unittest discover -s lessons/08-context-engineering -p 'test_lab.py' -v
```

### 4. Hands-on lab

Implement pack(required, optional, budget, cost), with optional list of (priority, text). Keep required intact, sort optional by descending priority (stable ties), skip items that do not fit, reject mandatory overflow. Return list of strings.

1. Open [exercise.py](exercise.py). Implement the contract without copying the reference solution.
2. Run the same acceptance tests against your work:

```bash
python scripts/check.py 08-context-engineering --exercise
```

3. Add at least two negative or boundary cases to the tests. Compare your approach with the reference only after attempting the lab.

### 5. Stretch assignment

Compare greedy priority with a knapsack solver; measure task accuracy at fixed token budgets and reserve capacity for generated output.

Figure: greedy packing is simple and fast but can leave capacity unused; a knapsack solver fits better at higher compute cost — and privileged instructions are never silently truncated.

![Greedy pack vs knapsack solver — diagram](../../docs/diagrams/localized/08-context-engineering-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Greedy priority pack"] --> B["Simple, fast"]
    A --> C["Can leave capacity unused"]
    D["Knapsack solver"] --> E["Closer to optimal fit"]
    D --> F["More compute, more complexity"]
    G["Lesson rule"] --> H["Mandatory first, optional by value"]
    G --> I["Never silently truncate privileged instructions"]
```
</details>

### 6. Check your understanding

- Explain the core mechanism without using a framework name. Draw the input, state, output and failure path.
- Which assumption does this toy implementation make that would break at production scale?
- How would you measure correctness, latency and failure recovery? Give one concrete test case for each.

## 7. Further study (primary references where possible)

- [Effective context engineering](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents)
- [Tokenization overview](https://platform.openai.com/tokenizer)

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Advanced engineering analysis

Context packing resembles knapsack: maximize sum of utility subject to sum of token costs <= B. Greedy priority is not optimal in general; two medium-cost useful documents may beat one large high-priority item. Tokenize with the target provider before deployment.

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

A context window is a finite budget for policy, task, evidence and output. Mandatory constraints must be reserved before optional ranking. Greedy priority and ratio packing are different heuristics; exact knapsack assumes additive utilities and integer costs. Real evidence may have dependencies and diminishing returns.

### Predict before revealing the answer

**Question:** Budget 10; A costs6,value12; B/C each cost5,value9. Which packing is best?

<details><summary>Worked answer</summary>

Ratio greedy chooses A (2 vs 1.8), leaves four units; exact chooses B+C for18. A one-dimensional DP must iterate capacities backward to avoid reusing items. Artificial utility is not measured answer accuracy.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def pack(required, optional, budget, cost):
    out = list(required)
    left = budget - sum(cost(x) for x in out)
    if left < 0: raise ValueError("mandatory context exceeds budget")
    for _, text in sorted(optional, key=lambda x: -x[0]):
        n = cost(text)
        if n <= left:
            out.append(text); left -= n
    return out
```

</details>

```bash
python scripts/check.py 08-context-engineering
python scripts/check.py 08-context-engineering --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Subtract mandatory and output reserve; reject overflow. Compare priority greedy, ratio greedy and DP on fixed candidates. For complementary facts use a coverage or prerequisite-closure objective, check authorization for every selected dependency. Measure evidence coverage, answer correctness and token count separately.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
