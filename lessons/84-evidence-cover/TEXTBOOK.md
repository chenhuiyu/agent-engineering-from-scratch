# Cover every fact, or say what is missing

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** L3 · **Suggested time:** 90–180 min with the exercises · **Prerequisites:** Lessons 37 (grounding), 83 (MMR)

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have run budgeted evidence coverage by hand on three documents and watched the greedy rule spend its budget on the wrong document. Second pass: Sections 5–9, then try the research assignment in the [core lesson](README.md).

The mathematics in Sections 7 and 8 is the reason the engineering in Sections 5 and 6 exists: the greedy rule is a local decision about ratios, and the formulas show exactly where a good ratio stops being a good choice.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A fluent answer with nothing behind it](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the cover](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: why gain per cost, not largest gain?](#chapter-section-6)
- [7. From code to diminishing returns](#chapter-section-7)
- [8. The mathematics of greedy: the gap and the guarantee that does not transfer](#chapter-section-8)
- [9. The cost of checking coverage](#chapter-section-9)
- [10. Greedy, exhaustive search, and mandatory facts](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A fluent answer with nothing behind it

An answer needs price and warranty. The budget buys one source. Can the answer report both facts as verified?

![Three-panel example: Required facts — Price P and warranty W — Each fact needs its own evidence. / The budget is one — A covers P; B covers W — Each costs one; pick A first. / Report the gap — P covered; W missing — A price citation cannot prove a warranty.](../../docs/diagrams/textbook/84-mobile-example.svg)
**Figure 84.1.** A price citation cannot prove a warranty.

Imagine you run a research agent that answers multi-hop questions with citations. A user asks: "Which drug was approved first, and by which agency, and in which year?" The agent answers fluently: the drug, the agency, the year, each with a citation marker. The answer reads like a sourced fact.

Then a reviewer checks the citations. The first marker points to a page that names the drug. The second points to the same page. The third points to a press release that mentions the agency but not the year. The year — one of the three facts the question required — has no source at all. The answer is fluent, confident, and one third unsupported.

This is the failure that budgeted evidence coverage exists to prevent. A multi-hop answer is not one claim; it is a set of required facts, and each fact needs its own evidence. A retriever that returns the most relevant documents can easily return three documents that all support the same fact while a second fact goes uncovered.

Coverage is a different problem from relevance: it asks whether every required fact has at least one supporting document in the set, under a budget that limits how much you can take. And when the budget runs out with facts still uncovered, the honest answer is not a fluent guess — it is the list of what is missing.

> **Key idea.** A citation is a claim about a source. Coverage is a fact about a set. Never let a fluent answer stand in for a covered one: check every required fact against the selected documents, and report the uncovered ones by name.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any code, five words. Learn them properly and the rest of the chapter is arithmetic.

### required fact

A required fact is one atomic claim the answer must support: $x$, $y$, $z$, each identified by an id. Here a fact is atomic, meaning it cannot be split into smaller claims that need separate evidence, and the set of required facts is fixed before selection begins. A question that needs three facts has three ids, not one paragraph.

### candidate

A candidate is a document that may support some of the required facts: $d$, with a cost $c(d)$ and a fact set $F(d)$. Here $c(d)$ is the cost of including the document — tokens, money, latency — and $F(d)$ is the set of required facts the document actually supports. A document that mentions a fact without supporting it does not cover that fact: a title is not evidence.

### coverage

Coverage is the set of required facts that at least one selected document supports. A fact is covered when it appears in the fact set of some selected document. A fact covered twice is still covered once: overlap does not add coverage, and that is the whole difficulty of the problem.

### marginal gain

The marginal gain of a candidate is the number of still-uncovered facts it would newly cover: $|F(d) \cap U|$, where $U$ is the set of facts still uncovered. Here $|\cdot|$ counts the elements of a set, $\cap$ is the intersection, and $U$ shrinks as documents are selected. A document's marginal gain falls as other documents cover its facts — the same document is worth less the second time you consider it.

### density

The density of a candidate is its marginal gain divided by its cost: $|F(d) \cap U| / c(d)$. Here the density is facts per unit of budget. The greedy rule in this chapter always picks the feasible candidate with the highest density, and Section 6 shows why that rule can fail.

Notice what the definitions already imply. Coverage is a property of a **set** of documents, not of any single document: no document can be judged alone, because its value depends on what is already covered. Density is a ratio, and ratios are treacherous: a document covering five facts for a cost of three has a higher density than one covering three facts for a cost of two, but the cheaper document may be the better buy when the budget is tight.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Take three documents and three required facts, $x$, $y$, and $z$. The candidates are:

| Doc | Cost $c(d)$ | Facts $F(d)$ | Density $|F(d)| / c(d)$ |
|---|---|---|---:|
| a | 2 | $\{x, y\}$ | 1.0 |
| b | 1 | $\{z\}$ | 1.0 |
| c | 2 | $\{x\}$ | 0.5 |

The budget is $3$. The rule at each step: among the candidates that fit in the remaining budget and cover at least one still-uncovered fact, pick the one with the highest density — marginal gain divided by cost — breaking ties alphabetically.

**Step 1.** Nothing is covered yet, so the uncovered set is $U = \{x, y, z\}$ and every candidate's marginal gain is its full fact count. The densities are a: $2 / 2 = 1.0$, b: $1 / 1 = 1.0$, c: $1 / 2 = 0.5$. Documents a and b tie at $1.0$, and the tie is broken alphabetically, so pick **a**. The remaining budget is $3 - 2 = 1$, and the uncovered set is $U = \{z\}$.

**Step 2.** The remaining budget is $1$. Document b costs $1$, fits, and covers $z$, which is still uncovered: its marginal gain is $1$ and its density is $1 / 1 = 1.0$. Document c costs $2$, which exceeds the remaining budget of $1$, so it is not feasible — the rule does not consider it at all. Pick **b**. The remaining budget is $1 - 1 = 0$, and the uncovered set is empty.

The result is $([\text{a}, \text{b}], \emptyset)$: documents a and b selected, no facts uncovered, total cost $2 + 1 = 3$, exactly the budget. Document c was never selected, and that is correct: c covers only $x$, which a already covered, so c's marginal gain was zero from the moment a was picked. A document that adds nothing is worth nothing, whatever its density was at the start.

![Packing the lunchbox](../../docs/diagrams/textbook/84-lunchbox.svg)
**Figure 84.2.** Cards a and b cover x, y and z for cost 2 + 1 = 3; card c covers only x, which a already covered, so it adds 0 new facts.

Now run the same documents at other budgets. These are the actual outputs of the reference implementation:

| Budget | Selection | Uncovered | What happened |
|---:|---|---|---|
| 0 | $[]$ | $\{x, y, z\}$ | Nothing fits, nothing is covered |
| 1 | $[\text{b}]$ | $\{x, y\}$ | Only the cheapest document fits |
| 2 | $[\text{a}]$ | $\{z\}$ | The tie-break picks a over b, then the budget is gone |
| 3 | $[\text{a}, \text{b}]$ | $\emptyset$ | Full coverage, exactly on budget |
| 5 | $[\text{a}, \text{b}]$ | $\emptyset$ | Extra budget buys nothing new |

Read the budget-2 row carefully, because it shows the tie-break doing real work. At budget $2$, both a and b are feasible in step 1, both have density $1.0$, and a wins alphabetically. Then the budget is $0$ and the loop stops, leaving $z$ uncovered. Had b won the tie, the result would have been $[\text{b}]$ with $\{x, y\}$ uncovered — the same count of uncovered facts, but a different set.

The tie-break does not change how many facts are covered; it changes **which** facts are left uncovered. Ties are not cosmetic.

The budget-5 row shows the other side of the same coin. With more budget than the problem needs, the selector stops as soon as everything is covered — the loop condition is `while left`, not `while budget remains`. Extra budget does not buy extra documents, and it should not: selecting a document that adds no new facts would spend tokens, add latency, and add nothing to the answer. Coverage is a goal to reach, not a budget to spend.

One more run, because it sets up Section 5. Ask for a fact no document covers: `cover({"q"}, docs, 1)` returns `([], {"q"})`. No candidate covers $q$, so no candidate is ever feasible, the loop never selects anything, and the uncovered set is returned exactly as it was given. The function does not fail, does not guess, and does not pretend. An uncovered fact is reported, not hidden — and that report is the most important output the function produces.

<a name="chapter-section-4"></a>

## 4. Building the cover

Here is the complete selector. It is short, and you should read every line of it, because there is nothing else hiding behind it.

```python
def cover(required, candidates, budget):
    if type(budget) is not int or budget < 0 or any(type(cost) is not int or cost <= 0 for cost, _ in candidates.values()):
        raise ValueError("invalid budget")
    left = set(required)
    remaining = dict(candidates)
    out = []
    while left:
        feasible = [d for d, (c, f) in remaining.items() if c <= budget and left & f]
        if not feasible:
            break
        best = min(feasible, key=lambda d: (-len(left & remaining[d][1]) / remaining[d][0], d))
        cost, facts = remaining.pop(best)
        budget -= cost
        left -= facts
        out.append(best)
    return out, left
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

The validation line guards three ways the input can be meaningless. `type(budget) is not int` insists the budget is a genuine integer — a budget is a count of cost units, not a measurement. `budget < 0` rejects a negative budget. And the `any(...)` check walks every candidate, requiring each cost to be a genuine integer and strictly positive: `cost <= 0` is rejected.

A zero-cost document would break the density — division by zero — and a negative-cost document would be nonsense: selecting it would increase the budget. Any failure raises `ValueError("invalid budget")`, and the selector refuses to run rather than returning a coverage built on broken costs.

`left = set(required)` copies the required facts into the uncovered set. Note that it is a copy: the caller's set is never modified. `remaining = dict(candidates)` copies the candidate dictionary for the same reason. `out = []` starts the selected list empty.

The loop condition is `while left`: keep going while any required fact is still uncovered. The loop does not run on the budget — it runs on the uncovered set. That is why the budget-5 row in Section 3 stopped after two picks: once `left` is empty, the loop ends, whatever budget remains.

Inside the loop, `feasible = [d for d, (c, f) in remaining.items() if c <= budget and left & f]` builds the list of candidates that can be picked now. Two conditions, both load-bearing. `c <= budget` is the budget check: a document that costs more than the remaining budget cannot be picked now, and it is not discarded — it stays in `remaining`, in case the budget were larger, though in this loop the budget only shrinks, so a document that is unaffordable now will never become affordable later. `left & f` is the coverage check: the document's fact set must intersect the uncovered set.

A document that covers only already-covered facts has an empty intersection, so it is not feasible — the selector never picks a document that adds nothing. If no candidate is feasible, `break` ends the loop, and the function returns whatever was selected plus the facts still uncovered. That `break` is the honest exit: it reports the gap instead of failing or guessing.

`best = min(feasible, key=lambda d: (-len(left & remaining[d][1]) / remaining[d][0], d))` picks the winner. The key is a pair: first the negated density, so the highest density wins (because `min` on a negated value is a maximum on the original), and then `d` itself, the document id, as the tie-breaker.

The density is `len(left & remaining[d][1]) / remaining[d][0]`: the size of the intersection between the uncovered set and the document's facts — the marginal gain — divided by the document's cost. Note that the numerator uses the **current** uncovered set, not the original fact set: the density is recomputed every round, and it falls as facts get covered.

That recomputation is the difference between this selector and a simpler one that sorts by initial density once and never looks again. Ties are broken alphabetically, deterministically, exactly as in Lesson 83.

The last four lines execute the pick. `cost, facts = remaining.pop(best)` removes the winner from the pool — a document can never be selected twice. `budget -= cost` spends the budget. `left -= facts` removes the winner's facts from the uncovered set. `out.append(best)` records the pick. Then the loop repeats with a smaller budget and a smaller uncovered set.

The function returns `(out, left)`: the selected document ids in selection order, and the set of facts still uncovered. The order is information: the first element is the best first buy, and each later element is the best buy given everything before it. And the second element is the most important output of all — the list of facts the answer cannot support, which is what the system must either retrieve more for or admit it does not know.

### Trying it with the handbook example

Run the selector on the three documents from Section 3 with budget $3$:

```python
docs = {"a": (2, {"x", "y"}), "b": (1, {"z"}), "c": (2, {"x"})}
cover({"x", "y", "z"}, docs, 3)
# (["a", "b"], set())
```

The output matches the hand computation exactly: $[\text{a}, \text{b}]$ selected, nothing uncovered. Now check the edges. `cover({"x", "y", "z"}, docs, 0)` returns `([], {"x", "y", "z"})` — a zero budget selects nothing. `cover({"x", "y", "z"}, docs, 1)` returns `(["b"], {"x", "y"})` — only the cheapest document fits. `cover({"q"}, docs, 1)` returns `([], {"q"})` — a fact no document covers stays uncovered, and the function reports it rather than failing.

### What this code is not

This is not a retriever. Nothing here searches or ranks against a query — the candidates arrive ready-made with their costs and fact sets, and the selector only decides which of them to keep. This is not an optimiser either: the greedy loop never looks ahead, never revisits a pick, and Section 6 shows a case where that costs it the best set.

And this is not a verifier: the fact sets are taken as given, and if a document's fact set claims support it does not have, the selector will faithfully cover a fact with no real evidence. Coverage by id is only as good as the ids.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A selector that only works when the facts are clean is a demo. The interesting part of the design is what it refuses to do, and what it silently assumes.

**A zero or negative cost.** The validation rejects any candidate with `cost <= 0`, and the reason is the density: marginal gain divided by cost. A zero-cost document would divide by zero, and a negative-cost document would have a negative density that the `min` would treat as the best — selecting it would increase the budget, which is nonsense.

If your cost model can produce zero — a cached document, a free lookup — decide what zero means before the selector sees it: assign a minimum cost of one unit, or handle free documents as a separate pre-selection step. Do not let a zero reach the division.

**A fact no document covers.** `cover({"q"}, docs, 1)` returns `([], {"q"})`: the loop finds no feasible candidate, breaks, and returns the uncovered fact. That is correct, and it is also a fork in the road. The uncovered fact is either a retrieval failure — the evidence exists somewhere and was not found — or a genuine gap — the fact cannot be verified from any available source.

The selector cannot tell the two apart, and it should not try. Its job is to report the fact by name. What happens next — more retrieval, a different source, or an abstention — is a decision for the caller, and Section 10 returns to it.

**Overlap that wastes the budget.** Overlap is the quiet way this selector loses money. Consider three documents: D costs $2$ and covers $\{x, y\}$, E costs $2$ and covers $\{y, z\}$, F costs $3$ and covers $\{x, z\}$, with budget $4$. Step 1: D and E tie at density $2 / 2 = 1.0$, F is $2 / 3 \approx 0.667$, so D wins alphabetically.

Step 2: the remaining budget is $2$; E's marginal gain is now $1$ (only $z$ is new), so its density is $1 / 2 = 0.5$; F's is $1 / 3 \approx 0.333$. E wins, and the result is $([\text{D}, \text{E}], \emptyset)$ — full coverage for cost $4$. Notice what happened to E's density: it fell from $1.0$ to $0.5$ the moment D was picked, because D took $y$.

The selector recomputes the density every round for exactly this reason. Recomputation is not an optimisation; it is the algorithm.

**A tie that changes which facts are left uncovered.** Section 3 showed this at budget $2$: a and b tie at density $1.0$, a wins alphabetically, and $z$ is left uncovered. The tie-break does not change how many facts are covered, but it changes which ones. That matters because uncovered facts are not interchangeable: "we could not verify the year" is a different admission from "we could not verify the drug".

If the facts have different importance, the tie-break should reflect it — a priority order, a weight, a mandatory flag — rather than the alphabet. The code's alphabetical tie-break is deterministic and testable, which is good; it is also arbitrary, which is worth knowing before you ship it.

**A budget that is spent but not sufficient.** With budget $1$, the selector picks b and leaves $\{x, y\}$ uncovered. That is the right behaviour — a partial cover is better than no cover — but it creates a downstream obligation: show a partial answer with the gaps marked, retrieve more, or abstain. The worst response is to show the partial answer as if it were complete. The uncovered set is returned for a reason: it is the list of claims the answer must not make.

> **Common mistake.** Treating the selected documents as the evidence. The selected documents are the *candidates* for evidence. Real evidence is a span in a document that supports a specific fact, checked by a verifier — Lesson 37. A document id in the selected list means "this document claims to cover these facts", not "these facts are proven". Coverage by id is a planning step, not a proof.

<a name="chapter-section-6"></a>

## 6. The hard question: why gain per cost, not largest gain?

The greedy rule picks the highest **density** — marginal gain divided by cost — rather than the largest marginal gain. A natural question is why. The largest gain feels more direct: cover the most facts you can, as fast as you can. The density feels fussy: why divide by the cost when the goal is coverage? The answer is that the budget is the constraint, and the density is the only rule that respects it.

Work it through on a counterexample where the two rules disagree. The budget is $4$. Document X costs $3$ and covers five facts, $\{f_1, f_2, f_3, f_4, f_5\}$. Documents Y and Z each cost $2$ and cover three disjoint facts each: Y covers $\{g_1, g_2, g_3\}$, Z covers $\{h_1, h_2, h_3\}$. There are eleven required facts in total.

The largest-gain rule picks X first: five new facts, more than any other document. Then the remaining budget is $4 - 3 = 1$, and neither Y nor Z fits — each costs $2$. The result is five facts covered, six uncovered, budget $1$ wasted on nothing.

The density rule computes the ratios: X is $5 / 3 \approx 1.667$, Y is $3 / 2 = 1.5$, Z is $3 / 2 = 1.5$. X still wins — its density is the highest — so the density rule picks X too, and ends with the same five facts covered and six uncovered. The reference implementation confirms it: `cover` returns `(["X"], {"g1", "g2", "g3", "h1", "h2", "h3"})` on this input.

Wait — the density rule fails here too? Yes, and that is the point of the section. The density rule is better than the largest-gain rule in general, but it is still greedy, and greedy can fail. The optimal choice is Y and Z together: six facts covered for a total cost of $2 + 2 = 4$, exactly the budget, leaving only X's five facts uncovered.

The greedy set covers five facts; the optimal set covers six. Greedy reaches $5 / 6 \approx 0.833$, about 83%, of the optimum — and it spends the whole budget to do it.

So why density at all, if it fails on this example? Because the failure is about **which** document is picked first, not about the rule's logic. The density rule asks the right question — "how many new facts does each unit of budget buy?" — and on most instances the right question gives the right answer.

The largest-gain rule asks the wrong question: it ignores the budget entirely. The density rule fails here because X's ratio is genuinely the best single buy, and the best single buy is not part of the best pair. No rule that picks one document at a time without looking ahead can avoid that failure.

> **Key idea.** Density asks how many new facts each unit of budget buys. It is the right question under a budget, and it still fails sometimes — because the best single buy is not always part of the best set. A greedy rule cannot see that, whatever it divides by.

<a name="chapter-section-7"></a>

## 7. From code to diminishing returns

The density is recomputed every round, and that recomputation has a shape: the marginal gain of a document can only fall as other documents are selected. This section makes that shape visible, because it is the reason the selector must recompute — and the reason the greedy rule is myopic.

Take the overlap example from Section 5: D costs $2$ and covers $\{x, y\}$, E costs $2$ and covers $\{y, z\}$, F costs $3$ and covers $\{x, z\}$, budget $4$. Before anything is selected, the densities are D: $2 / 2 = 1.0$, E: $2 / 2 = 1.0$, F: $2 / 3 \approx 0.667$.

After D is selected, the uncovered set is $\{z\}$, and the densities become E: $1 / 2 = 0.5$, F: $1 / 3 \approx 0.333$. E's density halved — not because E changed, but because D took $y$, the fact E shared with it. The value of a document depends on what is already covered, and it depends in one direction only: down.

Write that as a rule. Let $U$ be the uncovered set before a pick, and $U'$ the uncovered set after. For any remaining document $d$, the new marginal gain is $|F(d) \cap U'|$, and since $U' \subseteq U$, the intersection can only shrink: $|F(d) \cap U'| \leq |F(d) \cap U|$.

Here $\subseteq$ means "is a subset of", and the inequality says the new gain is at most the old gain. The density therefore never rises between rounds — it stays the same or falls. A document that was a bad buy at the start can never become a good buy later.

A document that was a good buy can become a bad one, the moment another document covers its facts.

That one-directional movement has a practical consequence: the selector never needs to reconsider a document it rejected for being too expensive in density terms, because its density will only get worse. But it also has a sting, which is the counterexample of Section 6 in another form. When X is picked first, Y and Z do not become more attractive — their densities stay $1.5$, because their facts are disjoint from X's.

The problem is not that their densities fell; it is that the budget fell, from $4$ to $1$, and they no longer fit. The density rule tracks the value of documents, not the affordability of combinations. A pair of documents that is jointly affordable and jointly valuable is invisible to a rule that looks at one document at a time.

![Sharing the fact y](../../docs/diagrams/textbook/84-shared-token.svg)
**Figure 84.3.** D takes the shared fact y from E, and E's density halves from 1.0 to 0.5 per unit — same document, half the value.

There is a second shape worth seeing, and it is about the budget rather than the gain. The budget falls by the cost of each pick, paid in full whether the document covers five new facts or one. In step 2 of the main example, b costs $1$ and covers one new fact, $z$ — a density of $1.0$, the same as a's first-step density.

But b's single fact is the last uncovered fact, and without it the answer is incomplete. The density does not know that $z$ is the last fact; it only knows the ratio. If some facts are mandatory — the year, in the Section 1 story — they need a constraint, not a ratio. Section 10 returns to mandatory facts.

<a name="chapter-section-8"></a>

## 8. The mathematics of greedy: the gap and the guarantee that does not transfer

Section 6 showed greedy covering five facts where six were possible. This section measures that gap, states the classical guarantee for a related problem, and explains why the guarantee does not apply here.

First, the gap. On the counterexample, greedy covers $5$ facts and the optimum covers $6$, so greedy reaches $5 / 6 \approx 0.833$ of the optimum — about 83%. In budget terms, greedy needs $7$ units to cover all eleven facts while the optimum needs $4$, a ratio of $7 / 4 = 1.75$. Those are the two honest ways to report the gap: as a fraction of the optimum's coverage, and as a multiple of the optimum's budget. Both numbers come from the same instance, and both are exact.

Second, the classical guarantee. There is a well-known result for the **cardinality-constrained** maximum coverage problem: pick exactly $k$ documents, all with equal cost, to maximise the number of facts covered. For that problem, the greedy rule — always pick the document with the largest marginal gain — achieves at least $(1 - 1/e) \approx 0.632$ of the optimum, where $e$ is Euler's number.

The result is due to Nemhauser and Wolsey, and it is one of the most quoted guarantees in combinatorial optimisation. On the counterexample, greedy reaches $0.833$, which is above $0.632$ — but that comparison is meaningless here, because the guarantee is for the equal-cost cardinality variant, and the counterexample has unequal costs: $3$, $2$, and $2$.

And that is the point. The budgeted variant in this chapter — variable costs, a budget constraint, density as the greedy rule — has **no** such guarantee. The density-greedy can be arbitrarily far from the optimum on adversarial instances: a single expensive document with a slightly higher density can block a combination of cheap documents that together cover far more.

The counterexample shows a gap of $0.833$; other instances can be worse, and no constant bounds them in general. The honest statement is therefore narrower than the one people usually quote: greedy maximum coverage has a $(1 - 1/e)$ guarantee **only** for the equal-cost, fixed-count variant, and the budgeted density version in this chapter does not inherit it.

Anyone who tells you "greedy set cover is within 63% of optimal" without stating the variant is quoting a theorem about a different problem.

Third, the cost of the greedy rule itself. Each round scans all remaining candidates, and the number of rounds is at most the number of candidates $n$. So the running time is $O(n^2 \cdot s)$ in the worst case, where $s$ is the cost of one set intersection. For the small instances in this chapter, that is trivial.

For a production system with thousands of candidates and large fact sets, the intersections dominate, and the standard optimisation is to maintain the marginal gains incrementally — the same caching idea as Lesson 83 — rather than recomputing every intersection every round. The greedy rule is cheap; the set arithmetic is where the time goes.

![Market scale](../../docs/diagrams/textbook/84-market-scale.svg)
**Figure 84.4.** Greedy takes X first: 5 facts for cost 3. Y and Z together cover 6 facts for cost 4 — the best single buy is not the best set.

<a name="chapter-section-9"></a>

## 9. The cost of checking coverage

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what coverage actually costs to verify, because the fact sets in this chapter are taken as given — and in a real system, they are not given at all.

A fact set says "this document supports facts $x$ and $y$". Producing that statement costs something: a human reading the document, a verifier model checking each fact against a span, a rule-based matcher. If verifying one document against one fact costs one check, then building the fact sets for $n$ candidates against $m$ required facts costs $n \cdot m$ checks.

For $n = 100$ candidates and $m = 10$ facts, that is $1,000$ checks. For $n = 10,000$ and $m = 50$, it is $500,000$ checks — and each check may itself be a model call. The selector in this chapter is cheap; the fact sets are expensive. That division of labour is the point of the chapter's design: coverage is a thin selection layer on top of verification, not a replacement for it.

The same reasoning applies to the cost model. The selector assumes every cost is a known integer, but in a real system the cost is usually tokens, known only after retrieval — or estimated before. If the estimate is wrong, the budget arithmetic is wrong: a document supposed to cost $2$ costs $3$, and the selector has overspent. The defence is to measure the actual cost after selection and keep a reserve: never spend the last unit of budget on a document whose cost is estimated rather than measured.

And there is a final cost, which is the cost of the uncovered set itself. Every uncovered fact is a decision the system must make: retrieve more, switch sources, or abstain. Abstention is the cheapest of them, and the one systems are most reluctant to take, because it looks like failure. It is not failure. An answer that says "the year is not verified" is worth more than a fluent answer that invents one. The uncovered set is not a defect in the output; it is the output.

<a name="chapter-section-10"></a>

## 10. Greedy, exhaustive search, and mandatory facts

Greedy density is one rule among several, and choosing between them is a real decision. Here is how they compare.

**Greedy by density** is the rule in this chapter: pick the feasible candidate with the highest marginal gain per cost, recomputing every round. Its strength is speed and simplicity, and on most instances it covers nearly everything the optimum covers — $0.833$ of it on the Section 6 counterexample, and often more. Its weakness is the one Section 8 proved: no general guarantee, and a single expensive document can block a better combination. Use it when the instance is large and a good cover is enough.

**Greedy by largest gain** is the simpler cousin: pick the feasible candidate with the largest marginal gain, ignoring cost. Its strength is that it is the rule the $(1 - 1/e)$ guarantee covers, when all costs are equal. Its weakness is that it ignores the budget entirely, so with unequal costs it will happily spend $3$ on five facts when two documents at $2$ each would cover six. Use it only when the costs really are equal — when the budget counts documents, not tokens. Otherwise, density dominates it.

**Exhaustive search** tries every subset and keeps the best one within budget. Its strength is that it is optimal by construction: on the Section 6 counterexample it finds Y and Z, six facts for cost $4$. Its weakness is cost: there are $2^n$ subsets of $n$ candidates, so it is feasible only for small $n$ — say, fewer than 25 documents.

Use it on small instances, and use it as the ground truth that measures how far greedy is from optimal on your own data. The research assignment in the core lesson does exactly that: enumerate subsets on small labelled fact sets and report the coverage gap.

**Integer programming** is the production answer when the instance is too large for exhaustive search and too important for greedy: maximise covered facts subject to the budget, and hand it to a solver. Its strength is optimality at scales exhaustive search cannot reach. Its weakness is that it needs a solver, a formulation, and time. Use it when the coverage decision is high-stakes and greedy's gap matters.

And then there are **mandatory facts**: facts the answer must not state without evidence, such as the year in the Section 1 story. The greedy rule treats all facts equally, which means it can cover five optional facts and leave one mandatory fact uncovered — and report a good-looking coverage number while doing it.

The fix is a constraint, not a ratio: mark mandatory facts, require them to be covered before any optional fact counts, and abstain if a mandatory fact cannot be covered. A mandatory fact that is uncovered is not a partial success; it is a failed answer. The uncovered set in the return value is where that failure is reported — read it before you show the answer.

The rule for choosing is simple: **use the cheapest rule whose gap you have measured, and measure the gap on your own instances**. Usually that means greedy by density for large instances, exhaustive search for small ones and for measuring greedy, and a solver when the stakes justify it. And whatever you choose, apply the mandatory-fact constraint first: no coverage number is meaningful if it hides an uncovered fact the answer depends on.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real quality.

> **Misunderstanding 1 — "We selected three documents, so the answer is covered."** No. Selection is not coverage. Coverage means every required fact appears in the fact set of some selected document. Three documents can all support the same fact while a second fact goes uncovered — that is the Section 1 failure. Count facts, not documents.

> **Misunderstanding 2 — "Greedy set cover is within 63% of optimal."** No — not without stating the variant. The $(1 - 1/e) \approx 0.632$ guarantee is for the equal-cost, fixed-count variant, where the greedy rule is largest marginal gain. The budgeted density version in this chapter has no such guarantee, and Section 6 shows it reaching $0.833$ on one instance — which proves nothing about the next instance. Quote the variant, or do not quote the bound.

> **Misunderstanding 3 — "The highest-density document is always a good pick."** No. The density is a ratio about one document, and the best single buy is not always part of the best set. In the Section 6 counterexample, X has the highest density at $5 / 3 \approx 1.667$, and picking it blocks the optimal pair Y and Z. A good ratio can be a bad first pick.

> **Misunderstanding 4 — "An uncovered fact means the system failed."** No. An uncovered fact means the system **reported** a gap, which is the honest outcome. The failure is showing an answer as if it were covered when it is not. The uncovered set is not a defect in the output; it is the output. A system that reports its gaps is a system you can trust.

> **Misunderstanding 5 — "Coverage by document id is evidence."** No. A document id in the selected list means the document claims to cover those facts. Real evidence is a span in the document that supports a specific fact, checked by a verifier. If the fact sets are wrong — a title counted as support, a stale index — the selector will faithfully cover a fact with no real evidence. Verify the spans; do not trust the ids.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of tracing a budget by hand before trusting a selection.

### Q1 · Beginner: trace the budget

**Question.** Documents: a costs $2$ and covers $\{x, y\}$, b costs $1$ and covers $\{z\}$, c costs $2$ and covers $\{x\}$. The required facts are $\{x, y, z\}$. What does `cover` return with budget $2$, and with budget $1$?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** With budget $2$: step 1, the densities are a: $2 / 2 = 1.0$, b: $1 / 1 = 1.0$, c: $1 / 2 = 0.5$. Documents a and b tie at $1.0$, and a wins alphabetically. The remaining budget is $2 - 2 = 0$, so the loop ends with $z$ uncovered.

With budget $1$: step 1, a costs $2$ and c costs $2$, so neither fits; b costs $1$, fits, and covers $z$. The remaining budget is $0$, so the loop ends with $\{x, y\}$ uncovered.

**Answer.** Budget $2$: `(["a"], {"z"})`. Budget $1$: `(["b"], {"x", "y"})`. Both verified by running the reference implementation.

**What this teaches.** The tie-break decides which facts are left uncovered, not how many: at budget $2$, a wins the tie and $z$ is the gap; had b won, the gap would have been $\{x, y\}$. And a budget that cannot afford the best document does not fail — it buys what fits and reports the rest.

</details>

### Q2 · Calculation: the greedy gap

**Question.** The budget is $4$. Document X costs $3$ and covers five facts. Documents Y and Z each cost $2$ and cover three disjoint facts each. (a) What does greedy by density select, and how many facts does it cover? (b) What is the optimal selection, and what fraction of it does greedy reach? (c) What budget would greedy need to cover all eleven facts?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** (a) The densities are X: $5 / 3 \approx 1.667$, Y: $3 / 2 = 1.5$, Z: $3 / 2 = 1.5$. X wins, the remaining budget is $1$, and neither Y nor Z fits. Greedy covers five facts and leaves six uncovered. (b) The optimum is Y and Z together: six facts for cost $4$.

Greedy reaches $5 / 6 \approx 0.833$, about 83% of the optimum. (c) With the greedy order, covering all eleven facts needs X, then Y, then Z: $3 + 2 + 2 = 7$. Greedy needs $7 / 4 = 1.75$ times the optimal budget.

**Answer.** (a) `["X"]`, five facts covered, six uncovered. (b) Y and Z, six facts; greedy reaches $5 / 6 \approx 0.833$. (c) Budget $7$, which is $1.75$ times the optimal $4$.

**What this teaches.** A ratio is not a plan: the best single buy can block the best pair. Report the gap both ways — as a fraction of the optimum's coverage and as a multiple of its budget — because the two numbers tell different stories about the same failure.

</details>

### Q3 · Coding: implement and test the cover exits

**Question.** Add tests for the full-cover case, the uncovered-fact case, and the invalid-cost case.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The full-cover test is the lab's own: documents a $(2, \{x, y\})$, b $(1, \{z\})$, c $(2, \{x\})$ with required facts $\{x, y, z\}$ and budget $3$ must return `(["a", "b"], set())` — every fact covered, nothing left. The uncovered test is `cover({"q"}, docs, 1) == ([], {"q"})`: no document covers $q$, so nothing is selected and the fact is reported uncovered.

The invalid test is a zero cost: `cover(set(), {"x": (0, set())}, 1)` must raise `ValueError`, because a zero cost would divide by zero in the density. Note the required set is empty in that test — the validation runs before the loop, so the invalid cost is caught even though there is nothing to cover.

```python
import unittest
from solution import cover

class CoverTest(unittest.TestCase):
    def test_cover(self):
        docs = {"a": (2, {"x", "y"}), "b": (1, {"z"}), "c": (2, {"x"})}
        self.assertEqual(cover({"x", "y", "z"}, docs, 3), (["a", "b"], set()))
        self.assertEqual(cover({"q"}, docs, 1), ([], {"q"}))

    def test_budgets(self):
        docs = {"a": (2, {"x", "y"}), "b": (1, {"z"}), "c": (2, {"x"})}
        self.assertEqual(cover({"x", "y", "z"}, docs, 2), (["a"], {"z"}))
        self.assertEqual(cover({"x", "y", "z"}, docs, 1), (["b"], {"x", "y"}))
        self.assertEqual(cover({"x", "y", "z"}, docs, 0), ([], {"x", "y", "z"}))

    def test_invalid(self):
        with self.assertRaises(ValueError):
            cover(set(), {"x": (0, set())}, 1)
        with self.assertRaises(ValueError):
            cover({"x"}, {"a": (2, {"x"})}, -1)

    def test_overlap(self):
        docs = {"D": (2, {"x", "y"}), "E": (2, {"y", "z"}), "F": (3, {"x", "z"})}
        self.assertEqual(cover({"x", "y", "z"}, docs, 4), (["D", "E"], set()))
```

Trace the overlap test: step 1, D and E tie at density $1.0$, F is $2 / 3 \approx 0.667$, so D wins alphabetically. Step 2, the remaining budget is $2$; E's marginal gain is $1$ (only $z$ is new), density $0.5$; F's is $1 / 3 \approx 0.333$. E wins, and all three facts are covered for cost $4$.

If the implementation used the initial density instead of recomputing, the second pick would be decided on stale densities, and on other inputs that is exactly where the bug shows. Run these against the reference with `python scripts/check.py 84-evidence-cover`, and against your own implementation with `python scripts/check.py 84-evidence-cover --exercise`.

**What this teaches.** The budget tests are the whole chapter in miniature: the same documents, the same facts, a different answer at every budget, decided by arithmetic. And the overlap test shows why the density must be recomputed: E's density halves the moment D is picked, and a selector that does not notice will spend its budget on a fact it already has.

</details>

### Q4 · Intermediate: greedy against exhaustive search

**Question.** Design an experiment that measures how far greedy by density is from optimal on small instances, and that tests the mandatory-fact constraint.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference design.** Generate small labelled instances: 8 to 12 candidates, 6 to 10 required facts, costs drawn from $1$ to $3$, fact sets drawn with controlled overlap — some instances with disjoint facts, some with heavy overlap, some with one expensive high-density document like X in Section 6. For each instance, compute the greedy selection and the exhaustive optimum by enumerating all $2^n$ subsets and keeping the best within budget.

Report the coverage ratio (greedy facts divided by optimal facts) and the budget ratio (the budget greedy would need to match the optimum's coverage, divided by the optimal budget). Aggregate by instance type: disjoint, overlapping, and hub-dominated. The acceptance criterion is not a single number — it is a table, by type, so that the team can see where greedy is safe and where it is not.

Add a mandatory-fact variant: mark one fact per instance as mandatory, and require the selection to cover it before any optional fact counts. Compare plain greedy, greedy with mandatory facts forced first, and exhaustive search with the same constraint. Report how often plain greedy leaves a mandatory fact uncovered while covering optional ones — that count is the failure the constraint exists to prevent. Freeze the instance generator, the seed, and the budget rule before running anything.

**Limits.** Exhaustive search is feasible only for small $n$; the gap on 12-candidate instances does not predict the gap on 10,000-candidate instances. The generated instances are synthetic, and their overlap structure is a choice, not a measurement of any real corpus. The experiment measures the selection rule given true fact sets; it says nothing about fact sets that are wrong, which is the larger source of error in production. State all three limits in the report, alongside the table.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that budgeted evidence coverage improves on top- $k$ relevance ranking for a multi-hop QA system?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze the task suite: the same multi-hop questions, the same corpus, the same relevance scorer, the same budget in tokens, and the same required-fact labels — a list, per question, of the atomic facts a correct answer needs, with mandatory facts marked. Run top- $k$ by relevance and greedy coverage at the same token budget, and compare on the same questions.

Report fact coverage (the fraction of required facts present in the selected set), mandatory-fact coverage separately, answer correctness judged by a frozen checker that verifies each claimed fact against a span, unsupported-claim rate (the fraction of stated facts with no supporting span), and end-to-end latency. Use paired comparisons: for each question, record which method covered more facts, so the comparison measures the method rather than the difficulty of the questions.

Also report the failure mode explicitly: the questions where coverage selected a document that top- $k$ would have ranked higher, and whether the cause was a low-relevance document displacing a relevant one. That failure mode is the price of coverage, and a report that hides it is not a report.

State the limits: the experiment measures selection on a frozen corpus with frozen fact labels, not live retrieval; the fact sets are themselves labels, and a wrong label makes the coverage number wrong; and the checker that judges answer correctness has its own blind spots. A real deployment needs online monitoring of unsupported claims in real answers, not just an offline suite.

**Limits.** Offline selection experiments establish mechanism behaviour, not live-system quality. A coverage rule that wins on the suite can fail on a corpus with a different overlap structure. Production requires the mandatory-fact constraint from Section 10, a verifier that checks spans rather than ids, and a rollback rule written before the numbers arrive — for example, "if the unsupported-claim rate on the live sample exceeds the top- $k$ baseline for two consecutive days, revert to top- $k$". State that rule in the report, alongside the results.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

A multi-hop answer is a set of required facts, and each fact needs its own evidence: in the opening story the year had no source at all, while the drug had two. The greedy rule picks the feasible candidate with the highest density — marginal gain divided by cost — recomputing every round, and on three documents with budget $3$ it selected $[\text{a}, \text{b}]$ for full coverage at exactly the budget.

Density is the right question under a budget, but it still fails: on the counterexample the greedy set covers five facts where the optimum covers six, reaching $5 / 6 \approx 0.833$, and greedy needs $7$ units of budget where the optimum needs $4$. The classical $(1 - 1/e) \approx 0.632$ guarantee belongs to the equal-cost, fixed-count variant and does not transfer to the budgeted density version — quote the variant, or do not quote the bound.

Marginal gains only fall as facts get covered, so the density must be recomputed every round, and a document that adds nothing is never feasible. And the uncovered set is the most important output of all: it is the list of claims the answer must not make, and the honest system reports it instead of hiding it behind fluency.

**Self-check.** Can you trace the greedy rule by hand on three documents at three different budgets? Can you construct the counterexample where greedy covers five facts and the optimum covers six, and explain which pick goes wrong? Can you state exactly which variant the $(1 - 1/e)$ guarantee covers, and why it does not transfer to the budgeted density version?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 84-evidence-cover --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into budgeted maximum coverage, greedy-versus-optimal comparisons, and a layered experiment with overlapping and multi-hop evidence. Lesson 85 turns from covering facts to calibrating confidence — the point where the coverage in this chapter becomes an input to knowing when to abstain.
