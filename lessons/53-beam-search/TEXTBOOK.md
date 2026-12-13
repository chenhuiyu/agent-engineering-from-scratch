# Beam search: keeping a few good prefixes instead of one

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Core · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lesson 07, especially workflows and planning

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have traced a beam search by hand, run it in code, and watched width $1$ lose to width $2$ on the same tree. Second pass: Sections 5–9, then run the research experiment in [component benchmark](../../benchmarks/components.py) and change one variable at a time.

The mathematics in Sections 7 and 8 is the reason the code in Section 4 looks the way it does. Read them in that order and the pruning will feel earned rather than imposed.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A question that needs more than one guess](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the search](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: when does the beam lose the optimum?](#chapter-section-6)
- [7. From code to complexity](#chapter-section-7)
- [8. The mathematics of scores that add](#chapter-section-8)
- [9. The cost of keeping more hypotheses](#chapter-section-9)
- [10. Beam search, greedy, and exhaustive search](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A question that needs more than one guess

Two prefixes differ by one point. Is it worth keeping the runner-up? Follow both branches to the end.

![Three-panel example: Rank the first step — A scores 6, B scores 5 — Beam width 1 immediately drops B / Extend the two branches — A adds 1, B adds 4 — A pruned branch cannot come back / Compare beam widths — Width 1: 7, width 2: 9 — Prefix rank need not be final rank](../../docs/diagrams/textbook/53-mobile-example.svg)
**Figure 53.1.** Prefix rank need not be final rank.

Imagine you are writing a sentence one word at a time, and you must choose each word before seeing the next. The first word looks obvious: "The" is the most likely start. The second word looks obvious too. But by the fourth word, the sentence has painted itself into a corner — the obvious choices led to a dead end, and the good sentence started with a slightly less likely first word that you already discarded.

That is the problem greedy decoding has. At each step it keeps exactly one prefix: the best-looking one so far. If the best complete sequence starts with a second-best prefix, greedy never finds it, because the second-best prefix is gone after the first step. No later step can recover it. The mistake is made at step one and discovered at step four.

Beam search is the smallest fix that matters. Instead of keeping one prefix, keep a few — a beam of width $B$. At each step, expand every prefix in the beam, score all the children, and keep the best $B$. A prefix that looks second-best at step one survives, and if it leads somewhere good, it wins at the end. The cost is linear in the width: $B$ times the work of greedy, not exponential in the depth.

> **Key idea.** Beam search trades a little breadth for a lot of safety: it keeps $B$ partial hypotheses instead of one, so a good completion that starts with an unremarkable prefix is not discarded before it can prove itself. If you remember one sentence from this chapter, remember that one.

The mechanism fits in one function. But that one function hides a subtlety that confuses almost everyone the first time they meet it: a wider beam is not a better beam in any guaranteed sense. It finds better sequences on the trees where the optimum hides behind a weak prefix, and it wastes work on the trees where it does not — and nothing in the algorithm tells you which tree you are on. That is the whole chapter, stated in advance.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any formula, there are five ideas. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and the sort key will look like a typo.

### hypothesis

A hypothesis is a partial sequence: a path from the start node through the choices made so far. In the code it is a tuple such as `("S", "A", "X")`, where `"S"` is the start, `"A"` and `"X"` are the choices taken, and the tuple records the whole history. A hypothesis is not a complete answer until it reaches the required depth.

### beam width

The beam width, written $B$, is how many hypotheses survive each depth. Here $B$ is a positive integer, and after every expansion the code keeps only the best $B$ candidates. Width $1$ is greedy search: one hypothesis survives. Width $2$ keeps two. Larger widths keep more, at the cost of more expansions per depth.

### score

The score of a hypothesis is the sum of the edge weights along its path. Here an edge weight is the number attached to one step, such as $4$ for the step from `"S"` to `"A"`, and the score of `("S", "A", "X")` is $4 + 0 = 4$. Scores add along a path, which is why Section 8 can replace products of probabilities with sums of log-probabilities.

### expansion

An expansion takes one hypothesis and produces all of its children: every edge out of its last node, each child carrying the parent's score plus the edge weight. Here the last node is the final element of the path tuple, and the children are looked up in the tree dictionary. A depth with a beam of $B$ hypotheses and branching factor $b$ produces at most $B \times b$ candidates.

### pruning

Pruning is discarding candidates after expansion: sorting all candidates and keeping only the best $B$. Here "best" means the highest score, with ties broken by the path tuple itself, smallest first. Pruning is the whole approximation: it is what makes beam search cheap, and it is what makes it lose the optimum.

Notice what is missing from these definitions. There is no model, no token, no log-probability, no heuristic function. That is deliberate. This chapter isolates one component — fixed-width search over a finite tree with additive scores — and studies it until it is boring. Real decoding adds the other pieces around it, and Section 10 says exactly which pieces those are.

One more distinction, because it prevents a common confusion later: beam search is **not** exhaustive search with a smaller budget. Exhaustive search explores every path and guarantees the optimum. Beam search explores at most $B$ paths per depth and guarantees nothing. The width is a resource limit, not a correctness knob. A wider beam is more likely to contain the optimum, but likelihood is not a guarantee.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us trace the search by hand on the tree from the lab. The tree is `{"S": [("A", 4), ("B", 3)], "A": [("X", 0)], "B": [("Y", 10)]}`, where each entry maps a node to a list of `(next node, weight)` pairs. Here `"S"` is the start node, the step to `"A"` is worth $4$, the step to `"B"` is worth $3$, the step from `"A"` to `"X"` is worth $0$, and the step from `"B"` to `"Y"` is worth $10$. The depth is $2$, so a complete hypothesis has three nodes.

![The tall first step loses: branch A starts at 4 but ends in a twig worth 0, branch B starts at 3 but ends in a green apple worth 10](../../docs/diagrams/textbook/53-beam-tree.svg)
**Figure 53.2.** The tree from Section 3: A looks better at the first step (4 vs 3), but its only completion is worth 0, while B’s completion is worth 10. Width 1 returns 4; the optimum is 13.

**Width 1 — greedy.** The beam starts as `[(0, ("S",))]`: one hypothesis, score $0$, path `("S",)`. At depth $1$, expansion produces two candidates: $(4, (\text{"S"}, \text{"A"}))$ and $(3, (\text{"S"}, \text{"B"}))$. Here $4$ is the score of the path through `"A"` and $3$ is the score of the path through `"B"`.

Sorting keeps the best one: $(4, (\text{"S"}, \text{"A"}))$. The `"B"` branch is pruned — gone, permanently. At depth $2$, expanding `"A"` produces one candidate: $(4 + 0, (\text{"S"}, \text{"A"}, \text{"X"})) = (4, (\text{"S"}, \text{"A"}, \text{"X"}))$. The search returns $(4, (\text{"S"}, \text{"A"}, \text{"X"}))$. Greedy picked the better-looking first step and ended with a total of $4$.

**Width 2 — beam.** The beam starts the same way. At depth $1$, the same two candidates appear, and width $2$ keeps both: $[(4, (\text{"S"}, \text{"A"})), (3, (\text{"S"}, \text{"B"}))]$. The `"B"` branch survives. At depth $2$, expansion produces $(4, (\text{"S"}, \text{"A"}, \text{"X"}))$ from `"A"` and $(3 + 10, (\text{"S"}, \text{"B"}, \text{"Y"})) = (13, (\text{"S"}, \text{"B"}, \text{"Y"}))$ from `"B"`.

Sorting puts $13$ first. The search returns $(13, (\text{"S"}, \text{"B"}, \text{"Y"}))$. The beam found a total of $13$ — more than three times greedy's $4$ — because it kept the second-best prefix alive for one more step.

| Depth | Width 1 beam | Width 2 beam |
|---|---|---|
| 0 | `[(0, ("S",))]` | `[(0, ("S",))]` |
| 1 | `[(4, ("S", "A"))]` | `[(4, ("S", "A")), (3, ("S", "B"))]` |
| 2 | `[(4, ("S", "A", "X"))]` | `[(13, ("S", "B", "Y")), (4, ("S", "A", "X"))]` |

Three things in this table deserve attention.

First, **the loss happens at depth 1, not at depth 2**. Greedy's mistake is pruning `"B"` when it looks worse by $1$ point. At depth $2$ there is nothing left to decide: the only surviving branch leads to `"X"` and $0$. The damage is done at the first pruning, and the rest of the run just carries it forward. That is the general pattern: beam search fails early, silently, and irreversibly.

Second, **width $2$ costs almost nothing extra here**. At depth $1$ it expands the same two candidates greedy did — the beam had one hypothesis either way. At depth $2$ it expands two hypotheses instead of one. The total work is $4$ candidate generations against greedy's $3$. One extra expansion bought $9$ extra points. That is the bargain beam search offers, and Section 9 measures it on a larger tree.

Third, **the winner is decided by the sort, not by the tree**. At depth $2$ with width $2$, the candidates are $4$ and $13$, and the sort puts $13$ first. The code returns `beam[0]`, the first element after sorting. If the sort key were wrong — if it sorted ascending, or broke ties differently — the answer would change without any error. Section 4 reads the sort key line by line, because it is the load-bearing line of the whole function.

Now run the same tree with width $3$. Nothing changes: at depth $1$ there are only two candidates, so the beam holds two; at depth $2$ there are two again, and the answer is still $(13, (\text{"S"}, \text{"B"}, \text{"Y"}))$. Width beyond the number of candidates is wasted — the beam can only keep what expansion produced. That is why the lab's third assertion, `search(tree, "S", 3, 2)`, returns the same $13$ as width $2$. Width helps only up to the branching the tree actually offers.

<a name="chapter-section-4"></a>

## 4. Building the search

Here is the complete teaching implementation. It is eight lines long, and you should read every one of them, because there is nothing else hiding behind it — no model, no heuristic, no hidden state.

```python
def search(tree,start,width,depth):
    if type(width) is not int or width<1 or type(depth) is not int or depth<0:
        raise ValueError("invalid search budget")
    beam=[(0,(start,))]
    for _ in range(depth):
        candidates=[(s+w,p+(v,)) for s,p in beam for v,w in tree.get(p[-1],[])]
        beam=sorted(candidates,key=lambda x:(-x[0],x[1]))[:width]
        if not beam:return None
    return beam[0]
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

The guard clause checks the search budget before any expansion happens. `type(width) is not int` rejects non-integer widths, because a fractional beam width is meaningless; `width < 1` rejects zero or negative widths — a width of $0$ would keep nothing at all. `type(depth) is not int` rejects non-integer depths, and `depth < 0` rejects negative ones.

Anything failing these checks raises `ValueError("invalid search budget")` before a single candidate is generated. The test in [test_lab.py](test_lab.py) does not check this clause directly, but Section 12 adds a test for it, because a search that silently accepts width $0$ would return an empty beam instead of an answer.

`beam = [(0, (start,))]` creates the initial beam: one hypothesis, score $0$, path containing only the start node. Every search starts from the same place, which is what makes runs comparable across widths and depths.

The loop runs once per depth level: `for _ in range(depth)`. Each iteration expands the whole beam by one step and prunes it back to width. With `depth = 0` the loop never runs, and the function returns `beam[0]`, which is `(0, (start,))` — the start node itself, with score $0$. The test checks exactly this: `search({}, "S", 1, 0)` returns `(0, ("S",))`. Depth $0$ means "no search", and the answer is the starting point.

The expansion line is a nested comprehension: `candidates = [(s + w, p + (v,)) for s, p in beam for v, w in tree.get(p[-1], [])]`. Read it from the outside in. For each hypothesis `(s, p)` in the beam — here `s` is its score and `p` is its path — look at the last node `p[-1]`, fetch its outgoing edges with `tree.get(p[-1], [])`, and for each edge `(v, w)` — here `v` is the next node and `w` is the edge weight — produce a new candidate `(s + w, p + (v,))`: the score plus the edge weight, and the path extended by the next node. `tree.get` with a default of `[]` means a node with no outgoing edges produces no children: a dead end simply contributes nothing, and if every hypothesis dead-ends, the candidate list is empty.

The pruning line is the load-bearing one: `beam = sorted(candidates, key=lambda x: (-x[0], x[1]))[:width]`. The sort key is a pair: `-x[0]` sorts by score descending — the minus sign flips the order, so the highest score comes first — and `x[1]` sorts by path ascending as a tie-break, so that equal scores resolve deterministically to the lexicographically smallest path.

The slice `[:width]` keeps only the first `width` candidates. Two details matter. First, the tie-break is on the path tuple, not on insertion order: two candidates with the same score always resolve the same way, regardless of dictionary order. Section 5 shows a tie where this decides the answer. Second, the sort is over all candidates from all beam hypotheses together, not per hypothesis: a hypothesis that produced two good children can occupy two beam slots, and a hypothesis that produced nothing good can lose all of its slots.

Then `if not beam: return None` handles the dead end: if expansion produced no candidates at all, there is no full-depth path, and the function returns `None` rather than crashing or inventing an answer. The test checks this: `search({}, "S", 1, 1)` returns `None`, because the empty tree has no edges out of `"S"`.

After the loop, `return beam[0]` returns the best surviving hypothesis: the highest score, with the smallest path on ties. That is the answer — the best complete hypothesis the beam managed to keep.

### Trying it with the hand trace

Run the numbers from Section 3 through the function and check that they match your hand computation:

```python
tree = {"S": [("A", 4), ("B", 3)], "A": [("X", 0)], "B": [("Y", 10)]}
assert search(tree, "S", 1, 2) == (4, ("S", "A", "X"))    # greedy loses
assert search(tree, "S", 2, 2) == (13, ("S", "B", "Y"))   # beam finds it
assert search(tree, "S", 3, 2) == (13, ("S", "B", "Y"))   # wider adds nothing
assert search({}, "S", 1, 1) is None                      # dead end
assert search({}, "S", 1, 0) == (0, ("S",))               # depth zero
```

These assertions are the contract, written as checks. The first two are the hand trace from Section 3, reproduced by the code. The third shows that width beyond the branching is wasted. The last two are the edge cases from [test_lab.py](test_lab.py). Run them with `python scripts/check.py 53-beam-search --exercise`.

### The tie-break, measured

The sort key's second element decides ties, and the decision is visible in the output. Take the tree `{"S": [("A", 5), ("B", 5)], "A": [("X", 1)], "B": [("Y", 2)]}`, where the two first steps tie at $5$. With width $1$, the beam keeps `("S", "A")` — the lexicographically smaller path — and the answer is $(6, (\text{"S"}, \text{"A"}, \text{"X"}))$.

With width $2$, both survive, and the answer is $(7, (\text{"S"}, \text{"B"}, \text{"Y"}))$. The tie-break cost greedy one point here, and it cost it silently: no error, no warning, just the smaller path winning the tie. If the tree had listed `"B"` before `"A"`, the answer would be the same, because the tie-break is on the path, not on insertion order. Deterministic tie-breaking is what makes the search reproducible — and what makes the tie worth testing.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A search that only works when the tree is friendly is a demo. The interesting part of the design is the failure modes, because a real search meets far more awkward trees in production than clean ones. There are four failure modes in this chapter, and one silent danger outside the code.

**Invalid search budget.** A width of $0$, a negative depth, or a fractional width all raise `ValueError` before any expansion. Here width $0$ would keep nothing at every depth and return an empty beam — or crash on `beam[0]` — and a negative depth would skip the loop and return the start node as if it were a searched answer.

The guard clause exists so that a broken caller fails loudly at the entrance, instead of quietly returning a meaningless result. Add a test of your own: `search(tree, "S", 0, 1)` must raise `ValueError`.

**A dead end returns None, not an error.** If every hypothesis in the beam has no outgoing edges, the candidate list is empty and the function returns `None`. Here `None` means "no complete path exists at this depth", and the caller must check for it. The test checks `search({}, "S", 1, 1)` is `None`. The danger is a caller that assumes a tuple always comes back and indexes into `None` — a crash one call later, far from the cause. Treat `None` as an answer, not as an accident.

**The beam can lose the optimum without any sign.** This is the central failure mode, and Section 6 is entirely about it. Pruning discards hypotheses permanently: once `"B"` is gone at depth $1$, no later step can bring it back. The function returns a valid hypothesis with a valid score, and nothing in the output says a better one existed.

The only way to know is to run a wider beam or an exhaustive search and compare. A search that returns an answer is not a search that found the best answer.

**Ties resolve silently.** Two candidates with the same score are ordered by path, smallest first. That is deterministic, but it is also arbitrary: the lexicographically smaller path has no claim to being better. In the tie example from Section 4, width $1$ returns $(6, (\text{"S"}, \text{"A"}, \text{"X"}))$ instead of the equally good-looking $(7, (\text{"S"}, \text{"B"}, \text{"Y"}))$ — not because `"A"` is better, but because the tie-break picked it before the difference between `"X"` and `"Y"` was ever visible.

If your tree has many ties, the tie-break is doing a large share of the deciding, and you should know it.

> **Common mistake.** Treating the beam width as a quality knob: "wider is better, so set it as wide as memory allows." Wider is more expensive and usually better, but it is not better in any guaranteed sense, and the cost grows with every depth. Section 9 measures the cost. Set the width from the measured gap between widths on your trees, not from a feeling about what "wide enough" means.

**The silent danger: the score is not the goal.** Nothing in this code checks whether the edge weights mean what you think they mean. In decoding, the score is usually a sum of log-probabilities — how likely the model thinks the sequence is — and the most likely sequence is not necessarily the best answer.

A fluent, likely sequence can be wrong, and a slightly less likely sequence can be right. Beam search optimizes the score you give it. If the score is a bad proxy for quality, a wider beam just finds the bad proxy's optimum more reliably. That is why Lesson 73, reward audit, and Lesson 46, evaluation, exist: the search is only as good as the number it maximizes.

<a name="chapter-section-6"></a>

## 6. The hard question: when does the beam lose the optimum?

So far we have used the search. Now let us break it, because the breakage is where the design earns its keep — and where a naive reading of it goes wrong.

The test tree already contains the breakage: width $1$ returns $4$ while the optimum is $13$. The gap is $9$ points, and it comes from a single pruning decision at depth $1$. Make the pattern explicit with a sharper tree: `{"S": [("A", 9), ("B", 8)], "A": [("X", 0)], "B": [("Y", 10)]}`.

Here the first step to `"A"` is worth $9$ and to `"B"` is worth $8$ — a difference of $1$. The completions are $0$ and $10$ — a difference of $10$. Width $1$ returns $(9, (\text{"S"}, \text{"A"}, \text{"X"}))$; width $2$ returns $(18, (\text{"S"}, \text{"B"}, \text{"Y"}))$. The greedy prefix wins the first step by $1$ and loses the whole search by $9$.

The ratio is the point: a small early advantage can hide a large later loss, and the beam width is the only thing standing between the two.

![Two roads from a start sign: the wide smooth road ends at a brick wall, the narrow bumpy road reaches a green treasure chest](../../docs/diagrams/textbook/53-two-roads.svg)
**Figure 53.3.** The same failure as two roads: the wide, smooth road ends at a brick wall, the narrow, bumpy road reaches the treasure. Width 1 stops at the wall; width 2 walks on.

Now the same failure in the language the deep dive uses — probabilities instead of additive scores. The first token has probabilities $A = 0.6$ and $B = 0.4$. The best completion under $A$ has probability $0.5$; under $B$ it is $1.0$. The whole-sequence probabilities are $0.6 \times 0.5 = 0.3$ for the $A$ path and $0.4 \times 1.0 = 0.4$ for the $B$ path.

Greedy picks $A$ at the first token, because $0.6$ beats $0.4$, and ends with $0.3$ — missing the global optimum $0.4$. Width $2$ keeps both prefixes and finds it. The numbers are small, but the structure is identical to the additive tree: the locally better prefix leads to the globally worse completion.

A second probability example, with the prefix scores closer together: prefix $A = 0.9$ and $B = 0.8$, with best next conditional probabilities $0.1$ and $0.9$. Greedy through $A$ gives $0.9 \times 0.1 = 0.09$; width $2$ through $B$ gives $0.8 \times 0.9 = 0.72$. Here the prefix gap is $0.1$ and the outcome gap is $0.63$ — eight times larger.

The pattern is not about the size of the numbers. It is about the direction: whenever the ranking of prefixes disagrees with the ranking of completions, any beam narrower than the disagreement loses.

> **Key idea.** Beam search fails exactly when the prefix ranking and the completion ranking disagree, and the beam is too narrow to keep both sides of the disagreement. No width fixes this in general, because the disagreement can hide at any depth and the beam only sees one depth at a time. A wider beam makes the failure rarer. It does not make it impossible.

That impossibility is worth stating plainly, because it is the most commonly overstated claim about beam search. There is no width that guarantees the optimum on all trees. The counterexample is always one tree away: take any width $B$, build a tree where the best completion hides behind the $(B+1)$-th best prefix at depth $1$, and width $B$ loses.

The guarantee belongs to exhaustive search, which costs $O(b^H)$ — exponential in the depth — and to A* search with an admissible heuristic, which Section 8 discusses. Beam search buys its speed by giving up the guarantee. If your task needs the guarantee, do not buy the speed.

<a name="chapter-section-7"></a>

## 7. From code to complexity

The search is cheap because it is bounded. This section counts the work exactly, so that "cheap" is a number rather than a feeling.

Each depth level expands every hypothesis in the beam. With beam width $B$ and branching factor $b$ — the number of outgoing edges per node — one depth level generates at most $B \times b$ candidates. Over $H$ depth levels, the total is at most $H \times B \times b$ candidates.

Here $H$ is the depth, $B$ is the beam width, and $b$ is the branching factor. Compare with exhaustive search, which explores $b^H$ complete paths: exponential in the depth. Beam search replaces the exponent with a product, and that is the whole efficiency argument.

The sorting adds a second term. Sorting $B \times b$ candidates costs $O(Bb \log(Bb))$ per depth level, so the total sorting cost is $O(HBb \log(Bb))$. Here $B$ is the beam width, $b$ is the branching factor, and $H$ is the depth. For small beams the sort is negligible; for wide beams over high-branching trees it dominates the expansion. The memory cost is $O(BH)$: the beam holds $B$ hypotheses, each a path of length up to $H$.

Measure it on a real tree. Build a tree with branching factor $3$ and depth $4$, with edge weights drawn from `random.Random(42)`, and count the candidates generated at each width:

| Width $B$ | Candidates generated | Best score | Optimum |
|---|---|---|---|
| 1 | 12 | 28 | 28 |
| 2 | 21 | 28 | 28 |
| 3 | 30 | 28 | 28 |
| 5 | 42 | 28 | 28 |

Every cell is a real run of the code, not a sketch. The candidate count grows with the width — $12$, $21$, $30$, $42$ — roughly $H \times B \times b$ as predicted, with the shortfall coming from dead ends and duplicate-free pruning. Exhaustive search on the same tree would examine $3^4 = 81$ complete paths.

Width $1$ does the work of $12$ candidate generations and finds the optimum anyway: on this tree, greedy is already right. That is the other side of Section 6: most trees do not punish a narrow beam, and the width you need is a property of your trees, not of the algorithm.

The prediction to check is the scaling, not the absolute numbers. Double the width and the candidate count roughly doubles: $12$ to $21$ is not quite double, because the first depth always generates the same $3$ candidates regardless of width — the beam starts with one hypothesis. Double the depth and the count roughly doubles too, while exhaustive search squares.

That asymmetry — linear in width and depth for beam search, exponential in depth for exhaustive — is the reason beam search is the default decoding strategy and exhaustive search is the oracle you compare against, not the method you run.

<a name="chapter-section-8"></a>

## 8. The mathematics of scores that add

Everything so far has been about additive edge weights. Now step back and derive why decoding uses log-probabilities, because the derivation shows where the addition comes from — and where length normalization changes the answer.

A language model assigns a probability to each token given the tokens before it. The probability of a whole sequence is the product of its conditional probabilities:

$$P(w_1, \ldots, w_T) = \prod_{t=1}^{T} P(w_t \mid w_1, \ldots, w_{t-1})$$

Here $P(w_1, \ldots, w_T)$ is the probability of the whole sequence, $w_t$ is the token at position $t$, $T$ is the sequence length, and $P(w_t \mid w_1, \ldots, w_{t-1})$ is the conditional probability of token $w_t$ given all previous tokens. The product is the exact quantity, but products of small numbers underflow in floating point: ten tokens at probability $0.1$ each give $10^{-10}$, and a hundred give $10^{-100}$. Taking logarithms turns the product into a sum:

$$\log P(w_1, \ldots, w_T) = \sum_{t=1}^{T} \log P(w_t \mid w_1, \ldots, w_{t-1})$$

Here $\log$ is the natural logarithm and the sum runs over the $T$ token positions. Each term is negative — log-probabilities of events below $1$ are negative — and the sum is the log-probability of the whole sequence. That sum is exactly the additive score the code maximizes: each edge weight is a log-probability, and the path score is the sequence log-probability. Beam search over log-probabilities is beam search over sequence probabilities, with the arithmetic done in a numerically safe form.

Check the probability example from Section 6 in log space. The $A$ path has probability $0.6 \times 0.5 = 0.3$; in logs, $\log 0.6 + \log 0.5 = -0.5108 + (-0.6931) = -1.2040$. The $B$ path has probability $0.4 \times 1.0 = 0.4$; in logs, $\log 0.4 + \log 1.0 = -0.9163 + 0 = -0.9163$.

Here $\log$ is the natural logarithm. The $B$ path wins in both forms, as it must — the logarithm is monotonic, so it preserves the ranking. The addition is not an approximation. It is the same comparison, computed safely.

![Dominoes labeled with probabilities 0.6, 0.5, 0.4 multiply into a speck, and the same dominoes relabeled as logs -0.51, -0.69, -0.92 add into a readable total](../../docs/diagrams/textbook/53-domino-logs.svg)
**Figure 53.4.** Probabilities multiply into a speck (0.6 × 0.5 × 0.4 = 0.12) while log-probabilities add into a readable total (−0.51 − 0.69 − 0.92 = −2.12). Same comparison, computed safely.

Now the complication: length. A sum of negative log-probabilities always gets smaller — more negative — as the sequence gets longer. Every token adds a negative term, so longer sequences score lower than shorter ones, even when the longer sequence is better. That biases the search toward short sequences, and toward ending early. Length normalization corrects it by dividing by the length:

$$\text{score}_{\text{norm}}(w_1, \ldots, w_T) = \frac{1}{T} \sum_{t=1}^{T} \log P(w_t \mid w_1, \ldots, w_{t-1})$$

Here $T$ is the sequence length and the sum is the sequence log-probability. The normalized score is the average log-probability per token. A concrete comparison: sequence one has length $2$ and log-probability $-1.2$; sequence two has length $3$ and log-probability $-1.5$. The raw sums prefer sequence one, $-1.2$ against $-1.5$.

The normalized scores prefer sequence two: $-1.2 / 2 = -0.6$ against $-1.5 / 3 = -0.5$. Normalization changes the ranking, not just the efficiency — and the code in this chapter does not do it. The lab's additive scores have no length problem, because every complete hypothesis has exactly the same depth.

In real decoding, where sequences end at different lengths, the choice of normalization is a modeling decision with visible consequences, and it belongs in the score function, not in the search.

One more piece of mathematics belongs here: the admissible bound. A* search guarantees the optimum when its heuristic never overestimates the remaining reward — an admissible heuristic. Beam search has no heuristic at all: it ranks partial hypotheses by their score so far, which says nothing about what the completion will add.

A prefix with a low score so far can have a brilliant completion, and a prefix with a high score so far can dead-end. That is exactly the failure in Section 6, stated in the language of search theory: the prefix score is not an admissible bound on the completion score.

If you want a guarantee, you need a bound on the future, not a measurement of the past. Beam search does not have one, and that is the price of its speed.

The honest summary of the mathematics is one paragraph: sequence probabilities multiply, log-probabilities add, and that addition is what the code's score accumulation computes. Length normalization changes rankings between sequences of different lengths, and it is a separate decision from the search itself. And the prefix score is not an admissible bound, which is why beam search cannot guarantee the optimum at any width. Everything else — the tie-break, the dead end, the candidate count — is bookkeeping around this core.

<a name="chapter-section-9"></a>

## 9. The cost of keeping more hypotheses

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what a wider beam actually costs, and what it buys.

The cost is measured in candidates, not in answers. Section 7 counted them on a branching- $3$, depth- $4$ tree: width $1$ generated $12$ candidates, width $2$ generated $21$, width $3$ generated $30$, width $5$ generated $42$. Exhaustive search would examine $81$ complete paths. Each candidate is a tuple allocation, a sort key computation, and a slice of the sorted list.

The work grows linearly with the width, which is the bargain: doubling the width roughly doubles the work, while doubling the depth roughly doubles the work too — and exhaustive search squares when the depth doubles.

But the cost that matters in production is not the candidate count. It is the model calls. In real decoding, each expansion requires running the model to score the next tokens, and the beam's $B$ hypotheses each need their own forward pass — or one batched pass of size $B$.

The token cost of a beam search is roughly $B$ times the token cost of greedy decoding, and the latency is roughly the same as greedy if the batch fits on the hardware, or $B$ times worse if it does not. Counting nodes tells you about the search. Counting model calls tells you about the bill.

The deep dive asks you to evaluate token cost separately from node count, and that separation is the point: a search that looks cheap in nodes can be expensive in tokens, and the two numbers answer different questions.

The memory cost is the third term. The beam holds $B$ hypotheses, each a path of length up to $H$, so the memory is $O(BH)$. With $B = 10$ and $H = 100$, that is a thousand tokens of state — small. With $B = 100$ and $H = 1{,}000$, it is a hundred thousand — noticeable, and worth measuring before you set the width.

Add duplicate-state detection — merging hypotheses that reach the same node with the same history — and the memory can shrink, but the code in this chapter does not do it: two paths to the same node are two beam slots, even if they are equivalent.

Notice the pattern across Sections 7, 8, and 9. The complexity analysis gives you a linear cost in width and depth. The mathematics gives you a score that adds and a guarantee that does not exist. The measurements give you candidate counts that grow with width and a greedy run that already found the optimum.

The analysis is the reason the algorithm is fast. The measurements are the reason the width is a tuning decision, not a principle. That is what decoding engineering is: the search gives you a knob, and the trees you actually decode on decide where to set it.

<a name="chapter-section-10"></a>

## 10. Beam search, greedy, and exhaustive search

Three methods sit on the same spectrum, and choosing between them is easier once you have seen the beam working. They differ in one thing: how many hypotheses they keep.

**Greedy search** keeps one hypothesis: the best-looking prefix at each step. It is beam search with width $1$. It is simple, it is fast — one expansion per depth — and it is fragile: one wrong prefix ranking loses the optimum, as Section 3 showed with $4$ against $13$. Use it when the prefix ranking is trustworthy, or when latency dominates quality. Do not use it when a slightly worse prefix can lead to a much better completion.

**Exhaustive search** keeps every hypothesis: it explores all $b^H$ complete paths and guarantees the optimum. It is the oracle, not the method. Its weakness is cost: exponential in the depth, unusable beyond tiny trees. Use it to evaluate — to measure the gap between beam search and the optimum on small trees, as Section 7 did — and to test. Do not use it to decode.

**Beam search** keeps $B$ hypotheses: the best $B$ prefixes at each step. It is the practical version: linear cost in width and depth, no guarantee, usually good enough. Its weakness is the one Section 6 proved: the guarantee is gone at every width, and the failure is silent. Beam search is the method you run. It is rarely the method you trust without measuring.

These three compose in evaluation, not in code: exhaustive search is the baseline you measure against, greedy is the base case beam search generalizes, and beam search is the method you ship. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Start with greedy and measure the gap to the exhaustive optimum on small trees. If the gap is zero, greedy is enough. If the gap is large, raise the width one step at a time and watch the gap close — and watch the candidate count grow with it. Stop raising the width when the gap stops closing, not when the width feels large. The width is set by measurement, not by superstition.

The common failure is the reverse: setting a wide beam because "wider is better" and paying $B$ times the model cost for a gap that closed at width $2$. The width is the last place to spend compute, not the first.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real decoding runs.

> **Misunderstanding 1 — "Beam search is optimal."** No. Beam search is an approximation that prunes. It finds the optimum on the trees where the optimum's prefixes survive the beam, and it loses it on the trees where they do not. The test tree proves it: width $1$ returns $4$ while the optimum is $13$. Only exhaustive search — or A* with an admissible heuristic — guarantees the optimum.

> **Misunderstanding 2 — "Wider is always better."** No. Wider is usually better and always more expensive, and the improvement stops: on the test tree, width $3$ returns the same $13$ as width $2$, because there are only two candidates per depth. Paying for width beyond the branching buys nothing. Measure the gap, then stop.

> **Misunderstanding 3 — "Beam search samples from the model."** No. Beam search maximizes the score; it does not sample. It returns the highest-scoring complete hypotheses the beam kept, deterministically. Sampling draws from the distribution; beam search climbs it. The two have different purposes, and a beam search output is not a sample from the model.

> **Misunderstanding 4 — "The prefix score predicts the completion."** No. The prefix score measures the past; the completion depends on the future. The whole failure mode of Section 6 is a prefix that looks good and completes badly, and one that looks bad and completes well. If the prefix score predicted the completion, greedy would never lose.

> **Misunderstanding 5 — "Length normalization is just a detail."** No. It changes rankings: a length- $2$ sequence at $-1.2$ beats a length- $3$ sequence at $-1.5$ on raw sums, but loses on per-token averages, $-0.6$ against $-0.5$. In real decoding, where sequences end at different lengths, the normalization is a modeling decision that decides which answer wins.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of tracing a search by hand before trusting code.

### Q1 · Beginner: trace width 1 and width 2 by hand

**Question.** On the tree `{"S": [("A", 4), ("B", 3)], "A": [("X", 0)], "B": [("Y", 10)]}`, trace `search` with width $1$ and width $2$ at depth $2$. At which depth does greedy lose?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Width $1$: the beam starts as `[(0, ("S",))]`. At depth $1$, expansion gives $(4, (\text{"S"}, \text{"A"}))$ and $(3, (\text{"S"}, \text{"B"}))$; width $1$ keeps the first, pruning `"B"`. At depth $2$, expanding `"A"` gives $(4, (\text{"S"}, \text{"A"}, \text{"X"}))$. Width $2$: at depth $1$ both candidates survive; at depth $2$, expansion gives $(4, (\text{"S"}, \text{"A"}, \text{"X"}))$ and $(13, (\text{"S"}, \text{"B"}, \text{"Y"}))$, and the sort puts $13$ first.

**Answer.** Width $1$ returns $(4, (\text{"S"}, \text{"A"}, \text{"X"}))$; width $2$ returns $(13, (\text{"S"}, \text{"B"}, \text{"Y"}))$. Greedy loses at depth $1$, when it prunes `"B"`.

**What this teaches.** The loss happens at the first pruning, not at the end. If you traced the loss to depth $2$, you were looking at where the answer was returned, not where the branch was discarded. Pruning is permanent, so the depth that matters is the depth where the branch died.

</details>

### Q2 · Calculation: probabilities in log space

**Question.** The first token has probabilities $A = 0.6$ and $B = 0.4$. The best completion under $A$ has probability $0.5$; under $B$ it is $1.0$. Compute the whole-sequence probabilities, then the log-probabilities, and say which path wins and what greedy chooses. Here $\log$ is the natural logarithm.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The $A$ path has probability $0.6 \times 0.5 = 0.3$; the $B$ path has $0.4 \times 1.0 = 0.4$. The $B$ path wins. In log space: $\log 0.6 + \log 0.5 = -0.5108 + (-0.6931) = -1.2040$ for $A$, and $\log 0.4 + \log 1.0 = -0.9163 + 0 = -0.9163$ for $B$. The ranking is the same, because the logarithm is monotonic. Greedy picks $A$ at the first token, because $0.6$ beats $0.4$, and ends with $0.3$ — missing the optimum $0.4$.

**Answer.** $A$ path $0.3$ (log $-1.2040$); $B$ path $0.4$ (log $-0.9163$). The $B$ path wins; greedy picks $A$ and loses.

**What this teaches.** Log-probabilities preserve rankings while turning products into sums — which is why the code adds edge weights. If you computed the logs and got a different ranking, check the arithmetic: the logarithm is monotonic, so it cannot flip a comparison.

</details>

### Q3 · Coding: implement and test the search

**Question.** Implement `search(tree, start, width, depth)` and add tests for the width- $1$-versus-width- $2$ counterexample, the dead end, and one invalid input.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The reference implementation is in [solution.py](solution.py): validate the budget, start with a one-element beam, expand and prune once per depth, return `None` on a dead end and `beam[0]` otherwise. The tests in [test_lab.py](test_lab.py) check that `search(tree, "S", 1, 2)` returns $(4, (\text{"S"}, \text{"A"}, \text{"X"}))$ and `search(tree, "S", 2, 2)` returns $(13, (\text{"S"}, \text{"B"}, \text{"Y"}))$ — the counterexample — that `search({}, "S", 1, 1)` is `None`, and that `search({}, "S", 1, 0)` returns `(0, ("S",))`.

Add a test of your own for the guard clause: `search(tree, "S", 0, 1)` must raise `ValueError`, because a width of $0$ keeps nothing.

```python
def test_invalid_width(self):
    with self.assertRaises(ValueError):
        search({"S": [("A", 1)]}, "S", 0, 1)
```

**What this teaches.** The guard clause is part of the contract, not decoration. A test that only checks correct values cannot catch an implementation that silently accepts a width of $0$ and returns an empty beam. Negative tests — tests that something *must* fail — are how you prove the guard works.

</details>

### Q4 · Intermediate: the tie-break decides

**Question.** On the tree `{"S": [("A", 5), ("B", 5)], "A": [("X", 1)], "B": [("Y", 2)]}`, what does width $1$ return, what does width $2$ return, and why do they differ? Here the first-step scores tie at $5$.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** At depth $1$, expansion gives $(5, (\text{"S"}, \text{"A"}))$ and $(5, (\text{"S"}, \text{"B"}))$. The scores tie, so the sort key's second element — the path tuple — decides: `("S", "A")` is lexicographically smaller than `("S", "B")`, so `"A"` comes first. Width $1$ keeps only `"A"` and returns $(6, (\text{"S"}, \text{"A"}, \text{"X"}))$.

Width $2$ keeps both, and at depth $2$ the candidates are $(6, (\text{"S"}, \text{"A"}, \text{"X"}))$ and $(7, (\text{"S"}, \text{"B"}, \text{"Y"}))$; the sort puts $7$ first, so width $2$ returns $(7, (\text{"S"}, \text{"B"}, \text{"Y"}))$. They differ because the tie-break, not the tree, chose the survivor at depth $1$.

**Answer.** Width $1$ returns $(6, (\text{"S"}, \text{"A"}, \text{"X"}))$; width $2$ returns $(7, (\text{"S"}, \text{"B"}, \text{"Y"}))$. The tie-break on the path tuple decides.

**What this teaches.** Deterministic tie-breaking is reproducible, but it is also arbitrary: the lexicographically smaller path has no claim to being better. If you got $(7, (\text{"S"}, \text{"B"}, \text{"Y"}))$ for width $1$, you probably assumed the tie would resolve toward the better completion — but the completion is not visible at depth $1$, and the code cannot know it.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that a wider beam actually helps, rather than merely costing more?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Generate finite trees with exact exhaustive oracles — a branching factor of $3$ and depth $4$ gives $3^4 = 81$ complete paths, small enough to enumerate. Sweep the beam width over $1$, $2$, $3$, and $5$, and for each width record the best score found, the gap to the exhaustive optimum, the number of candidates generated, and the memory used.

On the seeded tree in Section 7, width $1$ already finds the optimum $28$ with $12$ candidates, while width $5$ generates $42$ candidates for the same $28$ — the gap closed at width $1$ and the extra width bought nothing. Then build trees where the optimum hides behind a weak prefix — the test tree's pattern, with a first-step gap of $1$ and a completion gap of $10$ — and measure the gap closing as the width grows.

Report the gap and the candidate count together, and let the task owner decide the trade-off. Add deterministic tie-breaking and duplicate-state detection as separate variables, and evaluate token cost separately from node count: a search that looks cheap in nodes can be expensive in model calls.

**Limits.** Finite trees with additive scores establish mechanism behavior, not decoding quality. They have no model, no EOS handling, no length normalization, and no notion of whether the highest-scoring sequence is the best answer. A beam that is perfect on these trees can still return a fluent, likely, wrong sequence from a real model. State these limits in the report, alongside the results, and do not present toy numbers as evidence about LLM decoding.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

Beam search keeps $B$ partial hypotheses instead of one, so a good completion that starts with an unremarkable prefix survives long enough to win — width $2$ finds $13$ where greedy finds $4$ on the same tree. The cost is linear in width and depth, $O(HBb)$ candidates plus sorting, against $O(b^H)$ for exhaustive search, which is why the beam is the practical default and exhaustive search is the oracle.

The failure is silent and early: pruning discards a branch permanently at the first depth where it looks worse, and no later step can recover it. Log-probabilities turn sequence products into additive sums, which is what the code's score accumulation computes — and length normalization changes rankings between sequences of different lengths, so it is a modeling decision, not a detail.

No width guarantees the optimum, because the best completion can always hide behind the $(B+1)$-th best prefix, and the prefix score is not an admissible bound on the future. And the width is set by measurement — the gap to the exhaustive optimum on your trees, against the candidate count — not by a feeling about what "wide enough" means.

**Self-check.** Can you trace width $1$ and width $2$ by hand on the test tree, and say at which depth greedy loses? Can you convert the probability example to log space and show the ranking is preserved? Can you explain why width $3$ returns the same answer as width $2$ on the test tree, and what the candidate counts say about the cost of width $5$?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 53-beam-search --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into admissible bounds, length normalization, and a layered research experiment. Lesson 54 turns from searching over sequences to the attention mechanism that scores them — the point where the search meets the model.
