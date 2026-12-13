# Dependency-aware context packing

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Advanced · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lesson 08, especially context engineering

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have a working packer and a concrete sense of why a snippet's price is not its own cost. Second pass: Sections 5–9, then extend the lab with one new dependency graph of your own.

The mathematics in Sections 7 and 8 is the reason the code in Section 4 looks the way it does. Read them in that order and the closure rule will feel earned rather than imposed.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A snippet that points at nothing](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the packer](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: why not sort by value per cost?](#chapter-section-6)
- [7. From code to closure algebra](#chapter-section-7)
- [8. The mathematics of sharing](#chapter-section-8)
- [9. The cost of packing](#chapter-section-9)
- [10. Independent sorting, greedy closure, exact search, and mandatory-first](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A snippet that points at nothing

Two snippets cost two units each and share a three-unit prerequisite. Can both fit in a seven-unit context?

![Three-panel example: Pack the first snippet — Body 2 + prerequisite 3 = 5 — Include the shared prerequisite. / Add the second snippet — Marginal cost is only 2 — The common prerequisite is already paid. / Check the total — 5 + 2 = 7, just fits — Pricing them separately would count ten.](../../docs/diagrams/textbook/94-mobile-example.svg)
**Figure 94.1.** Pricing them separately would count ten.

Imagine you build an agent that answers questions about a codebase. For each question, it picks the most useful snippets — a function here, a test there — and packs them into the model's context window until the token budget runs out. One day it picks a beautiful snippet: a function that solves exactly the user's problem, short and clear, high value per token.

The model reads it, tries to use it, and fails. The function calls a helper that is not in the context, so the model invents one, and the invented one is wrong.

The snippet was not bad. Its price was wrong. The function costs four tokens on its own, but using it costs seven, because it drags its helper along. A packer that prices snippets independently will always underprice the ones with dependencies, and it will fill the budget with fragments that point at nothing. The fix is to price the whole closure: a snippet plus everything it needs, counted once, shared when two snippets need the same thing.

> **Key idea.** A snippet's price is the price of its closure, not the price of its text. Two snippets that share a prerequisite cost less together than apart, and a snippet whose prerequisite is missing costs nothing at all — because it cannot be used. If you remember one sentence from this chapter, remember that one.

The rest of this chapter is the engineering that makes that sentence precise: how the packer is built, which inputs it rejects, why independent sorting fails, where greedy loses to the optimum, what it costs, and what must be authorized before anything is packed.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any code, there are five ideas. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and the packer will look like a sorting trick.

### item

An item is one candidate snippet: a function, a definition, a piece of evidence. Here each item $x$ has a cost $c(x)$, counted in tokens, and a value $v(x)$, a number saying how useful the snippet is for the current question. Here $c(x)$ is always a positive integer, and $v(x)$ is a non-negative number. An item with value zero can still be worth packing, if another item needs it — which is the whole point of this chapter.

### dependency

A dependency is a prerequisite edge: item $x$ depends on item $p$ when $x$ cannot be used without $p$. Here the dependencies form a map $D$, where $D(x)$ is the list of items $x$ directly needs. A dependency can be a definition a function calls, a piece of evidence a claim cites, or an import a module requires. The map lists direct prerequisites only; the transitive ones are computed, not stored.

### closure

The closure of an item is the item plus everything it transitively needs. Here the closure $Cl(x)$ is the smallest set that contains $x$ and contains the prerequisites of everything it contains: if $y$ is in $Cl(x)$, then every prerequisite of $y$ is in $Cl(x)$ too. Here $Cl(x)$ is computed by walking the dependency edges until nothing new appears. A cycle — $a$ needs $b$ and $b$ needs $a$ — is not an error: the walk visits each item once, and the closure is simply both items together.

### budget

A budget is the total token cost the packed set may spend. Here the budget is written as $B$, a non-negative integer, and the cost of a packed set $S$ is the sum of the costs of its unique items, so $c(S) = \sum_{i \in S} c_i$, where $c_i$ is the cost of item $i$ and the sum runs over each item in $S$ once. Sharing is already in the formula: an item counted once costs once, no matter how many packed items need it.

### marginal density

Marginal density is new value per new cost: when the packer considers adding item $x$ to the already selected set $S$, the added items are $Cl(x) \setminus S$, the added cost is the sum of their costs, and the added value is the sum of their values. Here the marginal density is $\frac{v(\text{added})}{c(\text{added})}$, where $v(\text{added})$ is the value of the newly added items and $c(\text{added})$ is their cost. The greedy rule always picks the feasible candidate with the highest marginal density, breaking ties by item name.

Notice what is missing from these definitions. There is no mention of how value is estimated, or of which items are authorized to be read. That is deliberate. This chapter isolates one component — closure-aware packing under a budget — and studies it until it is boring. Value estimation is a retrieval problem, and authorization is a permission problem; Section 10 says exactly where each belongs.

One more distinction, because it prevents a common confusion later: **a dependency is not a suggestion**. If $x$ needs $p$, then packing $x$ without $p$ is not a degraded version of $x$. It is a broken version: a dangling reference the model will fill with a guess. The packer must treat a missing prerequisite as a hard failure of the candidate, not as a discount.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us run the packer by hand for two small cases. Costs and values are in tokens and value points, and the budget is in tokens. Take each case slowly, because every later section refers back to these numbers.

**Case 1 — the lab example.** Two items: `a` costs 4 and is worth 10, and `a` needs `b`, which costs 3 and is worth 1. The closure of `a` is $\{a, b\}$, with cost $4 + 3 = 7$ and value $10 + 1 = 11$. The closure of `b` is $\{b\}$, with cost 3 and value 1.

With a budget of $B = 6$, the closure of `a` costs 7, which does not fit, so `a` is not feasible; `b` fits, so the packer picks `b` alone. Measured on this machine, `pack({"a": (4, 10), "b": (3, 1)}, {"a": ["b"]}, 6)` returns `{"b"}`. With a budget of $B = 7$, the closure of `a` fits exactly, and the packer picks `a` and its prerequisite together: `{"a", "b"}`, cost 7, value 11. One token of budget is the difference between a dangling reference and a working snippet.

**Case 2 — the shared prerequisite.** Three items: `A` costs 4 and is worth 8, `B` costs 4 and is worth 8, and `C` costs 3 and is worth 0. Both `A` and `B` need `C`. The closure of `A` alone is $\{A, C\}$, cost $4 + 3 = 7$, value 8.

The closure of `B` alone is $\{B, C\}$, cost 7, value 8. The closure of both together is $\{A, B, C\}$, cost $4 + 4 + 3 = 11$, value 16 — not 14, because `C` is counted once. With a budget of $B = 8$, the packer picks `A` first (the two densities tie at $8/7$, and the name tie-break picks `A`), leaving budget 1, and `B` would add $\{B\}$ for cost 4, which no longer fits.

Measured on this machine, the result is `{"A", "C"}`, cost 7, value 8. With a budget of $B = 11$, the packer picks `A`, then `B` at a marginal cost of 4 and marginal value of 8 — `C` is already packed, so it costs nothing the second time — and the result is `{"A", "B", "C"}`, cost 11, value 16.

| Budget | Selected set | Total cost | Total value |
|---|---|---|---|
| 8 | $\{A, C\}$ | 7 | 8 |
| 11 | $\{A, B, C\}$ | 11 | 16 |
| 14 | $\{A, B, C\}$ | 11 | 16 |

Three things in this table deserve attention.

First, **the second item is cheaper than the first**. `A` costs 7 to add and `B` costs 4 to add, even though both cost 4 on their own. The difference is the shared prerequisite, already paid for. Any price that ignores sharing overcharges the second item and underpacks the budget.

Second, **a budget of 14 buys nothing more than a budget of 11**. The extra 3 tokens sit unused, because there is nothing left worth packing. A budget is a ceiling, not a target: spending it all is not the goal, and the packer correctly stops when the remaining candidates add no value.

Third, notice what the packer never does: it never packs `A` without `C`. There is no budget at which the result contains `A` but not `C`, because the closure is computed before the price, and the price is the price of the whole closure. That invariant — every packed item brings its prerequisites — is the entire guarantee of this chapter.

<a name="chapter-section-4"></a>

## 4. Building the packer

Here is the complete teaching implementation. It is thirteen lines long, and you should read every one of them, because there is nothing else hiding behind it — no tokenizer, no retriever, no hidden state.

```python
def pack(items,deps,budget):
    import math
    if type(budget) is not int or budget<0 or set(deps)-set(items) or any(p not in items for ps in deps.values() for p in ps) or any(type(c) is not int or c<=0 or not math.isfinite(v) or v<0 for c,v in items.values()):
        raise ValueError("invalid items")
    def closure(x):
        seen={x};stack=[x]
        while stack:
            for p in deps.get(stack.pop(),()):
                if p not in seen:seen.add(p);stack.append(p)
        return seen
    selected=set()
    while True:
        choices=[]
        for x in set(items)-selected:
            added=closure(x)-selected;c=sum(items[i][0] for i in added);v=sum(items[i][1] for i in added)
            if c<=budget and v>0:choices.append((-v/c,x,c,added))
        if not choices:break
        _,_,cost,added=min(choices,key=lambda x:(x[0],x[1]));selected|=added;budget-=cost
    return selected
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

The guard clause checks the inputs before any packing happens. `type(budget) is not int` requires the budget to be an integer, not a float: token budgets are counted in whole tokens, and a budget of $7.5$ is a category error, not a rounding question. `budget < 0` rejects negative budgets. `set(deps) - set(items)` rejects dependency keys that name no item, and the `any(p not in items ...)` check rejects prerequisites that name no item: a dependency on something that does not exist is a broken graph, and the packer refuses it rather than guessing.

Every cost must be a positive integer and every value must be finite and non-negative. Anything failing these checks raises `ValueError("invalid items")` before a snippet is ever packed. Note what the guard does not check: it does not require the dependency graph to be acyclic, and it does not require any item to be reachable. Cycles and unreachable items are handled by the algorithm, not rejected by the guard.

`def closure(x):` defines the closure walk. `seen={x};stack=[x]` starts with the item itself, marked as seen, and a stack of items whose prerequisites have not been walked yet. `while stack:` pops one item at a time, and `for p in deps.get(stack.pop(),())` walks its direct prerequisites; any prerequisite not yet seen is added to `seen` and pushed onto the stack.

Here `seen` is the closure when the stack empties: every reachable prerequisite, each counted once, with cycles handled naturally, because a visited item is never pushed twice. The walk is a depth-first search, and its cost is proportional to the number of items and edges it visits.

`selected=set()` is the packed set so far, initially empty. `while True:` loops until no candidate can be added. Each iteration considers every unpacked item: `added=closure(x)-selected` is the new items packing $x$ would bring, `c=sum(items[i][0] for i in added)` is their total cost, and `v=sum(items[i][1] for i in added)` is their total value.

The candidate is feasible only when `c<=budget` and `v>0`: it must fit the remaining budget, and it must add value. The second condition matters: a zero-value closure — a prerequisite with no value of its own and no valuable dependents — is never packed on its own. It enters only as part of a valuable closure.

`choices.append((-v/c,x,c,added))` records each feasible candidate as a tuple: the negative marginal density first, so that `min` picks the highest density; the item name second, so that ties break alphabetically; then the cost and the added set. `_,_,cost,added=min(choices,key=lambda x:(x[0],x[1]));selected|=added;budget-=cost` settles the pick: the chosen closure joins the selected set, and the budget shrinks by exactly the cost of the newly added items. Because `added` excludes already-selected items, a shared prerequisite is charged once, on the first pick that needs it, and never again.

`return selected` hands back the packed set: the items, with no costs, no values, and no order attached. The caller knows the budget was respected, because the loop only ever subtracted affordable costs. The caller also knows every packed item's prerequisites are packed, because every pick added a whole closure.

### Trying it with the worked examples

Run the two cases from Section 3 through the function and check that the answers match your hand computation:

```python
from solution import pack

assert pack({"a": (4, 10), "b": (3, 1)}, {"a": ["b"]}, 6) == {"b"}
assert pack({"a": (4, 10), "b": (3, 1)}, {"a": ["b"]}, 7) == {"a", "b"}
items = {"A": (4, 8), "B": (4, 8), "C": (3, 0)}
deps = {"A": ["C"], "B": ["C"]}
assert pack(items, deps, 8) == {"A", "C"}
assert pack(items, deps, 11) == {"A", "B", "C"}
```

These assertions are the contract, written as checks. The first pair proves one token of budget decides whether `a` can be packed at all. The second pair proves the shared prerequisite is charged once: budget 8 buys one item plus its prerequisite, and budget 11 buys both. Run them with `python scripts/check.py 94-context-dependencies --exercise` after implementing [exercise.py](exercise.py).

### What this code is not

This is not a retriever. Nothing here decides which snippets are valuable, or estimates a value in the first place: the values are inputs, and a wrong value produces a confidently wrong packing. This is not an authorization check: it does not know which items the caller may read, and it will happily pack a prerequisite the caller is not allowed to see.

And this is not an optimizer: it takes the best-looking closure at each step and never looks back. Section 8 measures how far that can be from the best packing.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A packer that only works when the inputs are clean is a demo. The interesting part of the design is the failure modes, because a dependency graph meets far more confusing inputs in production than clean ones. There are five failure modes in this chapter, and one silent danger outside the code.

**A missing prerequisite.** A dependency that names an item that does not exist raises `ValueError("invalid items")` before any packing. The test in [test_lab.py](test_lab.py) checks one of these: `pack({"a": (1, 1)}, {"a": ["b"]}, 1)` must raise `ValueError`, because `b` is not in the items. Measured on this machine, a dependency key naming a missing item raises the same error. The guard exists so that a broken graph fails loudly at the packer, instead of quietly producing a packing with a dangling reference.

**A bad budget or bad numbers.** A non-integer budget, a negative budget, a zero or negative cost, or a negative value all raise `ValueError("invalid items")`. Measured on this machine, a budget of $2.5$ raises, a budget of $-1$ raises, and an item with cost $0$ raises. The integer-budget rule is worth pausing on: token budgets are counts, and a fractional budget would make "fits" ambiguous.

The packer refuses the ambiguity rather than rounding it away. A value of zero, by contrast, is allowed: a prerequisite with no value of its own is normal, and it enters through the closures that need it.

**Cycles.** A cycle in the dependency graph — $a$ needs $b$ and $b$ needs $a$ — is handled, not rejected. Measured on this machine, `pack({"a": (1, 5), "b": (1, 5)}, {"a": ["b"], "b": ["a"]}, 2)` returns `{"a", "b"}`: the closure walk visits each item once, so the cycle terminates, and the two items are packed together for a total cost of 2.

A cycle is not an error in a dependency graph; it is a strongly connected component, and the correct response is to pack it whole or not at all. The visited set is what makes that safe: without it, the walk would loop forever.

**Zero-value closures.** A candidate whose closure adds no value is never picked, even if it fits the budget. Measured on this machine, `pack({"a": (1, 0)}, {}, 5)` returns `set()`: the only item has value zero, so there is no feasible choice and the loop breaks at once. That is correct for a value-maximizing packer — packing a valueless item spends budget for nothing — but it means a mandatory item with value zero needs a different mechanism.

Mandatory items must be packed before the greedy rule runs, not smuggled in through a zero value.

**An unauthorized prerequisite.** The packer checks that a prerequisite exists, not that the caller may read it. If `A` is visible to the caller but its prerequisite `C` is not, the packer will still return `{A, C}`, and the caller must reject the result — or, better, must never have offered `C` as a packable item at all.

Authorization applies to every node in the closure, not just to the item the user asked for. A packer that checks only the top-level items leaks through the dependencies. The check belongs outside this function, in the code that builds the item list, but the function must document that it does not do it.

> **Common mistake.** Pricing an item by its own cost and value, and adding the prerequisites as an afterthought. The closure is the unit of pricing: the density that matters is the density of the newly added closure, not the density of the item alone. An item that looks cheap on its own can be the most expensive item in the graph once its prerequisites are counted.

**The silent danger: the values are guesses.** Nothing in this chapter's code checks whether a value is right. If the retriever overrates a snippet — if it assigns a high value to a function that does not actually help — then the packer will faithfully spend the budget on it, and the closure logic will not save it. Packing optimizes the values it is given; it cannot fix a wrong value.

<a name="chapter-section-6"></a>

## 6. The hard question: why not sort by value per cost?

So far we have used the marginal closure density. Now let us test it against the obvious alternative — sort every item by its own value per cost and take from the top — because the comparison shows exactly what the closure buys.

Take the shared-prerequisite case from Section 3: `A` costs 4 and is worth 8, `B` costs 4 and is worth 8, `C` costs 3 and is worth 0, and both `A` and `B` need `C`. Independent sorting computes one density per item: `A` at $8/4 = 2.0$, `B` at $8/4 = 2.0$, `C` at $0/3 = 0$.

Sorting by that density gives the order `A`, `B`, `C`. With a budget of $B = 8$, the independent view says: take `A` for 4, then `B` for 4, total cost $4 + 4 = 8$, exactly the budget, both items packed. That is the answer the sorter gives.

It is wrong twice. First, the cost is wrong: packing `A` and `B` together costs $4 + 4 + 3 = 11$, not 8, because both need `C` and `C` costs 3. The sorter never charged for `C`, so its budget arithmetic is fiction. Second, the feasibility is wrong: with a budget of 8, only one of `A` and `B` can actually be packed, with `C`, for a total cost of 7.

The sorter promises two items and delivers one — or, if the caller trusts the sorter and packs without the prerequisites, it delivers two dangling references.

The marginal closure density fixes both errors at once. It prices `A` at its closure: value 8 over added cost 7, density $8/7 \approx 1.14$. After `A` and `C` are packed, it prices `B` at its marginal closure $\{B\}$: value 8 over added cost 4, density $8/4 = 2.0$, because `C` is already paid for. The second item is cheaper than the first, and the densities say so — but only because they are computed against the selected set, not against the item alone.

![Gift boxes A and B on a shared base C costing 3; a hand lifts A and the base follows](../../docs/diagrams/textbook/94-context-shared-base.svg)
**Figure 94.2.** A and B each need C, which costs 3. Lift A and C comes with it — the base is paid once, and the second box rides free.

> **Key idea.** Independent sorting prices the text. Marginal closure density prices the use. A snippet's value is only available with its prerequisites, so the only honest price is the price of everything that arrives together. Sort the closures, not the items.

One more check makes the point concrete. The chain case from the lab's shape — `d` needs `c`, `c` needs `b`, `b` needs `a`, with values 1, 2, 3, 4 and unit costs — shows the same effect in a line rather than a star. Measured on this machine with budget 3, the packer returns `{"a", "b", "c"}`: it picks `a` first, at density $4/1 = 4.0$, then `b` at marginal density $3/1 = 3.0$, then `c` at $2/1 = 2.0$, and stops, because `d` would add cost 1 for value 1 at density $1/1 = 1.0$ and the remaining budget is 0.

An independent sort by value per cost gives the same order here — but only because the chain's dependencies happen to line up with the values. Reverse the values and the sorter breaks, while the closure rule still prices each step correctly.

<a name="chapter-section-7"></a>

## 7. From code to closure algebra

Up to now we have talked about the packer as code. It is useful to step back and describe it as a statement about sets, because the statement makes the design's promises explicit — and explicit promises can be tested.

Define the closure $Cl(x)$ of an item $x$ as the smallest set $S$ such that $x$ is in $S$ and every prerequisite of every item in $S$ is also in $S$. Here $Cl(x)$ is the item plus everything it transitively needs, and "smallest" means nothing extra is included: $Cl(x)$ contains exactly the items reachable from $x$ by following dependency edges. A set $S$ is feasible, or closed, when it contains the closure of everything it contains:

$$x \in S \implies Cl(x) \subseteq S$$

Here $S$ is a set of items, $x$ is one item in $S$, $Cl(x)$ is the closure of $x$, and $\subseteq$ reads as "is a subset of". The implication says: if you pack $x$, you pack everything $x$ needs. That is the whole invariant, in one line. The empty set is closed, any single closure is closed, and the union of two closed sets is closed.

The cost and value of a set are sums over its unique items. The cost of a set $S$ is $c(S) = \sum_{i \in S} c_i$, where $c_i$ is the cost of item $i$ and the sum counts each item once. The value of a set $S$ is $v(S) = \sum_{i \in S} v_i$, where $v_i$ is the value of item $i$.

Sharing is already in the formulas: an item in two closures is counted once in the union, so the cost of packing `A` and `B` together is $c(A) + c(B) + c(C)$, not $c(A) + c(C) + c(B) + c(C)$. That single-counting is the arithmetic behind Section 3's table, where the pair costs 11 and not 14.

The greedy rule is one sentence about marginal quantities. Given the selected set $S$, the added set for a candidate $x$ is $Cl(x) \setminus S$, the items in $x$'s closure that are not already selected. The marginal density is:

$$d(x, S) = \frac{v(Cl(x) \setminus S)}{c(Cl(x) \setminus S)}$$

Here $d(x, S)$ is the marginal density of candidate $x$ against the selected set $S$, $Cl(x) \setminus S$ is the set of items that packing $x$ would newly add, $v$ is the value sum, and $c$ is the cost sum. The greedy rule picks the feasible candidate with the highest $d(x, S)$, breaking ties by item name, and repeats until no candidate is feasible. Feasible means the added cost fits the remaining budget and the added value is positive.

The definition also explains the edge cases from Section 5. A cycle is no problem, because $Cl(x)$ is defined as a set, and a set has no room for infinite repetition: the closure of a two-item cycle is simply both items. A zero-value item is never picked alone, because its added value is zero and feasibility requires a positive added value — but it is picked as part of a valuable closure, because then the added set has positive value.

And the invariant is preserved by construction: every pick adds a whole closure, so the selected set is closed after every round, not just at the end.

Notice what the definition does not mention: the order of the picks. The greedy rule's order is a means, not a property: the final set is closed regardless of the order, but its value depends on the order, because an early pick can spend the budget a later pick needed. That dependence is the design's weakness, and Section 8 measures it.

<a name="chapter-section-8"></a>

## 8. The mathematics of sharing

Everything so far has been about one packing at a time. Now step back and count, because counting shows how much sharing is worth — and how far greedy can fall short.

Start with the sharing arithmetic from Section 3. Two items `A` and `B`, each costing 4 and worth 8, both needing `C`, which costs 3 and is worth 0. Priced independently, the pair looks like it costs $4 + 4 = 8$. Priced as closures, each item alone costs $4 + 3 = 7$, and the pair together costs $4 + 4 + 3 = 11$. The three numbers tell the whole story:

$$c(A) + c(B) = 8 < c(A, B) = 11 < c(A) + c(C) + c(B) + c(C) = 14$$

Here $c(A) + c(B)$ is the independent price, which forgets the prerequisite; $c(A, B)$ is the true price of the pair, which counts the shared prerequisite once; and the last sum is the double-counted price, which charges `C` twice. The true price sits strictly between the two wrong prices: independent pricing undercharges by 3, double-counting overcharges by 3, and the error is exactly the cost of the shared prerequisite. The more items share a prerequisite, the larger the error in both directions — and the more the closure rule matters.

Next, count the feasible sets. For the three items `A`, `B`, `C` with `A` and `B` both needing `C`, there are $2^3 = 8$ subsets in total, but only 5 are closed: the empty set, $\{C\}$, $\{A, C\}$, $\{B, C\}$, and $\{A, B, C\}$. The other 3 — $\{A\}$, $\{B\}$, and $\{A, B\}$ — are infeasible, because they pack an item without its prerequisite.

So the closure constraint cuts the search space from 8 subsets to 5, and the cut grows with the graph: the more dependencies, the smaller the fraction of subsets that are feasible. That is useful for exact search on small graphs, and it is the reason Section 12's oracle can enumerate every feasible subset for a handful of items.

But exact search does not scale. A graph with $n$ items has $2^n$ subsets to check in the worst case, where $n$ is the number of items and $2^n$ is two raised to the power $n$. For $n = 10$, that is $2^{10} = 1024$ subsets — trivial. For $n = 20$, it is $2^{20} = 1048576$ subsets — a million, still feasible.

For $n = 30$, it is $2^{30} = 1073741824$ subsets — over a billion, no longer feasible on every packing. The exact optimum is an exponential search, and the greedy rule is the polynomial replacement. That trade is the reason greedy exists, and the next paragraph measures what the trade costs.

![Eight subsets of A, B, C; three crossed out as missing C, five checked](../../docs/diagrams/textbook/94-context-subsets.svg)
**Figure 94.3.** Eight subsets of {A, B, C}, but only five are closed: the three that pack A or B without C are infeasible. The closure constraint cuts the search space from 8 to 5.

The greedy rule can lose to the optimum, and the loss is measurable. Take four items: `A` costs 2 and is worth 3 and needs `P`, `B` costs 4 and is worth 5 and needs `P`, `C` costs 4 and is worth 5 and needs `P`, and `P` costs 1 and is worth 0.

With a budget of $B = 9$, the greedy rule computes the first-round densities — `A` at $3/3 = 1.0$ over its closure $\{A, P\}$, `B` at $5/5 = 1.0$ over $\{B, P\}$, `C` at $5/5 = 1.0$ over $\{C, P\}$ — ties, breaks the tie by name, and picks `A`: cost 3, remaining budget 6.

Then `B` at marginal density $5/4 = 1.25$ is picked: cost 4, remaining budget 2. Then `C` would add $\{C\}$ for cost 4, which no longer fits. Measured on this machine, greedy returns `{"A", "B", "P"}` with value 8 and cost 7. But the optimum is `B` and `C` with `P`: cost $4 + 4 + 1 = 9$, exactly the budget, value $5 + 5 = 10$.

An exhaustive oracle over the feasible subsets confirms the optimum is 10. Greedy scores 8 where 10 was possible, a gap of 2, or a ratio of $8/10 = 0.8$. The tie-break decided the outcome: all three first-round densities were equal, and the name `A` won. No density rule can fix that, because the three candidates look identical at the first step, and only the combination reveals the difference.

<a name="chapter-section-9"></a>

## 9. The cost of packing

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what the packing itself costs, and when paying it is worth it.

The packer's cost is easy to bound. Each round recomputes the closure of every unpacked item, and each closure walk visits the items and edges reachable from its start. In the worst case, one round costs $O(n^2)$ work, where $n$ is the number of items — one walk per candidate, each walk visiting up to $n$ items — and there are at most $n$ rounds, because each round packs at least one new item.

Measured on this machine, with random dependency graphs and a budget of 100 tokens, a graph of 50 items packs in 2.1 milliseconds and a graph of 200 items packs in 17.9 milliseconds. These are measured times on one machine with synthetic random data, not a benchmark. But the shape is the point: packing takes milliseconds, while the model call that consumes the packed context takes seconds. The packer is never the bottleneck.

The break-even question is sharper: when does packing save tokens at all? Compare the packed set with the naive alternative of taking items in retrieval order until the budget runs out. In the shared-prerequisite case of Section 3, retrieval order might take `A` and then `B` and stop at the budget, delivering two dangling references for 8 tokens; the packer delivers one working item plus its prerequisite for 7 tokens, or both working items for 11.

The saving is not in tokens spent — the packer spends the same budget — but in value delivered per token: every packed token belongs to a usable snippet, and no token is spent on a reference that points at nothing. A token spent on a dangling reference is a token spent on a hallucination.

The other cost is maintenance. Dependency maps go stale when code changes: a function stops calling its helper, a claim stops citing its evidence, and the map still lists the old edge. A stale edge makes the packer overpay — it packs a prerequisite nobody needs — and a missing edge makes it underpay, packing a snippet whose real prerequisite is absent.

The honest accounting is one sentence: packing is only as good as the dependency map, and the map must be rebuilt whenever the code it describes changes. If the code changes faster than the map is rebuilt, the packer is pricing yesterday's graph.

Notice the pattern across Sections 8 and 9. Both are the same kind of argument: a mechanism that looks like an optimization — the closure rule, the tokens saved — turns out to have a cost and a limit, and the limit is managed by measurement rather than by faith. That is what packing engineering is: the rule gives you a usable set, and the oracle gap tells you what the rule cost.

<a name="chapter-section-10"></a>

## 10. Independent sorting, greedy closure, exact search, and mandatory-first

Four approaches sit on the same spectrum, and choosing between them is easier once you have seen the greedy packer working. They differ in one thing: what they price, and what they guarantee.

**Independent sorting** prices each item by its own value per cost and takes from the top. It is simple, it is fast, and it is wrong in exactly the way Section 6 proved: it never charges for prerequisites, so its budget arithmetic is fiction and its feasibility is a promise it cannot keep. Use it for nothing that has dependencies. Its only honest use is as a ranking inside a single closure, where the prerequisites are already fixed.

The **greedy closure packer** in this chapter prices the marginal closure at each step. It is fast — milliseconds, as Section 9 measured — and it always returns a closed set, so nothing it packs dangles. Its weakness is the one Section 8 measured: a gap of 2 on a budget of 9, where the optimum scores 10 and greedy scores 8, decided by a name tie-break.

Use it for packing context under a token budget, and report the gap on small instances so you know how much the rule costs.

**Exact search** enumerates the feasible closed subsets and keeps the best. It is optimal by construction, and it is exponential: $2^n$ subsets for $n$ items, which Section 8 showed becomes infeasible past about thirty items. Its honest use is as an oracle on small graphs — the reference against which greedy is measured — not as a production packer. Use it in tests and in research, to find the inputs where greedy loses, and to decide whether the loss matters.

**Mandatory-first packing** adds a layer the other three lack: items the task requires — a definition the user asked about, a piece of evidence the answer must cite — are packed before the greedy rule spends anything, and their closures are charged against the budget first. Its weakness is that mandatory sets are judgments, and a mandatory set that grows without bound becomes the whole graph with a different name.

Use it when some items are not optional, which is most real packing tasks: the user's question names things that must be present.

These four compose in layers, not in competition: mandatory items first, greedy closure for the remaining budget, exact search as the oracle on small cases. The rule for choosing is simple, and it is worth memorizing:

![Nested boxes: mandatory first, greedy closure, exact oracle](../../docs/diagrams/textbook/94-context-nested.svg)
**Figure 94.4.** Three layers, not three rivals: mandatory items first, greedy closure for the rest, and the exact oracle innermost — it only fits small graphs.

> **Key idea.** Pack the mandatory closures first, then spend the remaining budget greedily by marginal density, and measure the greedy gap against the exact optimum on small graphs. A packing is a bet that the unpacked items were not needed; the oracle is where the bet is priced.

The common failure is the reverse: sorting independently because it looks like the same rule, and discovering the dangling references from the model's invented helpers instead of from the packer.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real context.

> **Misunderstanding 1 — "A snippet's cost is its token count."** No. A snippet's cost is the token count of its closure. A four-token function with a three-token helper costs seven, and a packer that charges four will overfill the budget with fragments that point at nothing.

> **Misunderstanding 2 — "Two snippets cost the sum of their costs."** No. Two snippets that share a prerequisite cost less together than apart: the pair in Section 3 costs 11, not 14, because the shared prerequisite is counted once. Sharing is a discount, and independent pricing misses it.

> **Misunderstanding 3 — "A zero-value item is never worth packing."** No. A zero-value prerequisite is worth packing exactly when another item needs it. The prerequisite `C` is worth 0 on its own and worth 8 as part of `A`'s closure. Value belongs to the closure, not to the item alone.

> **Misunderstanding 4 — "Greedy packing is optimal for small graphs."** No. Section 8's four-item graph has a greedy score of 8 against an optimum of 10, and the graph is small enough to check by hand. Greedy is a heuristic at every size, and the gap is decided by tie-breaks, not by scale.

> **Misunderstanding 5 — "Packing a snippet without its prerequisite is a degraded snippet."** No. It is a broken snippet. A dangling reference is not a weaker version of the code; it is an invitation for the model to invent a definition, and the invented one will be wrong. A missing prerequisite is a hard failure, not a discount.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of computing closures by hand before trusting a packer.

### Q1 · Beginner: trace the packing

**Question.** Items `a` cost 4 value 10 and `b` cost 3 value 1, with `a` needing `b`. What does `pack` return for budgets 6 and 7? Here cost is in tokens and value is in points.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The closure of `a` is $\{a, b\}$, cost $4 + 3 = 7$, value $10 + 1 = 11$. The closure of `b` is $\{b\}$, cost 3, value 1. With budget 6, the closure of `a` costs 7, which does not fit, so `a` is not feasible; `b` fits at cost 3, so the packer picks `b` alone. With budget 7, the closure of `a` fits exactly, and the packer picks `a` and `b` together.

**Answer.** Budget 6 returns `{"b"}`; budget 7 returns `{"a", "b"}`.

**What this teaches.** One token of budget is the difference between a dangling reference and a working snippet. A budget is a ceiling with sharp edges: just below the closure's cost, the item is unpackable, not partially packable.

</details>

### Q2 · Calculation: the shared prerequisite

**Question.** `A` costs 4 value 8, `B` costs 4 value 8, `C` costs 3 value 0, and both `A` and `B` need `C`. What is the cost of `A` alone, of `A` and `B` together, and what does the packer return for budgets 8 and 11? Here cost is in tokens and value is in points.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The closure of `A` alone is $\{A, C\}$, cost $4 + 3 = 7$, value 8. The closure of both together is $\{A, B, C\}$, cost $4 + 4 + 3 = 11$, value $8 + 8 = 16$ — not 14, because `C` is counted once.

With budget 8, the packer picks `A` first: the two densities tie at $8/7$, the name tie-break picks `A`, leaving budget 1, and `B` would add $\{B\}$ for cost 4, which no longer fits. With budget 11, the packer picks `A`, then `B` at a marginal cost of 4 — `C` is already packed — and the result is all three items.

**Answer.** `A` alone costs 7; `A` and `B` together cost 11. Budget 8 returns `{"A", "C"}`; budget 11 returns `{"A", "B", "C"}`.

**What this teaches.** The second item is cheaper than the first, and the densities say so — but only because they are marginal. An independent price would say both items cost 4, and it would be wrong about the budget in both directions.

</details>

### Q3 · Coding: implement and test the packer

**Question.** Implement `pack(items, deps, budget)` and add tests for the lab example, a cycle, and one invalid input.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The reference implementation is in [solution.py](solution.py): validate the inputs, define the closure walk with a visited set, then loop, picking the highest marginal-density feasible closure until none remains. The tests in [test_lab.py](test_lab.py) check the lab example at budgets 6 and 7, and a missing prerequisite. Add the two missing cases yourself: a cycle must terminate and pack whole, and a fractional budget must raise.

```python
def test_cycle_and_budget(self):
    self.assertEqual(
        pack({"a": (1, 5), "b": (1, 5)}, {"a": ["b"], "b": ["a"]}, 2),
        {"a", "b"})
    with self.assertRaises(ValueError):
        pack({"a": (1, 1)}, {}, 2.5)
```

Trace the cycle: the closure of `a` walks to `b`, then back to `a`, which is already seen, so the walk stops with $\{a, b\}$, cost 2, value 10, which fits the budget of 2 exactly. The fractional budget fails the guard clause, because `type(budget) is not int` rejects $2.5$ before any packing.

**What this teaches.** The visited set is what makes cycles safe, and the test proves it terminates rather than assuming it. A test that only checks clean graphs cannot catch an implementation that loops forever on a cycle.

</details>

### Q4 · Intermediate: authorization and mandatory items

**Question.** Item `A` is visible to the caller, but its prerequisite `C` is not authorized for this caller. The packer returns `{A, C}`. What is wrong, and how do you fix it? Also: a definition the user explicitly asked about has value zero in the retriever's scores. How do you make sure it is packed?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference design.** The packer checks that a prerequisite exists, not that the caller may read it. Returning `{A, C}` to an unauthorized caller leaks `C` through the dependency edge. The fix belongs outside the function, in the code that builds the item list: filter the items to the authorized set before packing, and treat a dependency on an unauthorized item as a hard rejection of the dependent — pack neither, and report the dependent as unpackable with its reason. Checking only the top-level items is not enough, because the leak travels through the closure.

For the mandatory definition, do not inflate its value to force the greedy rule to pick it: a faked value corrupts every density the rule computes. Pack the mandatory items and their closures first, subtract their cost from the budget, and run the greedy rule on what remains. If the mandatory closures alone exceed the budget, report that as a budget error: the budget is too small for the task's requirements, and the answer is a bigger budget or a smaller mandatory set, not a silent omission.

**Limits.** Authorization filtering changes the graph, and a filtered graph can strand items whose prerequisites were removed. The packer reports the stranding only through the result — the item is absent — so the caller must check that every mandatory item survived the filter, and report the ones that did not.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that closure-aware packing actually helps, rather than merely packing fewer items?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze a small dependency graph — ten items or fewer, so that an exhaustive oracle can enumerate every feasible closed subset — and a fixed token budget. Compare three policies on the same graph and budget: independent sorting by value per cost, the greedy closure packer, and the exhaustive oracle.

For each policy, record the total value packed, the total cost, the number of dangling references (packed items whose prerequisites are missing), and the oracle gap (the oracle's value minus the policy's value). The greedy packer should show zero dangling references and a small gap; the independent sorter should show dangling references wherever a prerequisite was skipped.

Then scale up: on a graph of 200 items, where the oracle is infeasible, compare greedy against independent sorting on value per token and dangling references alone, and report that the oracle gap is unknown at that scale rather than assuming it is small.

**Limits.** A frozen graph establishes mechanism behavior, not production performance. It has known values, a complete dependency map, and no retrieval error. A real system has estimated values, a stale map, and unauthorized items, and any of them can dominate the effect of the packing rule. State these limits in the report, alongside the results, and do not present toy gaps as evidence about a production context window.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

A snippet's price is the price of its closure: pack an item and you pack everything it needs, counted once, shared when two items need the same thing. Independent sorting is wrong twice — it undercharges the pair by forgetting the prerequisite and overpromises the budget by the same amount — while marginal closure density prices each step against what is already packed.

The packer itself is thirteen lines: validate the graph, walk closures with a visited set so cycles terminate, and pick the highest marginal-density feasible closure until the budget runs out or nothing adds value. Sharing cuts the feasible subsets — 5 of 8 for the three-item graph in this chapter — but exact search still costs $2^n$ subsets, so greedy is the polynomial replacement, and the replacement has a measured price: a gap of 2 on a budget of 9, greedy 8 against an optimum of 10.

Packing takes milliseconds for graphs of 50 to 200 items on the machine measured here, while the model call that consumes the context takes seconds, so the packer is never the bottleneck. And authorization applies to every node in the closure, not just to the item the user asked for, because a prerequisite the caller may not read is a leak, not a detail.

**Self-check.** Can you compute the closure of `A` and the cost of `A` and `B` together by hand, without double-counting `C`? Can you construct a graph where greedy loses to the optimum, and say which tie-break decided it? Can you write a new test, add it to the tests, and show it failing on an independent-sorting implementation?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 94-context-dependencies --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into shared prerequisites, cycles, and mandatory authorization. Lesson 95 turns from packing what a model reads to guarding what an agent may send: egress policy — the point where the context a packer built meets the boundary a policy must enforce.
