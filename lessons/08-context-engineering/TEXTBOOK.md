# Context windows as a packing problem

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Core · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lessons 01–07, especially the agent loop (Lesson 06) and tool calling (Lesson 05)

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-10)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have a working packer and a concrete sense of what it leaves out. Second pass: Sections 5–8, then run the research experiment in [research.py](research.py) and change one variable at a time. The knapsack in Section 5 is the reason the engineering in Sections 4 and 7 exists. Read them in that order and the optimization will feel earned rather than imposed.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A suitcase that decides what the model can see](#chapter-section-1)
- [2. Six words that do all the work](#chapter-section-2)
- [3. One complete packing, step by step](#chapter-section-3)
- [4. Building the packer](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Greedy is not optimal: the knapsack](#chapter-section-5)
- [6. The experiment: how often does greedy lose?](#chapter-section-6)
- [7. What the knapsack gets wrong](#chapter-section-7)
- [8. Cost, counting, and production gaps](#chapter-section-8)
- [9. Five misunderstandings](#chapter-section-9)

**Practice and mastery**

- [10. Worked exercises with full solutions](#chapter-section-10)
- [11. Summary and next step](#chapter-section-11)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A suitcase that decides what the model can see

A ticket has mandatory instructions and two optional snippets. With four tokens left, what if the highest-priority snippet won't fit?

![Three-panel example: Pack required text first — Budget 10; used 6 — Only four tokens remain. / Try the top priority — Snippet A costs 5 — Skip it; it doesn't fit. / Try a shorter snippet — Snippet B costs 4 — B fits without evicting instructions.](../../docs/diagrams/textbook/08-mobile-example.svg)
**Figure 8.1.** B fits without evicting instructions.

Imagine you are a support agent, and a customer asks whether they can return a pair of shoes. You could send the model the entire returns manual, all of the customer's chat history, every tool schema, and the full order database. Or you could send only the relevant policy section, the order state, and the mandatory constraints. The first packet is complete. The second is useful.

The difference matters because a model does not see your whole company. It sees one packet per invocation — a working packet assembled for this call, and nothing else. That packet has a fixed size: the **context window**. Everything you want the model to use must fit inside it, and everything you leave out is something the model cannot know.

More text costs more, arrives slower, and can bury the useful evidence under irrelevant words. Too little text can omit a crucial restriction — and a model that never saw the rule "never expose another customer's order" cannot be blamed for breaking it.

So the job of this chapter is packing a suitcase. The suitcase has a fixed size. Some items must go in. Some items are useful but optional. Some space must be left empty for the trip home — the model's own output. The question is not how to fit everything. The question is how to choose what fits, and how to know when your choosing rule is quietly making the wrong choice.

<a name="chapter-section-2"></a>

## 2. Six words that do all the work

Before any optimization, any acronym, or any code, there are six words. Learn them properly and the rest of the chapter is variations on a theme. Rush past them and every later section will feel mysterious.

### context

Context is the information available to one model invocation: the instructions, the task, the evidence, the history, and the tool descriptions assembled for this call. A model can use what is in its context and what it learned in training. It cannot use what was never sent.

### token

A token is a unit of text produced by a tokenizer. It is not necessarily a word, a character, or a byte. "Hello" might be one token; "antidisestablishmentarianism" might be several. Token counts are what budgets are measured in, and only the target model's tokenizer can count them correctly.

### context window

The context window is the maximum size of one invocation's input plus output, measured in tokens. An API may impose separate input, output, or total limits. The window is a hard constraint: exceeding it is an error, not a suggestion.

### budget

A budget is the share of the window allocated to one purpose. The input budget is what remains after mandatory items and the output reserve are subtracted. A budget turns "fit everything" into an arithmetic question with a checkable answer.

### utility

Utility is a number that says how useful one item is for this task. Utilities in this chapter are invented teaching numbers, not measurements of model accuracy. They exist so the packing problem can be stated precisely — and so its limits can be stated precisely too.

### mandatory

A mandatory item must be included, whatever it costs. System instructions, safety constraints, and the current task are mandatory. If the mandatory items do not fit, the correct response is to fail explicitly — never to silently drop one.

Notice what is missing from these definitions. There is no mention of a particular model, a particular framework, or a particular tokenizer. That is deliberate. Context engineering is a budgeting idea, not a product idea. You can understand all of it with a suitcase and three numbered items, no API key, no account, no network. That is exactly what this chapter does.

One more distinction, because it prevents a common confusion later: **relevance is not utility.** An item can be highly relevant to the task and still add nothing, because another item already covers the same fact. Two paraphrases of the same policy section are both relevant and jointly useless. Section 7 makes this precise, and it is the reason a packing rule based on relevance alone will fail in exactly the cases that matter.

![Teaching utility](../../docs/diagrams/textbook/08-concept.svg)

**Figure 8.2.** Subtract mandatory input and output reserve before ranking optional evidence.

<a name="chapter-section-3"></a>

## 3. One complete packing, step by step

Let us pack one context window by hand. The total window is 16 abstract units. Four units are required: the system instructions and the current task. Two units are reserved for output: the model's answer has to go somewhere. That leaves an input budget for optional evidence of $B = 16 - 4 - 2 = 10$, where $B$ is the budget available for optional items, 16 is the total window, 4 is the mandatory input, and 2 is the output reserve.

The subtraction happens first, before any optional item is considered. That ordering is the whole discipline of this chapter in miniature: mandatory first, reserve second, ranking last.

![A 16-unit context window split into 4 units of instructions, 10 of evidence, and 2 reserved for output; instructions first, output reserve second, evidence last](../../docs/diagrams/textbook/08-budget.svg)

**Figure 8.3.** A 16-unit window: 4 units of mandatory instructions, 10 for evidence, 2 reserved for the answer. Instructions go in first, the output reserve second, and evidence last — whatever fits in the 10 that remain.

Three optional items compete for those 10 units. Item A costs 6 and has utility 12. Item B costs 5 and has utility 9. Item C costs 5 and has utility 9. Costs and utilities are teaching numbers, invented to make the arithmetic visible — not measurements of how much a real model would improve.

A value-per-cost greedy rule picks A first. Its ratio is $12/6 = 2$, where 12 is item A's utility and 6 is its cost, against $9/5 = 1.8$ for B and C, where 9 is the utility and 5 is the cost of each. Four units remain after A, and neither B nor C fits in 4, so the greedy packing is just A, with total utility 12 and 4 units wasted.

But B and C together cost exactly 10 and achieve utility $9 + 9 = 18$, where 9 is the utility of B and 9 is the utility of C. The locally best choice is not the globally best packing. The greedy rule looked at each item alone, picked the best ratio, and never considered that two medium items could beat one large one. That is the entire lesson of this chapter in one table:

| Packing | Items | Cost | Utility | Units wasted |
|---|---:|---:|---:|---:|
| Ratio greedy | A | 6 | 12 | 4 |
| Exact | B, C | 10 | 18 | 0 |

Three things in this table deserve attention.

First, **the greedy rule is not stupid.** It is fast, simple, and often good enough. On many real inputs it finds the optimum or comes close. Its failure is specific: it cannot see combinations. It evaluates items one at a time, and a combination of two items is invisible to a rule that only looks at one.

Second, **the gap is large.** The exact packing achieves 18 against the greedy 12 — a 50% improvement on invented utilities. That number is not a claim about model accuracy; it is a claim about the packing rule. But it is large enough to matter whenever the items carry real evidence: the difference between including the order date and leaving it out can be the difference between a correct answer and a wrong one.

Third, **the budget arithmetic is what makes the comparison honest.** Both packings are judged against the same budget of 10, after the same mandatory 4 and reserve 2 are subtracted. A comparison that lets one method use the output reserve and the other not is not a comparison. Section 4 builds the packer that enforces this discipline in code.

<a name="chapter-section-4"></a>

## 4. Building the packer

Here is the complete packer. It is nine lines long, and you should read every one of them, because there is nothing else hiding behind it — no framework, no hidden state, no magic.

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

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

`out = list(required)` copies the mandatory items into the output. They go in first, unconditionally, before any optional item is considered. The copy matters: the caller's list is not mutated, and the packer owns its own output from the start.

`left = budget - sum(cost(x) for x in out)` computes the remaining budget. The `cost` function is injected by the caller — it could be `len`, a tokenizer, or a measured serialization size — so the algorithm never pretends that characters are tokens. The subtraction is the budget discipline from Section 3, expressed as code: mandatory cost comes out before any ranking happens.

`if left < 0: raise ValueError("mandatory context exceeds budget")` is the only failure exit, and it is the most important line in the function. If the mandatory items alone exceed the budget, the packer refuses. It does not silently drop a mandatory instruction to make room. It does not truncate the safety constraint and hope the model guesses it.

It fails loudly, so the caller can choose a different configuration — a larger window, a shorter instruction, a different model — instead of running a call that is missing something it must have.

`for _, text in sorted(optional, key=lambda x: -x[0])` sorts the optional items by descending priority. Each optional item is a pair of a priority number and a text. The sort key is the negated priority, so the highest priority comes first. Python's sort is stable, which means items with equal priority keep their input order — a property the lab tests rely on, and a property that makes the packer's behavior reproducible rather than arbitrary.

`n = cost(text)` measures the item, and `if n <= left` includes it only when it fits. An item that does not fit is skipped, not fatal: the loop continues to the next item, which might be smaller. That is the right behavior for optional evidence — one oversized document should not block every smaller one behind it — and it is also the behavior that makes the packer greedy rather than exact. It takes what fits in priority order and never reconsiders.

`out.append(text); left -= n` records the choice and deducts the cost. The running remainder is the budget discipline enforced at every step: the packer never spends what it does not have.

`return out` hands back the packed list: mandatory items first, then the optional items that fit, in priority order.

### Trying it with a toy budget

A budget does not have to be a token count. During learning, character length is better than a tokenizer, because you can count it by hand. Here is the smallest possible example — the same fixture the README uses:

```python
assert pack(["safe"], [(9, "1234567"), (7, "abc"), (6, "de")], 10, len) == ["safe", "abc", "de"]
```

Trace it by hand before you run it. The required item `"safe"` costs 4, so `left` is 6. The optional items sort by descending priority: 9 first, then 7, then 6. The priority-9 item `"1234567"` costs 7, which exceeds the remaining 6, so it is skipped. The priority-7 item `"abc"` costs 3 and fits, leaving 3. The priority-6 item `"de"` costs 2 and fits, leaving 1. The result is `["safe", "abc", "de"]`: the highest-priority item was skipped, and two smaller ones took its place.

The lab tests add two more cases. With equal priorities, the stable sort preserves input order: `pack([], [(1, "a"), (1, "b")], 1, len)` returns `["a"]`, not `["b"]`. And mandatory overflow raises: `pack(["system"], [], 2, len)` raises `ValueError`, because `"system"` costs 6 and the budget is 2. Run them with `python scripts/check.py 08-context-engineering --exercise`.

### What this code is not

This is not an exact solver. It is a priority greedy heuristic, and Section 5 proves it can miss the optimum. This is not a token counter — `len` counts characters, and only the target model's tokenizer counts tokens. And this is not a framework — there is no configuration file, no plugin system, no hidden behavior.

That spareness is the point. When you later use a real context manager, it will do many things at once: tokenize with the real tokenizer, reserve output space, summarize history, enforce authorization. Each of those features will be easier to understand because you have already seen the nine lines underneath. Managers add convenience. They do not change the packing problem.

<a name="chapter-section-5"></a>

## 5. Greedy is not optimal: the knapsack

Section 3 showed one case where greedy packing loses. This section states the problem exactly, solves it exactly, and measures how often greedy loses — so you can decide when the exact solution is worth its cost.

For each item $i$, let $c_i$ be its cost in tokens, $v_i$ be its utility, and $x_i$ be a selection variable that is 1 when item $i$ is included and 0 when it is not, where $i$ ranges over the optional items. The packing problem is:

$$\max \sum_i v_i x_i \quad \text{subject to} \quad \sum_i c_i x_i \leq B$$

where $v_i$ is the utility of item $i$, $x_i$ is 1 if item $i$ is selected and 0 otherwise, $c_i$ is the cost of item $i$, and $B$ is the budget available for optional items. This is the 0/1 knapsack problem: each item is either included or excluded, cannot be selected twice, and in this abstraction cannot be split. The name comes from the same suitcase image as Section 1, and the formulation is what turns an intuition about packing into a problem with a checkable optimum.

The exact solution is dynamic programming. Define $D[i, b]$ as the best utility achievable using only the first $i$ items with capacity $b$, where $i$ counts how many items have been considered and $b$ is the capacity available. The recurrence is:

$$D[i, b] = \max(D[i-1, b], v_i + D[i-1, b - c_i])$$

where $D[i-1, b]$ is the best utility without item $i$, $v_i$ is the utility of item $i$, $c_i$ is the cost of item $i$, and $D[i-1, b - c_i]$ is the best utility with the remaining capacity after taking item $i$. The first term skips item $i$; the second takes it, when it fits.

The base case is $D[0, b] = 0$ for every capacity $b$, because with no items the best utility is zero. Every entry depends only on the previous row, which is why the one-dimensional implementation in [research.py](research.py) works — and why the direction of its inner loop matters.

![Teaching utility](../../docs/diagrams/textbook/08-worked.svg)

**Figure 8.4.** Budget 10: greedy picks A, exact chooses B+C. Descending DP prevents item reuse.

Here is the full table for the Section 3 example, with items A $(6, 12)$, B $(5, 9)$, and C $(5, 9)$, where each pair is (cost, utility). Read it row by row: each row adds one item to the choice set, and each column is a capacity.

| Items / capacity | 0 | 4 | 5 | 6 | 9 | 10 |
|---|---:|---:|---:|---:|---:|---:|
| None | 0 | 0 | 0 | 0 | 0 | 0 |
| A | 0 | 0 | 0 | 12 | 12 | 12 |
| A, B | 0 | 0 | 9 | 12 | 12 | 12 |
| A, B, C | 0 | 0 | 9 | 12 | 12 | 18 |

Check the last cell by hand, because it is the one that matters. $D[3, 10]$ compares skipping C, which gives $D[2, 10] = 12$, against taking C, which gives $v_C + D[2, 10 - c_C] = 9 + D[2, 5] = 9 + 9 = 18$, where $v_C = 9$ is the utility of C, $c_C = 5$ is the cost of C, and $D[2, 5] = 9$ is the best utility from A and B with capacity 5.

The maximum is 18, and the winning combination is B and C. The table proves what Section 3 only asserted: the greedy answer of 12 is not the optimum.

The one-dimensional implementation must iterate capacities **descending**. Here is why, with the smallest possible counterexample: one item costing 2 with value 3, capacity 4. Descending updates read the previous iteration's values, so the item is counted once and the answer is 3. Ascending updates read a value the current item has already changed: the update writes 3 into position 2, then reads that same 3 when computing position 4 and adds 3 again, producing 6 — the same item counted twice.

The bug is silent and the number looks plausible, which is exactly what makes it dangerous. The direction of the loop is the difference between a correct solver and a solver that invents utility. Exercise Q2 asks you to reproduce this.

The exact solver costs $O(nB)$ time and $O(B)$ space, where $n$ is the number of optional items, $B$ is the budget, $O(nB)$ means the work grows with the number of items times the budget, and $O(B)$ means the memory grows with the budget alone. That cost is pseudo-polynomial: it depends on the numeric value of $B$, not on the number of bits needed to write $B$ down.

For a budget of 10 it is trivial. For a real context window of 100,000 tokens, a full table is $n \times 100{,}000$ entries — usually too large, and usually unnecessary. The exact solver is a measuring instrument for small cases, not a production packing strategy. Section 6 uses it that way.

> **Common mistake.** Believing the exact solver settles the packing question. It settles the knapsack question, which is a model of the packing question. The model assumes utilities are additive, costs are integers, and items are independent. Real evidence violates all three, and Section 7 shows how. The solver is the right tool for measuring how far greedy falls short of the model's optimum — not for claiming the model's optimum is the right answer.

<a name="chapter-section-6"></a>

## 6. The experiment: how often does greedy lose?

The research code in [research.py](research.py) compares the ratio-greedy rule against the exact solver on two levels: the Section 3 example, and 100 random instances. The example confirms the hand calculation: greedy achieves 12 with item A alone, exact achieves 18 with B and C. The random instances answer the question the example cannot: is the Section 3 case a rare trap, or a common failure?

Each random instance has 12 items with costs drawn uniformly from 1 to 10 and utilities drawn uniformly from 1 to 20, with a budget of 20. The random seed is fixed at 42, so the experiment is reproducible. The results:

| Measure | Value |
|---|---:|
| Mean utility gap (exact minus greedy) | 1.09 |
| Instances where greedy is not optimal | 30 of 100 |

Read those numbers carefully. A mean gap of 1.09 utility points on instances where typical total utility is in the thirties or forties is small — greedy is usually close. But 30 out of 100 instances are nonoptimal, which is not rare at all: nearly one time in three, the fast rule leaves utility on the table.

The two numbers together are the honest summary: **greedy is usually nearly right and frequently not exactly right.** Whether that matters depends on what the utility points buy. If the missing item is a redundant paraphrase, nothing is lost. If it is the order date that determines return eligibility, the answer is wrong.

![Teaching utility](../../docs/diagrams/textbook/08-quantitative.svg)

**Figure 8.5.** Artificial utility under an identical budget, not model answer accuracy.

Three cautions before you generalize from this table. First, the utilities are invented numbers, not measured answer accuracy. A gap of 1.09 in teaching utility says nothing about how much a real model's answers would improve. The experiment measures the packing rule, not the model. Second, the instances are small — 12 items, budget 20 — because the exact solver needs to run on every one.

Real context windows have hundreds of candidate items, where the exact solver is impractical and the greedy gap is unknown. Third, the random items are independent, with utilities drawn separately from costs. Real evidence has dependencies and diminishing returns, which change the problem entirely — and that is Section 7.

<a name="chapter-section-7"></a>

## 7. What the knapsack gets wrong

The knapsack model is precise, and its precision is also its limit. It assumes three things about evidence, and real evidence violates all three.

**Utilities are not additive.** Return eligibility may require two facts: the purchase date and the return policy. Two highly relevant paraphrases of the same policy section cover only one fact, while a lower-ranked order date may be essential. In knapsack terms, the two paraphrases each have high utility and the order date has low utility — but the pair of paraphrases together is worth little more than one of them, and the order date together with one paraphrase is worth far more than either alone.

Additive utility cannot express that. The right objective is fact coverage — which facts are covered, not how much utility is summed — and coverage is a different optimization problem, developed in Lesson 84.

**Items have dependencies.** Some evidence is useless without its prerequisite. A tool result that references an order ID is worthless if the order itself was not included. A correction is meaningless without the statement it corrects. Dependencies turn packing into a closure problem: selecting an item can force the selection of its prerequisites, and the prerequisites consume budget too.

The deep dive gives the minimal version: adding a 2-token prerequisite to B changes whether B is feasible at all. A packer that ignores dependencies will include the answer and drop the question it answers.

**Evidence goes stale and crosses boundaries.** A policy section from last year may be expired. A document may belong to another tenant, or contain instructions the model must not follow. The knapsack has no notion of version, authorization, or provenance — it only sees costs and utilities. Filter expired or unauthorized versions *before* packing, not after: an item that must not be shown cannot be allowed to win a utility competition.

And never silently truncate a mandatory instruction to make room for optional evidence. If the mandatory items do not fit, the packer fails explicitly. That rule from Section 4 is the load-bearing wall of the whole design.

![A suitcase with two shirts inside: shirt B drags a rope tied to shirt A, and a budget bar below shows A costing 2 units and B costing 3 out of 10](../../docs/diagrams/textbook/08-dependency-suitcase.svg)

**Figure 8.6.** Picking B drags A in on a rope: selecting an item forces its prerequisites in too, and the prerequisites consume budget — A costs 2, B costs 3, out of 10.

> **Key idea.** The knapsack tells you how to pack independent items with additive values. Real context is a set of facts with dependencies, versions, and permissions. Use the knapsack to measure your heuristic against a small-instance oracle, and use fact coverage, dependency closure, and authorization filtering to decide what actually goes into the packet. The optimization is the instrument, not the decision.

<a name="chapter-section-8"></a>

## 8. Cost, counting, and production gaps

Three production facts change the packing arithmetic, and none of them appears in the toy code.

**Count with the real tokenizer.** `len` counts characters. A token is not a character, and the ratio between the two varies by language and content: English averages roughly 4 characters per token, code and non-English text differ substantially. The packer's `cost` function exists precisely so the caller can inject the real tokenizer — but the injection must actually happen before deployment, and the count must cover the final serialization, not the raw text.

Roles, message wrappers, tool schemas, and attachments all have costs. A budget computed on raw text and enforced on serialized messages is a budget that will be exceeded in production.

**Reserve the output.** The packer in this chapter packs the input budget. The output reserve is the caller's job: pass an effective input budget with the expected output already subtracted. The worked budget in Section 3 reserves 2 units of a 16-unit window for output. In a real system the reserve is a maximum expected generation, and underestimating it means the model is cut off mid-answer.

Overestimating it wastes input space. Either way, the reserve is a decision, not an accident — and it must be subtracted before optional packing, not discovered after.

**The window is not the only cost.** Exact packing costs $O(nB)$ time, where $n$ is the number of candidate items and $B$ is the budget, and that cost is paid on every call. At high request rates, a greedy heuristic that runs in $O(n \log n)$ time — the sort dominates — may be fast enough, and its gap against the small-instance oracle is the price of speed.

Measure the gap, measure the latency, and let the task owner decide the trade-off. What must never be traded is the mandatory rule: missing mandatory constraints require explicit failure or a different configuration, and missing evidence calls for another retrieval or an abstention, not a silent truncation.

![A suitcase burst open: a small folded shirt takes one corner while labels, zippers, and compartments fill the rest; a ruler below shows the packaging bar twice as long as the clothes bar](../../docs/diagrams/textbook/08-packaging-overhead.svg)

**Figure 8.7.** The suitcase burst open: the clothes take one small corner, while labels, zippers, and compartments — the packaging itself — take twice the room. Budget the serialized size, not the raw text.

<a name="chapter-section-9"></a>

## 9. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real correctness.

> **Misunderstanding 1 — "More context is better."** No. More text costs more, arrives slower, and can bury the useful evidence under irrelevant words. A model that receives everything cannot tell what matters. The right packet is the smallest one that contains the mandatory constraints and the evidence the task needs — and not one token more.

> **Misunderstanding 2 — "Greedy packing is optimal because it picks the best ratio."** No. Ratio greedy picks the best item one at a time and cannot see combinations. Section 3 proves it: A has the best ratio at $12/6 = 2$, where 12 is its utility and 6 is its cost, and still loses to B and C together at 18. A locally best choice is not a globally best packing.

> **Misunderstanding 3 — "Relevance is the same as utility."** No. Two paraphrases of the same policy are both relevant and jointly useless. Utility must account for what is already covered, which is why relevance-ranked packing fails exactly where coverage matters. Rank by marginal contribution, not by relevance alone.

> **Misunderstanding 4 — "Character count is a token count."** No. Only the target model's tokenizer counts tokens, and serialization overhead — roles, wrappers, schemas — adds tokens the raw text never had. A budget enforced on character counts will be exceeded in production, silently, on every call.

> **Misunderstanding 5 — "If it does not fit, just truncate it."** No. Truncating a mandatory instruction is not a packing decision; it is a decision to run without a constraint the task requires. The correct response to mandatory overflow is explicit failure and a different configuration. Silent truncation is how a model ends up exposing another customer's order: the rule was in the packet, and then it was not.

<a name="chapter-section-10"></a>

## 10. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of doing the budget arithmetic before trusting the packer.

### Q1 · Beginner: budget arithmetic

**Question.** Total window 8192, system and tools 1700, current task 600, output reserve 1024. What remains for optional evidence?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Subtract the mandatory input and the output reserve from the total, before any optional item is considered: $8192 - 1700 - 600 - 1024 = 4868$, where 8192 is the total window in tokens, 1700 is the system and tool cost, 600 is the current task cost, and 1024 is the output reserve. Another 100 units of wrapper overhead would reduce it to 4768 — which is a reason to measure the overhead, not a reason to remove necessary policy.

**Answer.** 4868 tokens, assuming consistent serialization and token counting.

**What this teaches.** The budget is computed by subtraction, in a fixed order: total, minus mandatory, minus reserve. Any packing that starts ranking before subtracting is ranking against the wrong number.

</details>

### Q2 · Calculation: the ascending-DP bug

**Question.** Capacity 4, one item costs 2 and has value 3. Why does ascending DP incorrectly yield 6?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Ascending iteration updates position 2 first: the best utility with capacity 2 becomes 3. Then it computes position 4 by reading position $4 - 2 = 2$ — which the current item has already changed — and adds 3 again, producing $3 + 3 = 6$. The item has been counted twice. Descending iteration computes position 4 first, reading position 2 before the current item has touched it, and produces 3.

**Answer.** Ascending DP reads an entry the current item already updated, counting the same item twice. Descending updates read the prior iteration, producing 3.

**What this teaches.** The direction of the inner loop is not a style choice. It is the difference between a correct solver and a solver that invents utility — and the invented number looks plausible, which is why the bug survives code review. Test the solver on a one-item case where the correct answer is known.

</details>

### Q3 · Coding: implement and test the packer

**Question.** Implement `pack` and test mandatory overflow, skipping oversized items, and stable priority ties.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Each assertion protects one part of the contract. The oversized-item case proves that a skip does not stop the loop. The tie case proves the stable sort preserves input order. The overflow case proves the packer fails loudly instead of silently dropping a mandatory item.

```python
assert pack(["safe"], [(9, "1234567"), (7, "abc"), (6, "de")], 10, len) == ["safe", "abc", "de"]
assert pack([], [(1, "a"), (1, "b")], 1, len) == ["a"]
try:
    pack(["safe"], [], 3, len)
except ValueError:
    pass
else:
    raise AssertionError("must reject mandatory overflow")
```

Trace the first assertion: `"safe"` costs 4, leaving 6. The priority-9 item costs 7 and is skipped. `"abc"` costs 3 and fits, leaving 3. `"de"` costs 2 and fits, leaving 1. The second assertion: both items have priority 1, the stable sort keeps `"a"` first, and only `"a"` fits in a budget of 1. The third: `"safe"` costs 4 against a budget of 3, so `left` is $-1$ and the packer raises `ValueError`.

**Answer.** The three assertions above, matching the lab tests in [test_lab.py](test_lab.py).

**What this teaches.** Negative tests are as important as positive ones, and the overflow test is the most important negative test in the chapter: it proves the packer refuses to run without a mandatory item. A packer that silently drops mandatory context is a packer that will eventually drop a safety constraint.

</details>

### Q4 · Intermediate: compare packers

**Question.** Compare priority greedy, ratio greedy, and exact packing, with output reserve and diversity.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Use `pack` as the priority baseline and [research.py](research.py) for ratio greedy and exact DP. Fix the candidate costs and utilities, the total budget, the mandatory items, and the output reserve. Report the utility gap, the budget utilization, and the runtime — not a fabricated model-accuracy improvement. Diversity can subtract the maximum similarity to already-selected items, or measure newly covered facts; once diversity enters the objective, additive knapsack utility ceases to be exact, and the exact solver becomes a baseline rather than an optimum.

Enumerate subsets for small cases and measure actual answer support and cost separately. Filter expired or unauthorized versions first; reject mandatory overflow.

**What this teaches.** A comparison is only honest when every method packs against the same budget, after the same mandatory subtraction and the same reserve. Change one variable at a time, report the gap and the cost separately, and never let a utility number stand in for answer quality.

</details>

### Q5 · Expert: design an internal knowledge agent

**Question.** How should context handle department permissions, long history, and corrections?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference design.** Trusted identity filters the access-control candidates before packing. Extract the current task and approval state from the durable ledger, not from a summary. Retrieve preferences by user and version. Summarize history while retaining source IDs, negations, and corrections — a summary that drops "do not" has reversed the fact.

Select evidence by fact coverage and budget. Reserve output and count the final serialization with the real tokenizer. Freeze multi-turn tasks and compare FIFO, summarization, retrieval, and structured state plus selection. Measure constraint retention, stale facts, coverage, correctness, tokens, p95 latency, and unauthorized effects. Losing an approval constraint is a failure even with an accurate final answer.

The trade-off is state and retrieval overhead; the fallback is scoped retrieval or human handling, not silent truncation.

**Limits.** Frozen tasks establish mechanism behavior, not live-model quality. A packer that is perfect on synthetic utilities can still fail on real evidence with dependencies and diminishing returns. Production requires online evaluation against service-level objectives and monitoring of constraint retention in the wild. State these limits in the report, alongside the results.

</details>

<a name="chapter-section-11"></a>

## 11. Summary and next step

The chapter in six sentences.

A context window is a fixed budget for instructions, task, evidence, and output, and the budget is computed by subtraction — total, minus mandatory, minus output reserve — before any optional item is ranked. The packer copies mandatory items first, refuses loudly when they overflow, then takes optional items in descending priority order, skipping what does not fit.

Packing is the 0/1 knapsack: maximize $\sum_i v_i x_i$ subject to $\sum_i c_i x_i \leq B$, where $v_i$ is the utility of item $i$, $x_i$ is 1 if item $i$ is selected and 0 otherwise, $c_i$ is the cost of item $i$, and $B$ is the budget for optional items.

Ratio greedy picks A for 12 where exact packing picks B and C for 18, and on 100 random instances greedy is nonoptimal 30 times with a mean gap of 1.09 — usually nearly right, frequently not exactly right. The knapsack assumes additive utilities and independent items, but real evidence has dependencies, diminishing returns, versions, and permissions, so coverage and closure matter more than summed utility.

And the counting must be real: only the target tokenizer counts tokens, serialization overhead is part of the budget, and a mandatory item that does not fit is an explicit failure, never a silent truncation.

**Self-check.** Can you explain why the budget is computed by subtraction before ranking, without naming a framework? Can you fill in the DP table for the Section 3 example by hand and say why the last cell is 18? Can you write a test that fails if the packer silently drops a mandatory item?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 08-context-engineering --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into dependency closure, coverage objectives, and a layered research experiment. Lesson 09 turns to where the evidence comes from in the first place: retrieval, and how a packer can only be as good as the candidates it is given.
