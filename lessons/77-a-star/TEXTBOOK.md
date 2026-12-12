# A*: the shortest path, found by guessing well

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Core · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lessons 01–02, especially Python data structures; Lesson 53 (beam search) helps but is not required

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have traced a shortest path by hand and in code, and you will know exactly which line of the code protects optimality. Second pass: Sections 5–9, then change one variable at a time — the heuristic, the edge weights, the graph — and watch optimality survive or break.

The mathematics in Section 8 is the reason the code in Section 4 looks the way it does. Read them in that order and the proof will feel earned rather than imposed.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A courier who guesses well](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the search](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: how much work does the guess save?](#chapter-section-6)
- [7. From code to a proof sketch](#chapter-section-7)
- [8. The mathematics of optimality](#chapter-section-8)
- [9. The cost of remembering the path](#chapter-section-9)
- [10. A*, Dijkstra, greedy, breadth-first](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A courier who guesses well

The direct path costs 5; going via A costs 4. Can a bad heuristic make A* stop too soon?

![Three-panel example: Two routes — Direct: 5; via A: 2 + 2 — The route via A is shorter. / An admissible estimate — h(A) = 2, f(A) = 4 — Expand A first; find cost 4. / An overestimate — h(A) = 4, f(A) = 6 — The goal pops first; A* returns 5.](../../docs/diagrams/textbook/77-mobile-example.svg)
**Figure 77.1.** The goal pops first; A* returns 5.

Imagine a courier crossing a city to deliver one parcel. She has a map, the streets have known travel times, and she wants the fastest route. One way to find it is to explore outward from the start in all directions, always extending the shortest known partial route first. That works, and it is called Dijkstra's algorithm.

Now give the courier one more piece of information: a guess of how far each street corner is from the destination. The guess does not have to be exact. The straight-line distance is a good one — no road route can be shorter than the straight line, so the guess never overestimates.

With that guess, the courier can rank corners by "time already spent plus guessed time remaining" and always explore the most promising corner first. Streets heading away from the destination get low priority, because their guessed remaining time is large. The search leans toward the goal instead of spreading in a circle.

That is A*. It is Dijkstra's algorithm plus a guess, and the guess changes everything about how much work the search does — while changing nothing about the answer, provided the guess never overestimates. The whole chapter is about that proviso: what "never overestimates" means, why it guarantees the shortest path, what happens when it fails, and how much work the guess actually saves.

> **Key idea.** A* spends its effort where the goal probably is, and proves optimality with arithmetic, not luck. The guess guides the search; the rule that the guess must never overestimate is what makes the answer trustworthy. If you remember one sentence from this chapter, remember that one.

The same idea shows up wherever an agent plans: choosing the next tool call, ordering subgoals, searching a state space. Whenever the search space is too big to explore blindly, a good guess focuses it — and whenever the guess is dishonest, the answer is wrong in a way that looks confident.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any formula, there are five ideas. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and the priority queue will look like magic.

### graph

A graph is a set of nodes joined by directed edges, where each edge carries a nonnegative weight. Here a node is a place or a state, an edge is one move from one node to another, and the weight is the cost of that move. The graph in this chapter is a dictionary: each node maps to a list of pairs, where each pair is a neighbor and the cost of moving to it.

### path cost

The path cost, written $g(n)$, is the total weight of the cheapest path found so far from the start node to node $n$. Here $g$ stands for the cost already paid, $n$ is the node, and $g(n)$ is a number, not a guess. It only ever decreases as the search finds cheaper ways to reach $n$.

### heuristic

A heuristic, written $h(n)$, is an estimate of the remaining cost from node $n$ to the goal. Here $h$ stands for the guess, $n$ is the node, and $h(n)$ is a number that may be wrong. The only heuristic this chapter trusts is one that never overestimates: $h(n) \leq h^*(n)$, where $h^*(n)$ is the true cheapest remaining cost from $n$ to the goal. A heuristic with that property is called admissible.

### priority

The priority, written $f(n)$, is the sum $f(n) = g(n) + h(n)$. Here $f$ stands for the estimated total cost of the best route that passes through $n$, $g(n)$ is the cost already paid to reach $n$, and $h(n)$ is the guessed cost still to pay. The search always expands the node with the smallest $f$, because that node is the most promising complete route known so far.

### open list

The open list is a priority queue of nodes waiting to be expanded, ordered by $f$. Here "open" means discovered but not yet expanded, and the queue always hands out the smallest- $f$ node next. This chapter implements it with a heap, and the heap may hold stale entries — old, worse records for a node that has since been reached more cheaply — which the search must recognize and skip.

Notice what is missing from these definitions. There is no mention of grids, maps, or robots. That is deliberate. A* is a search idea, not a geography idea. The nodes could be street corners, tool-call states, or positions in a puzzle. The definitions work for all of them, and the lab uses an abstract four-node graph so that nothing distracts from the numbers.

![Courier at a crossroads: Dijkstra loops in a circle, A* leans toward the flag, signpost reads f = g + h](../../docs/diagrams/textbook/77-courier-crossroads.svg)
**Figure 77.2.** Dijkstra spreads in a circle; A* leans toward the goal because f = g + h ranks the most promising route first.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us trace the lab graph by hand. The graph has four nodes, and the edges are: S to A costs 4, S to B costs 1, B to A costs 1, A to G costs 1. The heuristic is $h(B) = 2$ and $h(A) = 1$, with $h(S) = 0$ and $h(G) = 0$ by default.

The start is S and the goal is G. Before trusting the trace, check the heuristic: the true remaining costs are $h^*(S) = 3$, $h^*(B) = 2$, $h^*(A) = 1$, $h^*(G) = 0$. Every heuristic value is less than or equal to the true cost, so this heuristic is admissible.

The cheapest route is S to B to A to G, with total cost $1 + 1 + 1 = 3$.

Walk through the search slowly, because every later section refers back to this trace.

The heap starts with one entry: S, with $g = 0$ and $f = 0 + 0 = 0$. Pop S. It is not the goal, so expand it. Two neighbors appear: A with $g = 4$ and $f = 4 + 1 = 5$, and B with $g = 1$ and $f = 1 + 2 = 3$. Both go into the heap.

Pop the smallest $f$: B, with $g = 1$ and $f = 3$. Expand it. Its neighbor A can now be reached with $g = 2$, which is cheaper than the $g = 4$ already recorded, so A is pushed again with $f = 2 + 1 = 3$. The heap now holds two entries for A: the old one with $g = 4$ and $f = 5$, and the new one with $g = 2$ and $f = 3$.

Pop the smallest $f$: A, with $g = 2$ and $f = 3$. Expand it. Its neighbor G can be reached with $g = 3$, so G is pushed with $f = 3 + 0 = 3$.

Pop the smallest $f$: G, with $g = 3$ and $f = 3$. It is the goal, so the search returns cost 3 and the path S, B, A, G. The run used 4 pops. The stale entry for A, with $g = 4$ and $f = 5$, is still sitting in the heap, never popped, because the goal's $f = 3$ is smaller. In a larger graph a stale entry can surface first, and the code must skip it; Section 4 shows the line that does that.

| Pop | Node | $g$ | $h$ | $f$ | What happens next |
|---|---|---|---|---|---|
| 1 | S | 0 | 0 | 0 | Push A with $f = 5$, B with $f = 3$ |
| 2 | B | 1 | 2 | 3 | Push A again with $f = 3$, cheaper than before |
| 3 | A | 2 | 1 | 3 | Push G with $f = 3$ |
| 4 | G | 3 | 0 | 3 | Goal: return cost 3, path S, B, A, G |

Three things in this table deserve attention.

First, **A is pushed twice, and that is the mechanism working, not a bug**. The first push records the expensive direct route from S, with $g = 4$. The second push records the cheaper route through B, with $g = 2$. A search that refused to reconsider A would return the cost-5 route S, A, G and never discover the cost-3 route. Reopening an improved node is what makes the answer optimal.

Second, **the $f$ values along the optimal path never decrease**: 0, then 3, then 3, then 3. That is not a coincidence. Section 8 proves that a consistent heuristic makes $f$ nondecreasing along any path, and this heuristic is consistent: $h(B) = 2$ is exactly the edge cost 1 plus $h(A) = 1$, and $h(A) = 1$ is exactly the edge cost 1 plus $h(G) = 0$. When $f$ never decreases, the first time the goal is popped, no better route can still be hiding in the heap.

Third, **the goal is returned when it is popped, not when it is first pushed**. In this run the two moments happen to give the same answer, but they are different rules, and Section 7 shows a graph where returning on push gives cost 10 instead of the true optimum 2. The pop rule is load-bearing. Remember it.

![Four nodes S, B, A, G with edge costs and a heap topped by B f=3; an orange arrow traces S to B to A to G](../../docs/diagrams/textbook/77-trace-heap.svg)
**Figure 77.3.** The heap hands out B first (f = 3); the cheaper route through B reaches A with g = 2, and the goal pops with cost 3.

<a name="chapter-section-4"></a>

## 4. Building the search

Here is the complete search. It is twelve lines long, and you should read every one of them, because there is nothing else hiding behind it — no framework, no hidden state, no magic.

```python
def astar(graph, start, goal, heuristic):
    import heapq, itertools, math
    if any(w < 0 or not math.isfinite(w) for edges in graph.values() for _, w in edges):
        raise ValueError("invalid edge")
    if heuristic.get(goal, 0) != 0 or any(not math.isfinite(h) for h in heuristic.values()):
        raise ValueError("invalid heuristic")
    seq = itertools.count()
    best = {start: 0}
    heap = [(heuristic.get(start, 0), next(seq), 0, (start,))]
    while heap:
        _, _, g, path = heapq.heappop(heap)
        u = path[-1]
        if g != best[u]:
            continue
        if u == goal:
            return g, path
        for v, w in graph.get(u, ()):
            n = g + w
            if n < best.get(v, math.inf):
                best[v] = n
                heapq.heappush(heap, (n + heuristic.get(v, 0), next(seq), n, path + (v,)))
    return None
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

The two guard clauses come first, before any search happens. The first rejects negative or non-finite edge weights: `any(w < 0 or not math.isfinite(w) for edges in graph.values() for _, w in edges)`. A negative edge would break the assumption that extending a path never makes it cheaper, which is what the optimality proof in Section 8 depends on. A non-finite weight — infinity or not-a-number — would poison every comparison after it. Both raise `ValueError("invalid edge")` before a number is ever returned.

`seq = itertools.count()` creates a tie-breaker. Heap entries are tuples, and Python compares tuples element by element. Two entries can share the same $f$, and without the counter the comparison would move on to the $g$ values and then the paths — slow, and fragile if path types ever differ. The counter guarantees ties break by insertion order: earlier entries pop first. It is bookkeeping, not mathematics, but without it the heap is fragile.

`best = {start: 0}` records the cheapest $g$ found so far for each node, starting with the start node at cost 0. This dictionary is the search's memory. Every later decision — whether to push a neighbor, whether to skip a stale entry — consults it.

`heap = [(heuristic.get(start, 0), next(seq), 0, (start,))]` seeds the heap with the start node. Each entry holds four things: the priority $f$, the tie-breaker counter, the path cost $g$, and the whole path as a tuple. Note that $f$ comes first, because the heap orders by the first element, and that the path is stored in full: this implementation trades memory for simplicity, and Section 9 counts that cost.

The main loop pops the smallest- $f$ entry: `_, _, g, path = heapq.heappop(heap)`, and `u = path[-1]` takes the last node of the path. Then comes the stale check: `if g != best[u]: continue`. If this entry's $g$ is not the best known cost for $u$, a cheaper route to $u$ has been found since this entry was pushed, and the entry is discarded without expanding it. This is the line that makes reopening safe: old entries are ignored, not expanded.

Then the goal test: `if u == goal: return g, path`. This is the pop rule from Section 3, and its position matters. It comes after the stale check, so a stale goal entry can never cause a wrong return, and it comes before expansion, so the search stops the moment the cheapest goal entry surfaces. The returned $g$ is the optimal cost, by the proof in Section 8.

Expansion is the last block. For each neighbor $v$ with edge weight $w$, the candidate cost is `n = g + w`. The condition `if n < best.get(v, math.inf)` accepts the candidate only when it improves on the best known cost for $v$ — strictly less, so equal-cost re-routes do not churn the heap.

On improvement, `best[v] = n` records the new best, and the new entry is pushed with priority $n + h(v)$. Nodes never seen before have no entry in `best`, so `best.get(v, math.inf)` returns infinity and any finite candidate is accepted.

If the heap empties without the goal ever popping, the function returns `None`. That is an honest answer: the goal is unreachable from the start in this graph. It is not an error, and it is not a zero. Code that confuses "no path" with "zero-cost path" will silently invent routes that do not exist.

### Trying it with the lab graph

Run the lab graph through the function and check that the answers match your hand trace:

```python
graph = {"S": [("A", 4), ("B", 1)], "B": [("A", 1)], "A": [("G", 1)]}
assert astar(graph, "S", "G", {"B": 2, "A": 1}) == (3, ("S", "B", "A", "G"))
assert astar(graph, "S", "G", {}) == (3, ("S", "B", "A", "G"))
assert astar({}, "S", "G", {}) is None
assert astar(graph, "S", "S", {"S": 0}) == (0, ("S",))
```

The second assertion is worth pausing on. With an empty heuristic dictionary, every $h$ defaults to 0, and A* becomes Dijkstra's algorithm: same answer, same 4 pops on this small graph, but different $f$ values — 0, 1, 2, 3 instead of 0, 3, 3, 3. The heuristic changes the order of exploration, not the answer, when it is admissible.

The third assertion checks the unreachable case, and the fourth the trivial case: start equals goal, cost 0, path with one node. Run them with `python scripts/check.py 77-a-star --exercise` after implementing [exercise.py](exercise.py).

### What this code is not

This is not a grid pathfinder with graphics. There is no map, no visualization, no movement. This is not a planner for a real agent: the graph is given in full, the edge costs are exact numbers, and nothing changes while the search runs. And this is not a production routing engine — it stores whole paths in the heap and assumes the graph fits in memory.

That spareness is the point. When you later use A* inside an agent — to order tool calls, to plan subgoal sequences, to search a state space — it will be this same loop with a bigger graph and a learned heuristic. Each of those additions will be easier to judge because you have already seen the twelve lines underneath. The heuristic changes. The loop does not.


<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A search that only works when everything goes right is a demo. The interesting part of the design is what happens when the inputs are wrong, because a wrong heuristic does not raise an error — it returns a confident wrong answer. There are four failure modes in this chapter, and only three of them are loud.

**Negative edge weights.** A negative edge breaks the search's core assumption: that extending a path never makes it cheaper. With a negative edge, a node popped as "cheapest" might later be reached more cheaply through a longer route, and the goal test on pop no longer guarantees optimality. The code refuses to run: `astar({"S": [("G", -1)]}, "S", "G", {})` raises `ValueError("invalid edge")`. Refusing is the right response. Silently running would return a number that looks optimal and is not.

**A dishonest heuristic at the goal.** The goal's remaining cost is zero, so $h(G)$ must be 0. A caller who passes $h(G) = 1$ has made an error — perhaps a table built for a different goal — and the code raises `ValueError("invalid heuristic")` rather than searching with a broken ruler. The same guard rejects infinite heuristic values. A heuristic of infinity would make every $f$ infinite and the heap order meaningless.

**An unreachable goal.** This is not an error, and the code does not treat it as one. `astar({}, "S", "G", {})` returns `None`. The heap empties, the loop ends, and the caller gets a clear signal: there is no path.

**The silent danger: an overestimating heuristic.** This one raises nothing. It returns a path, a cost, and a tuple — all well-formed, all wrong in the only way that matters. Run the lab graph with $h(B) = 10$, an overestimate of the true remaining cost 2:

```python
assert astar(graph, "S", "G", {"B": 10, "A": 1}) == (5, ("S", "A", "G"))
```

The search returns cost 5 along S, A, G, while the true optimum is 3 along S, B, A, G. Trace it: S pops with $f = 0$ and pushes A with $f = 4 + 1 = 5$ and B with $f = 1 + 10 = 11$. A pops next with $f = 5$, pushes G with $f = 5 + 0 = 5$.

G pops with $f = 5$ and the search returns — B, with its inflated $f = 11$, is never expanded at all. The overestimate did not just slow the search down. It hid the entire good branch behind a large number, and the search confidently returned the expensive route.

The optimality gap is $5 - 3 = 2$, and the returned cost is about 1.67 times the optimum, since $5 / 3 \approx 1.67$.

Here is the subtlety that makes this failure mode worth a whole section. An overestimate does not always break optimality. Run the same graph with $h(A) = 10$ instead, overestimating the true remaining cost 1 by a factor of ten:

```python
assert astar(graph, "S", "G", {"B": 2, "A": 10}) == (3, ("S", "B", "A", "G"))
```

The answer is still optimal. B pops with $f = 3$ and pushes A with $g = 2$ and $f = 2 + 10 = 12$. A pops with $f = 12$ — a large number, but still the smallest in the heap — expands, and pushes G with $f = 3$.

G pops and returns cost 3. The overestimate delayed A's expansion but could not change A's $g$, and the goal's $f$ was still the smallest when it mattered. So "inadmissible" and "wrong answer" are different claims. An inadmissible heuristic *can* return a wrong answer, and sometimes it does not. That is exactly why it is dangerous: it fails intermittently, on some graphs and not others, and a test suite that only covers the lucky graphs will certify a broken heuristic.

> **Common mistake.** Testing a heuristic on one graph and declaring it admissible. Admissibility is a claim about every node in every graph the search will ever see: $h(n) \leq h^*(n)$ for all $n$. One passing test proves nothing about the next graph. Prove the bound from the structure of the problem — for example, a straight-line distance can never exceed a road distance — or do not claim it at all.

![Nodes S, B, A, G with B crossed out in red and a price tag h(B) = 10; a red arrow takes the long way S to A to G, cost 5, wrong answer](../../docs/diagrams/textbook/77-overestimate.svg)
**Figure 77.4.** With h(B) = 10, B is never expanded, so the search returns the cost-5 route S, A, G instead of the cost-3 optimum.

<a name="chapter-section-6"></a>

## 6. The hard question: how much work does the guess save?

So far the heuristic has been a correctness device: admissible means optimal, overestimating means possibly wrong. But the heuristic also has a second job, which is saving work. The natural question is how much work it actually saves — and the honest answer is that it depends on the graph, in a way that is easy to get wrong.

Run one experiment with three settings on two graphs. The first graph is a decoy: S connects to A with cost 1 and to B with cost 1; A connects to G with cost 100 and B connects to G with cost 1. The heuristic is $h(A) = 90$, which is admissible because the true remaining cost from A is 100, and $h(B) = 1$, which is exact.

The second graph is the lab graph from Section 3. Count heap pops, including the final goal pop, for A* with the admissible heuristic and for Dijkstra's algorithm, which is A* with $h = 0$ everywhere.

| Graph | A* pops | Dijkstra pops | Answer |
|---|---|---|---|
| Decoy | 3: S, B, G | 4: S, A, B, G | Cost 2, path S, B, G |
| Lab graph | 4: S, B, A, G | 4: S, B, A, G | Cost 3, path S, B, A, G |

On the decoy graph, the heuristic earns its keep. A* pops S, then B with $f = 1 + 1 = 2$, then G with $f = 2$ — and A, whose $f = 1 + 90 = 91$, is never expanded at all. Dijkstra pops S, then A and B tie at $f = 1$ — A pops first by insertion order — then B, then G. One wasted expansion, on a four-node graph, from a heuristic that could tell the expensive branch from the cheap one.

On the lab graph, the heuristic saves nothing. Both settings pop the same four nodes. The heuristic's $f$ values differ — 0, 3, 3, 3 for A* against 0, 1, 2, 3 for Dijkstra — but the pop order is identical, so the work is identical. A heuristic only saves work when it separates good nodes from bad ones. When every node looks equally promising, the search does the same work with or without it.

Now the counterexample that breaks the naive story "a better heuristic always means less work." Take a 4 by 4 grid where each move costs 1, the start is the corner (0, 0), the goal is the opposite corner (3, 3), and the heuristic is Manhattan distance. The shortest path costs 6.

Run both settings: A* pops 16 nodes and Dijkstra pops 16 nodes. Every node in the grid has $f = 6$ — each step toward the goal raises $g$ by 1 and lowers $h$ by 1 — so the heuristic cannot distinguish any node from any other, and the search visits the whole grid either way.

The heuristic is admissible, it is even exact along the shortest paths, and it saves zero work.

> **Key idea.** A heuristic saves work only when it separates good nodes from bad ones. Admissibility buys correctness; separation buys speed. A heuristic can have the first without the second, and no amount of admissibility will make a tie-heavy graph search faster. Measure pops on your graph, not on a slogan.

A production search needs more than either setting: a tie-breaking rule that prefers deeper nodes when $f$ ties, a cap on expansions so a bad heuristic cannot burn an unbounded budget, and a sanity check on the heuristic before trusting the answer. The twelve lines in this chapter are the beginning of that design, not the end of it. Exercise Q5 asks you to run the comparison yourself.

<a name="chapter-section-7"></a>

## 7. From code to a proof sketch

Up to now we have talked about the search as code. It is useful to step back and describe it as a set of promises, because the promises are what make the answer trustworthy — and explicit promises can be tested.

The search maintains three invariants, one per piece of state. First, `best[v]` is always the cheapest $g$ found so far for node $v$, and it only ever decreases. Second, every heap entry's $f$ equals its $g$ plus the heuristic at its node, so the heap always orders nodes by estimated total cost. Third, every node in the heap was discovered through a real path from the start, so no entry is invented. Each of these is a property you can write a test for.

The most consequential promise is the pop rule, and it deserves its own demonstration. Consider a graph where S connects directly to G with cost 10, and also to A with cost 1, while A connects to G with cost 1. The true optimum is 2, along S, A, G. Run the code:

```python
assert astar({"S": [("G", 10), ("A", 1)], "A": [("G", 1)]}, "S", "G", {}) == (2, ("S", "A", "G"))
```

Trace it: S pops and pushes G with $f = 10$ and A with $f = 1$. A pops next and pushes G again with $f = 2$. The heap holds G with $f = 10$ and G with $f = 2$. The $f = 2$ entry pops first, and the search returns cost 2.

If the code had returned when G was first *pushed* — with $f = 10$ — it would have returned cost 10, five times the optimum. The push is a rumor. The pop is a verdict. The gap between them is the whole reason the goal test sits where it does in the code.

A policy $\pi$ is not involved here, and that is worth noting. A* is a deterministic search: given the same graph and heuristic, it returns the same answer every time. That determinism is a feature — the search can be tested exactly and debugged by tracing pops. When an agent replaces the hand-written heuristic with a learned one, the determinism goes away, and the guarantees in Section 8 go with it unless the learned heuristic is also provably admissible. That trade is the subject of Lesson 78.

> **Common mistake.** Returning the goal when it is first generated instead of when it is popped. A generated goal entry is only a candidate. Until it is the smallest $f$ in the heap, a cheaper route to the goal may still be undiscovered. The pop is the proof; the push is not.

<a name="chapter-section-8"></a>

## 8. The mathematics of optimality

Everything so far has been about one graph and a handful of pops. Now step back and ask why admissibility guarantees optimality on *any* graph. The answer is a short proof, and it deserves a slow reading, because the proof is the reason the engineering in Sections 4 and 5 exists.

Fix a graph with nonnegative edge weights, a start node $s$, a goal node $t$, and an admissible heuristic $h$. Let $C^*$ be the cost of the cheapest path from $s$ to $t$. Here $C^*$ is the optimum — a number the search does not know, but the proof can talk about. The claim is: when the goal is popped, its $g$ equals $C^*$.

Start with one fact about any node $n$ on some cheapest path from $s$ to $t$. Its $f$ value satisfies $f(n) = g(n) + h(n)$, where $g(n)$ is the cheapest cost to reach $n$ along that path and $h(n)$ is the heuristic. Admissibility says $h(n) \leq h^*(n)$, where $h^*(n)$ is the true cheapest remaining cost from $n$ to $t$.

Adding $g(n)$ to both sides gives $f(n) \leq g(n) + h^*(n) = C^*$, because $g(n)$ plus the true remaining cost is exactly the cost of the cheapest path through $n$, which is $C^*$. So every node on a cheapest path has $f \leq C^*$.

Now run the search. Until the goal is popped, at least one node on some cheapest path is always in the heap with $f \leq C^*$ — the start node begins there, and whenever such a node is expanded, its successor on the cheapest path enters the heap with $f \leq C^*$.

The heap always pops the smallest $f$, so the goal can only be popped when the smallest $f$ in the heap is the goal's $f$. At that moment, the goal's $f$ is less than or equal to $C^*$, because some cheapest-path node with $f \leq C^*$ is still in the heap or was already popped.

But the goal's $f$ equals its $g$, since $h(t) = 0$, and its $g$ cannot be less than $C^*$. So the goal's $g$ equals $C^*$. The search returns the optimum.

Check the proof against the lab numbers. Along the optimal path S, B, A, G, the $f$ values are $f(S) = 0 + 0 = 0$, $f(B) = 1 + 2 = 3$, $f(A) = 2 + 1 = 3$, $f(G) = 3 + 0 = 3$, and $C^* = 3$.

Every $f$ is less than or equal to 3, exactly as the proof requires. With the overestimating heuristic $h(B) = 10$, the proof breaks at the first step: $f(B) = 1 + 10 = 11$, which is greater than $C^* = 3$, so B's entry no longer certifies that a cheap route exists, and the goal pops with $g = 5$ instead.

Now the second half of the mathematics: consistency. A heuristic is consistent when $h(n) \leq c(n, n') + h(n')$ for every edge from $n$ to $n'$, where $c(n, n')$ is the edge cost. Here $h(n)$ is the guess at $n$, $c(n, n')$ is the cost of moving to $n'$, and $h(n')$ is the guess at $n'$ — the guess at $n$ can never exceed the cost of one step plus the guess after it.

Consistency implies admissibility, by induction along a cheapest path, and it buys something extra: $f$ never decreases along any path. The derivation is one line. For an edge from $n$ to $n'$, the successor's $f$ is $f(n') = g(n') + h(n') = g(n) + c(n, n') + h(n')$, and consistency gives $c(n, n') + h(n') \geq h(n)$, so $f(n') \geq g(n) + h(n) = f(n)$.

Check it on the lab graph: $f(B) = 3 \geq f(S) = 0$, $f(A) = 3 \geq f(B) = 3$, $f(G) = 3 \geq f(A) = 3$. Nondecreasing, as promised.

The practical consequence is that with a consistent heuristic, the first time a node is popped, its $g$ is already final — no cheaper route to it can appear later — so the search never needs to reopen a popped node. The code in this chapter reopens anyway, through the `best` update and the stale check, because it does not assume consistency. That is a deliberate teaching choice: the code is correct for admissible heuristics, consistent or not, and the extra reopening is the price of that generality.

Now the assumptions, because they matter as much as the proof. The proof assumed nonnegative edge weights, a finite graph, an admissible heuristic, and $h(t) = 0$. Real agent planning violates the last two routinely: learned heuristics overestimate, edge costs are uncertain, and the graph is generated on the fly rather than given in full.

So the theorem is not a promise about a real agent's plan. It is a teaching model, and its value is what it motivates: prove the bound when you can, measure the optimality gap when you cannot, and never trust a search whose heuristic you have not checked.

<a name="chapter-section-9"></a>

## 9. The cost of remembering the path

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what the search remembers, and what remembering costs.

Look again at the code. Every heap entry carries a whole path tuple: `path + (v,)` builds a new tuple one element longer than the parent's path. At depth $d$, where $d$ is the number of edges in the path, each entry costs $O(d)$ memory to store, and each push costs $O(d)$ time to copy.

If the heap holds $N$ entries, where $N$ is the number of discovered nodes, the memory is $O(N \cdot d)$ in the worst case — every entry paying for the full path that led to it.

The heap operations themselves cost $O(\log N)$ per push and per pop, where $N$ is the number of entries in the heap: each operation walks the height of the heap, which grows logarithmically. On the lab graph the heap never holds more than 2 entries, so each operation is trivial. The total work is the number of pops times $O(\log N)$ plus the number of pushes times $O(d)$ for the path copies. The path copies dominate whenever paths are long.

The fix is not to stop remembering. It is to remember pointers instead of paths: store each node's parent, and reconstruct the path once, at the end, by walking parents back from the goal. That costs $O(d)$ once instead of $O(d)$ per push, and $O(N)$ memory instead of $O(N \cdot d)$.

The teaching code stores full paths because it is the simplest correct behavior — the returned path is right there in the heap entry, with no reconstruction step to get wrong. Production replaces it with parent pointers, and that replacement is a design decision with its own trade-off: parent pointers save memory but make the code harder to read, and harder-to-read code is where stale-entry bugs hide.

The worst-case expansion count is the other half of the cost story. With branching factor $b$ and solution depth $d$, an uninformed search can expand $O(b^d)$ nodes in the worst case, where $b$ is the number of successors per node and $d$ is the depth of the goal. A good heuristic cuts that exponent in practice — the decoy graph in Section 6 shows one expansion saved on four nodes — but the worst case stays exponential, because a heuristic that cannot distinguish nodes cannot prune them.

That is the same lesson as Section 6, stated as complexity: admissibility bounds the answer, not the work.


<a name="chapter-section-10"></a>

## 10. A*, Dijkstra, greedy, breadth-first

Four searches, one family, and choosing between them is the first design decision in any planning problem. They differ in exactly one place: what they use as the priority.

A **breadth-first search** expands nodes in order of depth, ignoring edge costs entirely. It is optimal only when every edge costs the same, because then depth and cost coincide. It is the right tool for unweighted puzzles and the wrong tool the moment costs vary.

**Dijkstra's algorithm** expands nodes in order of $g$, the cost already paid. It is A* with $h = 0$ everywhere. It is optimal for nonnegative weights and needs no heuristic at all, which makes it the safe default when no good guess exists. Its weakness is the one from Section 1: it explores in all directions equally, and on a large graph that is expensive.

**Greedy best-first search** expands nodes in order of $h$ alone, ignoring $g$. It rushes toward the goal and is often fast, but it is not optimal: it can walk down a cheap-looking corridor that ends in an expensive finish, because it never asks what the trip has already cost. Use it when speed matters more than optimality and the heuristic is reliable — and measure the gap, because "often fast" is not a guarantee.

**A*** expands nodes in order of $f = g + h$. It is optimal when $h$ is admissible, and it is usually faster than Dijkstra when $h$ separates good nodes from bad ones. It is the right tool when a trustworthy admissible heuristic exists and the goal is a single node with a well-defined cost.

These four compose. A planner can run greedy search to find a first feasible route quickly, then run A* to improve it. A system can fall back to Dijkstra when its heuristic fails a sanity check. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Start with Dijkstra when you have no trustworthy guess. Add a heuristic only when you can prove it never overestimates, or when you have measured the optimality gap and decided it is acceptable. Add greediness only when speed matters more than the answer being right.

![Four panels: BFS a neat circle, Dijkstra a bigger circle, Greedy a narrow dart toward a flag, A* a teardrop leaning toward a flag](../../docs/diagrams/textbook/77-four-searches.svg)
**Figure 77.5.** Breadth-first and Dijkstra spread in circles; greedy darts at the goal and A* leans toward it while staying optimal.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real money.

> **Misunderstanding 1 — "A* is always faster than Dijkstra."** No. On the lab graph both pop 4 nodes, and on the 4 by 4 grid both pop 16 nodes. A heuristic only saves work when it separates good nodes from bad ones. When every node has the same $f$, the search does the same work with or without the guess.

> **Misunderstanding 2 — "A bigger heuristic is better."** No. A bigger heuristic is only better while it stays admissible. The moment it overestimates, optimality is gone: $h(B) = 10$ returns cost 5 instead of 3. The best heuristic is the largest admissible one, not the largest one.

> **Misunderstanding 3 — "The goal is optimal as soon as it is found."** No. A goal entry sitting in the heap is a candidate. Only the pop certifies it: Section 7 showed a graph where returning on push gives cost 10 instead of the true optimum 2. The push is a rumor; the pop is the verdict.

> **Misunderstanding 4 — "A* never revisits a node."** No. Reopening is the mechanism: A is pushed twice in the lab trace, first with $g = 4$ and then with $g = 2$, and the cheaper push is what finds the optimum. A search that refused to reconsider a node would return the first route it found, not the cheapest one.

> **Misunderstanding 5 — "Setting the heuristic to zero means there is no heuristic, so A* breaks."** No. Zero is a perfectly good heuristic: it never overestimates, so A* with $h = 0$ is Dijkstra's algorithm, optimal and well-defined. Zero is the safest heuristic there is. It just does not save any work.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of tracing a search by hand before trusting it.

### Q1 · Beginner: trace the pops

**Question.** On the lab graph — S to A costs 4, S to B costs 1, B to A costs 1, A to G costs 1 — with $h(B) = 2$ and $h(A) = 1$, list every pop in order with its $g$, $h$, and $f$. How many pops happen, and what is returned?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Start with S in the heap: $g = 0$, $h = 0$, $f = 0$. Pop S and push A with $g = 4$, $f = 4 + 1 = 5$, and B with $g = 1$, $f = 1 + 2 = 3$. The smallest $f$ is B, so pop B next: $g = 1$, $f = 3$.

B's neighbor A is now reachable with $g = 2$, cheaper than 4, so push A again with $f = 2 + 1 = 3$. Pop A with $g = 2$, $f = 3$, and push G with $g = 3$, $f = 3 + 0 = 3$. Finally pop G: $g = 3$, $f = 3$, and it is the goal.

**Answer.** Four pops — S with $f = 0$, B with $f = 3$, A with $f = 3$, G with $f = 3$ — returning cost 3 and the path S, B, A, G.

**What this teaches.** Pops are the unit of work, and $f$ is the order. If you can list the pops, you can predict the answer; if you cannot, you are guessing. Notice that the stale entry for A, with $g = 4$ and $f = 5$, never pops in this run. It is still in the heap when the search returns.

</details>

### Q2 · Calculation: is this heuristic admissible?

**Question.** On the lab graph, the true remaining costs are $h^*(S) = 3$, $h^*(B) = 2$, $h^*(A) = 1$, $h^*(G) = 0$. Is the heuristic $h(B) = 2$, $h(A) = 1$ admissible? Is it consistent? What about $h(B) = 3$?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Admissibility asks whether $h(n) \leq h^*(n)$ for every node. Check each: $h(S) = 0 \leq 3$, $h(B) = 2 \leq 2$, $h(A) = 1 \leq 1$, $h(G) = 0 \leq 0$. All hold, so the heuristic is admissible. Consistency asks whether $h(n) \leq c(n, n') + h(n')$ for every edge: S to B gives $0 \leq 1 + 2 = 3$; S to A gives $0 \leq 4 + 1 = 5$; B to A gives $2 \leq 1 + 1 = 2$, exactly equal; A to G gives $1 \leq 1 + 0 = 1$, exactly equal. All hold, so the heuristic is consistent too.

Now $h(B) = 3$: admissibility fails at B, because $3 > h^*(B) = 2$. The heuristic overestimates by 1. It is also inconsistent at the edge B to A, because $3 > 1 + 1 = 2$.

**Answer.** The given heuristic is admissible and consistent. With $h(B) = 3$ it is neither: it overestimates the true remaining cost 2, and it violates consistency on the edge from B to A.

**What this teaches.** Admissibility and consistency are checkable properties, not vibes. Compute the true remaining costs on a small graph, compare them node by node, and check every edge. On a large graph you cannot compute $h^*$ — that is the whole reason you need a heuristic — so prove the bound from structure instead, as Section 8 explains.

</details>

### Q3 · Coding: test the failure exits

**Question.** Add tests for an overestimating heuristic returning a suboptimal path, a negative edge raising an error, and an unreachable goal returning `None`.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The trick to testing "this answer is wrong" is to know the right answer in advance. On the lab graph the optimum is 3, so a run that returns 5 is provably suboptimal — no judgment call needed. The negative-edge test uses a try/except block that fails if nothing raises, and the unreachable test asserts `None` rather than an exception, because `None` is the contract.

```python
graph = {"S": [("A", 4), ("B", 1)], "B": [("A", 1)], "A": [("G", 1)]}
assert astar(graph, "S", "G", {"B": 10, "A": 1}) == (5, ("S", "A", "G"))
try:
    astar({"S": [("G", -1)]}, "S", "G", {})
except ValueError as exc:
    assert "invalid edge" in str(exc)
else:
    raise AssertionError("expected invalid edge")
assert astar({}, "S", "G", {}) is None
```

Trace the first assertion: S pops, pushes A with $f = 5$ and B with $f = 11$. A pops with $f = 5$, pushes G with $f = 5$. G pops and returns cost 5. B is never expanded. The test pins the wrong answer so that a future change to the heuristic handling cannot silently change it.

**What this teaches.** Negative tests are as important as positive ones, and the overestimate test is the most important negative test in this chapter: it proves the code reports what the heuristic implies rather than what you wish were true. Notice the `else` clause on the `try`: without it, a test that never raises would pass silently. The `else` turns "nothing happened" into a failure, which is exactly what a negative test must do.

</details>

### Q4 · Intermediate: plan an agent's tool calls with A*

**Question.** An agent must complete three subgoals — look up an order, check its stock, and notify the customer — using tool calls that each cost a known number of tokens. Design an A* search over tool-call states, propose a heuristic, and say when it is admissible and what breaks it.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference design.** Let a state be the set of subgoals completed so far plus the last tool result. Start with no subgoals done; the goal is all three done. An edge is one tool call, with cost equal to its token price. A natural heuristic is the number of remaining subgoals multiplied by the cheapest single tool cost: $h(n) = r(n) \cdot c_{\min}$, where $r(n)$ is the number of subgoals still undone at state $n$ and $c_{\min}$ is the cheapest tool cost in the whole toolbox.

This heuristic is admissible when every subgoal needs at least one tool call and every tool call costs at least $c_{\min}$: finishing $r$ subgoals needs at least $r$ calls, each costing at least $c_{\min}$, so the true remaining cost is at least $r \cdot c_{\min}$.

What breaks it: a tool call that completes two subgoals at once makes the "one call per subgoal" assumption false, and the heuristic overestimates. A tool whose cost depends on its arguments breaks the cost floor if $c_{\min}$ was measured on a small case. A stochastic tool that sometimes fails breaks the model entirely: edge costs become expectations, and A* optimality does not apply. In that case the search still returns a plan, but the plan is a guess about averages, not a proven optimum.

**What this teaches.** Designing a heuristic is designing a lower bound, and a lower bound is only as good as its assumptions. Write the assumptions down — one call per subgoal, a known cost floor, deterministic tools — and check each one against the real system before trusting the plan.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that A* with a heuristic actually beats Dijkstra on your graphs?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze a graph suite that covers the cases in this chapter: the lab graph, the decoy graph, the 4 by 4 grid with Manhattan distance, an unreachable goal, and a graph with an overestimating heuristic. For each graph, record the exact edge list, the heuristic table, and the start and goal.

Run A* with the admissible heuristic and Dijkstra with $h = 0$ on the same graphs, and report heap pops, heap peak size, returned cost, and the optimality gap against the Dijkstra cost, which is the ground-truth optimum.

The measured numbers from this chapter are the baseline: on the decoy graph A* pops 3 nodes against Dijkstra's 4, both returning cost 2; on the lab graph both pop 4, both returning cost 3; on the 4 by 4 grid both pop 16, both returning cost 6. A claim that "the heuristic helps" must beat that baseline on a graph where it actually separates good nodes from bad ones, and a claim that "the heuristic is admissible" must survive the overestimate test: with $h(B) = 10$ the search returns cost 5 against the optimum 3, a gap of 2.

**Limits.** Fixed small graphs establish mechanism behavior, not production performance. A heuristic that wins on four nodes can lose on four million, and a grid with uniform costs hides the tie-breaking behavior that dominates real routing. Production requires timing on realistic graphs, memory measurement under heap pressure, and an online check that the heuristic's admissibility assumption still holds as the graph changes. State these limits in the report, alongside the results.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

A* ranks nodes by $f = g + h$, the cost already paid plus a guess of the cost remaining, and always expands the smallest $f$ first. The guess must never overestimate — that is admissibility — and when it holds, the first goal popped is the cheapest path, by the proof in Section 8.

A node can be pushed twice, and the cheaper push is what finds the optimum; stale heap entries are skipped, not expanded. An overestimating heuristic returns a confident wrong answer, as $h(B) = 10$ shows by returning cost 5 instead of 3, and an overestimate does not always break optimality, which is what makes it dangerous.

A heuristic saves work only when it separates good nodes from bad ones: it saves one pop on the decoy graph and zero pops on the lab graph and the grid. And the loop is deterministic and exactly testable — the same graph and heuristic always give the same answer, which is what makes the guarantees in this chapter worth having.

**Self-check.** Can you explain the inputs, the state, the outputs, and the termination conditions without naming a framework? Can you trace the four pops of the lab graph by hand, and say why the stale entry for A never pops? Can you write a new assertion, add it to the tests, and show it failing on an implementation that returns the goal on push instead of on pop?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 77-a-star --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into consistency, reopening, and layered experiments. Lesson 78 turns from exact search to sampling: Monte Carlo tree search, where the tree is too big to explore exactly and the search must learn which branch to trust from experience.
