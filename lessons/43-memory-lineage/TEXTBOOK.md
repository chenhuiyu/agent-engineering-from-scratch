# Memory lineage: deleting a memory means deleting everything it became

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Core · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lesson 25, especially memory versioning (Lesson 25); Lesson 10, memory

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have a working impact-set computation and a concrete sense of what a deletion leaves behind. Second pass: Sections 5–9, then run the research experiment in the deep dive and change one variable at a time.

The mathematics in Sections 6 and 8 is the reason the code in Section 4 looks the way it does. Read them in that order and the breadth-first search will feel earned rather than incidental.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A question that needs a graph](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the search](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: why transitive, not direct-only?](#chapter-section-6)
- [7. From code to reachability](#chapter-section-7)
- [8. The mathematics of the search](#chapter-section-8)
- [9. The cost of deleting, regenerating, and remembering](#chapter-section-9)
- [10. Four ways to delete, and what each one misses](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A question that needs a graph

A summary is built from messages A and B. If A is deleted, which must go: the old summary, message B, or both?

![Three-panel example: Delete one source — Delete message A — Follow its outgoing dependency edges / Shared derivative — Old summary used A and B — It is affected and cannot stay as is / Independent source — Keep original message B — Rebuild from B if a summary is needed](../../docs/diagrams/textbook/43-mobile-example.svg)
**Figure 43.1.** Rebuild from B if a summary is needed.

Imagine you run a personal assistant that remembers things for its user. One day the user says: "Delete everything I told you about my trip to Lisbon." That sounds like one deletion. The assistant finds the raw message — "I went to Lisbon in March" — and deletes that row from the message store. Done, it reports. The user is satisfied, and the deletion is not done at all.

Because the message did not stay a message. The assistant had already extracted a fact from it — "user visited Lisbon" — and stored that fact in a fact table. It had folded the fact into a summary — "travel: Lisbon, March" — and stored the summary. It had embedded the fact into a vector and put it in a retrieval index.

And it had baked the summary into a cached prompt, so that the next conversation would start with the Lisbon trip already in context. The raw message is gone. The fact, the summary, the vector, and the cache are all still there, and the next time the user asks "where did I travel this year", the assistant will answer "Lisbon" — from a memory the user asked to delete.

Deleting one row cannot guarantee removal from derived artifacts. A memory is not a row; it is a family of artifacts, each derived from the one before it, and a deletion that stops at the source leaves the whole family alive. The only deletion that works is one that follows the derivation: from the deleted source, to everything derived from it, to everything derived from that, until there is nothing left to follow.

> **Key idea.** Deletion is a graph problem, not a row problem. A source is deleted only when every artifact reachable from it is invalidated or regenerated. If you remember one sentence from this chapter, remember that one.

That is the whole idea. The rest of this chapter is the engineering that makes it computable: how the derivation is represented, how the impact set is found, why direct dependents are not enough, and what has to happen after the invalidation — regeneration, tombstones, and the separate obligations of physical erasure.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any code, there are five ideas. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and every later chapter about memory will feel mysterious.

### lineage

Lineage is the record of where each artifact came from: which sources it was derived from, through which steps. In this chapter lineage is a set of directed edges, each edge $(s, d)$ saying "artifact $d$ was derived from source $s$", where $s$ is the source and $d$ is the dependent.

### derivation graph

A derivation graph is the directed graph formed by all the lineage edges: nodes are sources and artifacts, and an edge points from a source to its dependent. In symbols, the graph is $G = (V, E)$, where $V$ is the set of nodes and $E$ is the set of edges. The graph is the map; the deletion is a walk on it.

### impact set

The impact set of a deletion is the set of all nodes reachable from the deleted targets by following edges forward: the targets themselves, their direct dependents, the dependents of those dependents, and so on until no new node appears. In symbols, it is the transitive closure of the targets under the edge relation. If a node is in the impact set, it was derived — directly or indirectly — from something deleted, and it must be invalidated or regenerated.

### tombstone

A tombstone is a marker left behind saying "this source was deleted, and anything derived from it is stale". A tombstone does not hold the deleted data; it holds the fact of the deletion. It exists so that a stale replica — a cached copy, a backup restored later, a replica that missed the deletion — cannot resurrect the data by presenting it as if it were still live.

### regeneration

Regeneration is rebuilding a derived artifact from the sources that remain, instead of deleting the artifact outright. A shared summary built from two sources, one deleted and one retained, does not have to die: it can be rebuilt from the retained source alone, and issued as a new revision. Regeneration is the alternative to deletion for artifacts that are still useful without the deleted input.

Notice what is missing from these definitions. There is no mention of a particular database, no mention of a legal framework, and no mention of how long a backup lives. That is deliberate. This chapter computes an impact set, not physical deletion and not legal compliance. The impact set tells you what is affected; what you do with each affected node — delete it, regenerate it, tombstone it, expire it from a backup — is a policy decision that lives in a different component, and Section 9 says exactly which decisions those are.

One more distinction, because it prevents a common confusion later: **logical invalidation** is the decision that an artifact must no longer be served, and it must happen before the next retrieval. **Physical erasure** is the removal of the bytes from every store, including backups, and it may happen asynchronously. The two are separate obligations with separate deadlines, and confusing them is how deletions fail silently.

![Iceberg: the deleted message above the water, its derivatives below](../../docs/diagrams/textbook/43-iceberg.svg)

**Figure 43.2.** Deleting the message removes only the tip: the fact, summary, vector, and cache derived from it remain underwater.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us watch a single deletion go through the computation. A memory system has two source messages, `m1` and `m2`, and five derived artifacts. The lineage edges are:

- `m1 → f1` — message 1 yields fact 1
- `m1 → s1` — message 1 yields summary 1
- `f1 → v1` — fact 1 yields vector 1
- `s1 → cache` — summary 1 yields the cached prompt
- `v1 → cache` — vector 1 also feeds the cached prompt
- `m2 → s2` — message 2 yields summary 2

Here each edge reads as "the right-hand node was derived from the left-hand node". The graph has $7$ nodes and $6$ edges, and the cache has two parents: it depends on both the summary and the vector.

Now delete `m1`. Walk through the search slowly, because every later section refers back to this run.

The search starts with the target itself: the impact set is $\{m1\}$, and the queue holds `m1`. The search takes `m1` from the queue and looks at its children — the nodes derived directly from it — which are `f1` and `s1`. Neither is in the set yet, so both are added: the set is $\{m1, f1, s1\}$ and the queue holds `f1` and `s1`.

Next the search takes `f1`. Its child is `v1`, which is new, so the set becomes $\{m1, f1, s1, v1\}$ and the queue holds `s1` and `v1`. Then it takes `s1`. Its child is `cache`, which is new, so the set becomes $\{m1, f1, s1, v1, cache\}$ and the queue holds `v1` and `cache`.

Then it takes `v1`. Its child is `cache` again — but `cache` is already in the set, so nothing is added. Then it takes `cache`, which has no children. The queue is empty, and the search stops.

The impact set for deleting `m1` is $\{m1, f1, s1, v1, cache\}$ — five nodes out of seven. Message `m2` and summary `s2` survive, because nothing derived from `m1` touches them. The code was run on this graph, and it returns exactly this set.

| Layer | Nodes reached | How they got there |
|---|---|---|
| 0 | m1 | The deletion target itself |
| 1 | f1, s1 | Direct children of m1 |
| 2 | v1, cache | v1 from f1; cache from s1 |
| — | cache again | From v1, already seen — not added twice |

Three things in this table deserve attention.

First, **the cache is reached twice and counted once**. It is a child of both `s1` and `v1`, and the search visits it through `s1` first and through `v1` second. The second visit finds it already in the set and adds nothing. That is the whole reason the search keeps a `seen` set: without it, a shared dependent would be processed twice, and in a graph with cycles the search would never stop at all.

Second, **the layers are not the same as the number of visits**. The search visits five nodes and examines six edges — one per edge in the reachable subgraph, counting the duplicate edge into the cache. Layer 2 contains two nodes, but `cache` is discovered from `s1` while `v1` is still waiting in the queue, so the discovery order is breadth-first: all of layer 1 is discovered before any of layer 2.

That ordering is a property of the queue, not of the graph, and Section 8 uses it to prove the running time.

Third, notice what does not happen. The search never looks at `m2` or `s2`. It never asks whether the cache is still useful, or whether the summary could be rebuilt. **The impact set is a reachability computation, not a policy decision.**

Now consider the other deletions on the same graph, all computed by running the code:

- Delete `m2`: the impact set is $\{m2, s2\}$ — two nodes. The rest of the graph is untouched.
- Delete `f1`: the impact set is $\{f1, v1, cache\}$ — three nodes. The summary `s1` survives, but the cache does not, because the cache also depends on the vector.
- Delete `s1`: the impact set is $\{s1, cache\}$ — two nodes. The vector `v1` survives, but the cache does not.
- Delete `cache`: the impact set is $\{cache\}$ — one node. Nothing is derived from the cache, so nothing else is affected.
- Delete `m1` and `m2` together: the impact set is all seven nodes, $\{m1, f1, s1, v1, cache, m2, s2\}$.


![Impact graph: deleting m1 loses five nodes, m2 and s2 survive](../../docs/diagrams/textbook/43-impact-graph.svg)

**Figure 43.3.** The impact set of deleting m1 is five nodes (green rings); m2 and s2 are unrelated and survive (gray).

<a name="chapter-section-4"></a>

## 4. Building the search

Here is the complete computation. It is thirteen lines long, and you should read every one of them, because there is nothing else hiding behind it — no database, no framework, no hidden state.

```python
def affected(edges, targets):
    from collections import defaultdict, deque
    children = defaultdict(set)
    for source, dependent in edges:
        children[source].add(dependent)
    seen = set(targets)
    pending = deque(seen)
    while pending:
        node = pending.popleft()
        for child in children[node]:
            if child not in seen:
                seen.add(child)
                pending.append(child)
    return seen
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

`children = defaultdict(set)` creates the adjacency map: for each node, the set of nodes derived directly from it. It is a `defaultdict`, so looking up a node with no children returns an empty set instead of raising an error.

`for source, dependent in edges: children[source].add(dependent)` builds the map from the edge list. Each edge contributes one entry: the dependent is added to the source's child set. Two properties of this construction deserve attention. First, the children are stored as a **set**, so a duplicate edge — the same pair appearing twice in the list — adds nothing the second time.

The lab tests exactly this: the edge list contains `("a","b")` twice, and the result is still `{"a","b"}`. Second, the map is built once, before the search starts, so the search never scans the whole edge list. Building the map costs one pass over the edges; the search then costs one lookup per node visited. That separation is what makes the running time linear, and Section 8 proves it.

`seen = set(targets)` creates the impact set, seeded with the deletion targets themselves. The targets are in the impact set by definition: deleting a source affects the source. Starting with the targets in `seen` also has a mechanical purpose — it is what stops the search from re-adding a target if some other node points back to it, which is exactly what happens in a cycle.

`pending = deque(seen)` creates the queue, seeded with the same targets. The queue holds the nodes whose children have not been examined yet. It is a `deque`, a double-ended queue, because the search takes from the left with `popleft()` and adds to the right with `append()` — first in, first out. That ordering is what makes the search breadth-first: nodes are processed in the order they were discovered, layer by layer, exactly as the table in Section 3 showed.

`while pending:` runs until the queue is empty. The loop ends when every discovered node has had its children examined, which is when there is nothing left to discover. There is no step budget and no depth limit: the loop terminates because each iteration either removes a node from the queue or adds only nodes that were never seen before, and there are finitely many nodes. Termination is a structural fact about the `seen` set, not a guess about the graph.

`node = pending.popleft()` takes the next node from the front of the queue. `for child in children[node]:` iterates over its direct dependents — the nodes one edge away. `if child not in seen:` is the guard that does all the work: a child that is already in the set is skipped, so each node is added to the queue at most once, and a cycle can never make the search loop forever. `seen.add(child)` records the child as affected, and `pending.append(child)` schedules its children for examination.

`return seen` returns the impact set: the targets plus everything reachable from them. The function returns a set, not a list, because the impact set is a set — order does not matter, duplicates do not exist, and membership is the question the caller will ask next: "is this artifact in the impact set?"

### Trying it with the lab cases

Run the lab cases from [test_lab.py](test_lab.py) through the function and check that the answers match the hand computation in Section 3:

```python
edges = [("m1","f1"),("m1","s1"),("f1","v1"),("s1","cache"),("v1","cache"),("m2","s2")]
assert affected(edges, ["m1"]) == {"m1","f1","s1","v1","cache"}
assert affected(edges, ["m1","m2"]) == {"m1","f1","s1","v1","cache","m2","s2"}
assert affected([("a","b"),("b","a"),("a","b")], ["a"]) == {"a","b"}
assert affected([], ["missing"]) == {"missing"}
assert affected([], []) == set()
```

Trace the cycle case by hand: the edges are `a → b`, `b → a`, and `a → b` again. The map is `children[a] = {b}` and `children[b] = {a}` — the duplicate edge adds nothing, because the children are sets. The search starts with `seen = {"a"}` and the queue holding `a`.

It takes `a`, finds child `b`, which is new, so the set becomes `{"a","b"}` and the queue holds `b`. It takes `b`, finds child `a`, which is already in the set, so nothing is added. The queue is empty, and the search returns `{"a","b"}`.

The missing-target case is worth a second look: `affected([], ["missing"])` returns `{"missing"}`. The target is in the impact set even though it appears in no edge and has no children. That is the correct answer, not a bug: the target was deleted, so it is affected, whether or not anything was derived from it. And the empty case returns the empty set: deleting nothing affects nothing.



### What this code is not

This is not a deletion system. It does not delete anything, from any store. It computes which nodes are affected, and returns that set. Deleting the rows, invalidating the cache, expiring the backups, and writing the tombstone are separate operations, performed by separate components, after this function returns. A function that computed the impact set and deleted things at the same time would be two responsibilities in one place, and the deletion half would be untestable without a database.

This is not a lineage tracker either. It does not record edges, version artifacts, or notice when a new derivation happens. It assumes the edge list is given, complete, and current. If the lineage is incomplete — if some derivation was never recorded — then the impact set is incomplete too, and the deletion will miss the unrecorded dependent. The correctness of the impact set is exactly the correctness of the lineage, and no search algorithm can recover an edge that was never written down.


<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A search that only works when the graph is clean is a demo. The interesting part of the design is the failure modes, because a production lineage graph has cycles, duplicates, missing nodes, and shared dependents — and a deletion that mishandles any of them leaves data behind. There are four failure modes in this chapter, and one silent danger outside the code.

**Cycles.** A derivation graph can contain a cycle: `a` derives `b`, and `b` derives `a`. That sounds impossible — how can each be derived from the other? — but it happens whenever lineage is recorded at the wrong granularity: two summaries built from each other in successive passes, or a cache that feeds a re-indexing job that feeds the cache.

The lab tests the cycle, and the code was run on it: `affected([("a","b"),("b","a"),("a","b")], ["a"])` returns `{"a","b"}` and terminates. The `seen` guard is what terminates it. Without the guard, the search would bounce between `a` and `b` forever, adding each to the queue again on every visit. With the guard, each node is queued at most once, and the search ends. The guard is not an optimization. It is the termination condition.

**Duplicate edges.** The same derivation can be recorded twice: two pipelines that both log the edge `a → b`, or a retry that re-records an edge it already recorded. The children are stored as sets, so the duplicate adds nothing, and the search examines the edge once. The lab tests this too — the edge `("a","b")` appears twice in the input — and the result is unchanged.

**Missing targets and empty graphs.** A deletion target may appear in no edge at all: a source that was never used to derive anything, or a target named by an identifier the lineage store has never seen. The function returns the target itself in the impact set, because the target was deleted whether or not anything depended on it. And deleting nothing from an empty graph returns the empty set.

**Direct-only invalidation.** The most expensive failure is not a crash but an under-deletion: invalidating only the direct dependents of a target and stopping there. On the lab graph, deleting `m1` with direct-only invalidation gives $\{m1, f1, s1\}$ — three nodes — and misses `v1` and `cache`, which are two of the five nodes in the true impact set.

That is $40\%$ of the impact set left serving: the vector still answers retrieval queries, and the cache still starts conversations with the deleted fact in context. The code was run on both versions, and the difference is exactly the two nodes the direct-only version never reaches. Direct-only invalidation is not a cheaper approximation of the right answer; it is a different answer, and the difference is the data that survives a deletion the user asked for.

> **Common mistake.** Treating the impact set as the list of things to delete, and deleting all of them. Some affected artifacts should be regenerated, not deleted: a shared summary built from a deleted source and a retained source can be rebuilt from the retained source alone. Deleting it destroys work the user still wants, and the correct action is regeneration with a new revision — which is Section 9's subject, not this section's.

**The silent danger: incomplete lineage.** Nothing in this function checks whether the edge list is complete. If a derivation was never recorded — a manual copy, a cache populated by a script nobody logged, an embedding generated by a job that does not write lineage — then the dependent is invisible to the search, and the deletion will miss it.

The impact set is only as complete as the lineage, and lineage completeness is a property of the system that records edges, not of the function that follows them. A deletion system that does not audit its lineage coverage is a system that reports success it has not earned. The audit — comparing what the lineage says against what the stores actually hold — is the production obligation, and no search algorithm can substitute for it.

<a name="chapter-section-6"></a>

## 6. The hard question: why transitive, not direct-only?

So far we have used the transitive closure. Now let us ask why it has to be transitive, because the answer is where the deletion argument lives — and it is also where well-meaning engineers most often weaken the design.

The tempting alternative is direct-only invalidation: delete the target, invalidate its immediate dependents, and stop. It is cheaper, it is simpler to explain, and it looks sufficient — because the direct dependents are the ones that visibly used the deleted source. The problem is what "visibly used" leaves out. A dependent of a dependent did not use the deleted source directly, but it used something that used the deleted source, and the deleted content is inside it all the same.

The vector `v1` was built from the fact `f1`, and the fact was built from the message `m1`. The message's words are not in the vector as words — they are in it as numbers — but the numbers were computed from those words, and a retrieval query can still surface them.

Transitivity is not a choice about how thorough to be. It is the definition of what "derived from" means: derivation composes, so if `v1` derives from `f1` and `f1` derives from `m1`, then `v1` derives from `m1`.

The numbers make the failure concrete. On the lab graph, direct-only invalidation of `m1` reaches $3$ nodes and misses $2$ — `v1` and `cache` — which is $40\%$ of the $5$-node impact set. And the miss is not evenly spread: the two missed nodes are exactly the ones a user would meet.

The vector answers retrieval queries, and the cache starts the next conversation. The three nodes direct-only does invalidate — the message, the fact, the summary — are the ones the user never sees directly. Direct-only invalidation deletes the evidence and keeps the exposure: the stores the user can inspect are clean, and the stores that answer the user's questions still hold the deleted memory.

> **Key idea.** Derivation composes, so deletion must compose too. A dependent of a dependent is still a dependent, and stopping after one hop is not a cheaper deletion — it is a deletion that leaves the most user-visible artifacts behind. No depth limit fixes this, because the depth limit is a guess about how far derivation goes, and derivation goes as far as the graph goes.

There is a second reason, and it is about the cache. The cache in the lab graph has two parents, `s1` and `v1`, and deleting `m1` reaches it through both. Shared dependents are the normal case in a real system, not the exception: a cached prompt is built from a summary and an index, a summary is built from many facts, and an answer is built from a summary and a cache.

Every shared dependent is a second path to the same stale data, and only a search that follows all paths can close them all.

A production system still needs to handle the legitimate concern that motivates the direct-only shortcut: a transitive deletion can be large, and invalidating a large family is expensive and disruptive. The correct place to handle that is *after* the impact set is computed, in a classification step: for each affected node, decide whether to delete it, regenerate it from retained sources, or tombstone it and expire it later.

<a name="chapter-section-7"></a>

## 7. From code to reachability

Up to now we have talked about the search as code. It is useful to step back and describe it as reachability, because reachability makes the guarantees explicit — and explicit guarantees can be tested.

Think of the derivation graph as a map, and the deletion as a flood: starting from the targets, the flood follows every edge forward, and the impact set is everything the flood reaches. That is the definition of reachability in a directed graph, and the breadth-first search in Section 4 is one way to compute it.

A depth-first search would compute the same set — reachability does not depend on the order of visitation — but the breadth-first order has two properties worth keeping. First, it discovers nodes layer by layer, so the distance from a target to any affected node is the length of the shortest derivation path, which is the number the audit log wants.

Second, the queue is bounded by the number of nodes, so the memory used by the search is proportional to the size of the impact set, never to the size of the whole graph.

The reverse direction is a different question, and it is worth naming so the two are not confused. The impact set answers "what was derived from this target" — forward reachability. The reverse question is "what was this artifact derived from" — backward reachability, following edges in reverse, from a node to its ancestors. The two need different maps: forward reachability uses the children map this chapter builds, and backward reachability uses a parents map, built the same way with the edges reversed.

![River delta: flood spreads from one source, one dry island never derived from it](../../docs/diagrams/textbook/43-river-delta.svg)

**Figure 43.4.** The flood spreads from one source through every channel to the sea; the dry island was never derived from the source.

Now the guarantee, stated without code: **the impact set is exactly the set of nodes reachable from the targets by following edges forward, and the search returns that set and nothing else.** Two directions, both provable from the code. Soundness: every node the search returns was reached by following edges from a target, so everything returned is genuinely affected.

Completeness: every reachable node is eventually taken from the queue and its children examined, so everything genuinely affected is returned. The proof of completeness is the `seen` set again: a node is added to the queue exactly when it is first discovered, and it is processed exactly once, so no reachable node is ever skipped — and no node is ever processed twice, so no cycle can hide a reachable node behind an already-visited one.

The graph need not be a DAG. The lab graph is acyclic, but the search makes no such assumption: cycles, self-loops, and duplicate edges are all handled by the same guard, and the cycle test proves it. A self-loop — an edge from a node to itself — is the smallest case: the search takes the node, finds itself as a child, finds itself already in `seen`, and moves on.


<a name="chapter-section-8"></a>

## 8. The mathematics of the search

Everything so far has been about one graph. Now step back and count, because the counting argument shows that the search's cost is fully determined by the size of what it visits — and that is what makes it safe to run on every deletion.

Fix the inputs. Let $V$ be the set of nodes in the graph, with $|V|$ counting them, and let $E$ be the set of edges, with $|E|$ counting them. Here $|V|$ is the number of sources and artifacts, and $|E|$ is the number of derivation edges. The search builds the children map in one pass over the edges, which costs $O(|E|)$ operations — one set insertion per edge.

Then it processes each node at most once, because the `seen` guard admits each node to the queue at most once, and for each node processed it examines each of its outgoing edges exactly once. The total work is therefore:

$$T = O(|V| + |E|)$$

Here $T$ is the running time of the whole computation, $|V|$ is the number of nodes, and $|E|$ is the number of edges. The bound is linear in the size of the graph: doubling the graph doubles the work, and nothing in the search multiplies the two. The proof is the `seen` set again — it is the reason each node is processed once and each edge is examined once, and without it the bound would not hold: a search without the guard can revisit a node once per incoming edge, and in a graph with cycles it can revisit forever.


Now check it at scale, because a bound is only useful if the constant matters. The code was run on two generated graphs. The first is a chain of $10{,}000$ nodes, where each node derives the next: deleting the head reaches all $10{,}000$ nodes, and the search took $71.5$ milliseconds.

Here $71.5$ milliseconds is the measured wall time for the whole call, including building the children map from $9{,}999$ edges. The second is a fan-out graph: one source with $5{,}000$ leaf children, plus one shared dependent, for $5{,}002$ nodes reached, and the search took $16.9$ milliseconds.

Compare that with the naive alternative: scanning the whole edge list once per node discovered, to find that node's children. That costs $O(|V| \cdot |E|)$ — for the chain, $10{,}000 \times 9{,}999$, or about $10^8$ edge checks instead of $10^4$. The children map is not a convenience. It is what keeps the search linear, and linearity is what keeps the search in the deletion path instead of in a nightly batch job that runs after the user has already been served stale data.


<a name="chapter-section-9"></a>

## 9. The cost of deleting, regenerating, and remembering

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what happens after the impact set is computed, because the impact set is a list of affected nodes, and each one needs a decision.

The decisions split into three kinds, and the lab graph already contains an example of each. The fact `f1` and the vector `v1` are derived from `m1` alone: once `m1` is deleted, they have no remaining source, so they are deleted outright. The cached prompt is derived from `m1` through two paths, and it also has no remaining source, so it is invalidated — and because a cache is a copy, invalidating it means it must not be served again, not merely marked.

The interesting case is the shared summary from the deep dive: a summary built from `m1` and `m2` together, where `m1` is deleted and `m2` remains. That summary is in the impact set — it was derived from a deleted source — but it does not have to die. It can be **regenerated** from `m2` alone, and issued as a new revision, so the user keeps a summary that is accurate without the deleted input.

Regeneration has a rule, and the rule is exact: a derived artifact can be regenerated only from sources that are not in the impact set, and the regenerated artifact must carry a new revision identifier, so that no stale copy of the old revision can be served as if it were the new one.

The old cache revision must not serve after the regeneration, and the new cache revision must be built from the regenerated summary, not from the old one. That is why the impact set alone is not enough — the impact set says what is affected, and the revision says which version of it is live.

The tombstone is the third decision, and it exists for the replicas. A tombstone is a small record — the identifier of the deleted source, the time of the deletion, and nothing else — that is written to every store that held the source or its derivatives. Its job is to answer one question from any replica that missed the deletion: "is this data still live?"

A cache that was populated before the deletion, a backup restored after it, or a replica that was offline when it happened will all present stale data as if it were current, and the tombstone is the check that stops them. Physical erasure and backup expiry are separate obligations: erasing the live rows does not erase the backup, and the backup must expire on its own schedule, with the tombstone preventing the restored data from being served in the meantime.


<a name="chapter-section-10"></a>

## 10. Four ways to delete, and what each one misses

Four approaches sit on the same spectrum, and choosing between them is easier once you have seen the impact set computed. They differ in one thing: how far the deletion follows the derivation.

**Delete the row only.** Find the source row and delete it, and stop. It is cheap, it is simple, and it is the approach the story in Section 1 used — and the story showed why it fails. The fact, the summary, the vector, and the cache all survive, and the assistant answers from a memory the user asked to delete. Deleting the row only is not a deletion. It is a deletion of the evidence that a deletion was requested.

**Direct-only invalidation.** Delete the target and invalidate its immediate dependents, and stop. It is better than deleting the row only, and Section 6 measured exactly how much better: on the lab graph it reaches $3$ of $5$ nodes and misses the vector and the cache — the two artifacts a user would actually meet. Direct-only invalidation deletes the evidence and keeps the exposure, and the gap between the two is the data that survives.

**Transitive invalidation.** Compute the impact set and invalidate all of it, following every edge to the end. It is the approach this chapter builds. Its weakness is that it is only as good as its lineage: an unrecorded derivation is invisible to the search, and the impact set will miss it.

Its other weakness is that it treats every affected node the same, and some affected nodes should be regenerated rather than deleted — which is a policy decision the search does not make. But given complete lineage, the impact set is exact, and the cost is linear in the size of what it visits: $71.5$ milliseconds for ten thousand nodes, measured.

**Transitive invalidation with regeneration and tombstones.** Compute the impact set, classify each node — delete it, regenerate it from retained sources with a new revision, or tombstone it — and write tombstones to every store so stale replicas cannot resurrect the data. It is the production version, and it is the only one of the four that a user request for deletion can honestly be answered with.

Its weakness is cost and complexity: classification needs to know, for each artifact, which sources it can be rebuilt from, and tombstones need to be written everywhere a replica could live. That is real engineering, and it is the subject of the deep dive's layered experiment.

The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Compute the full impact set first, then decide what to do with each node. Never let the cost of the decision shrink the search, because a search that stops early is a deletion that leaves data behind — and the data it leaves is the data the user meets.



<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that leaves data behind.

> **Misunderstanding 1 — "Deleting the source row deletes the memory."** No. The memory is a family of artifacts, and the row is only the oldest member of it. The fact, the summary, the vector, and the cache all survive a row deletion, and the assistant will keep answering from them. Deleting the row is the beginning of a deletion, not the deletion.

> **Misunderstanding 2 — "Direct dependents are enough; the rest is too far away to matter."** No. The rest is where the user-visible artifacts live: the vector answers retrieval queries and the cache starts conversations. On the lab graph, direct-only invalidation misses $40\%$ of the impact set, and the missed $40\%$ is the part the user meets. Distance in the graph is not distance from the user.

> **Misunderstanding 3 — "A cycle in the lineage graph will hang the deletion."** No. The `seen` set stops the search from revisiting a node, so a cycle terminates in exactly the same way an acyclic graph does. The lab's cycle test returns `{"a","b"}` and stops. A cycle is a shape the graph can take, not a failure mode — as long as the guard is there, and the guard is always there.

> **Misunderstanding 4 — "Everything in the impact set must be deleted."** No. Some affected artifacts should be regenerated from the sources that remain: a shared summary built from a deleted source and a retained source can be rebuilt from the retained source alone, with a new revision. Deleting it destroys work the user still wants. The impact set says what is affected; the decision for each node is delete, regenerate, or tombstone.

> **Misunderstanding 5 — "This search is the whole deletion story."** No. The search assumes complete lineage, and it does not delete anything, write tombstones, expire backups, or enforce a retention policy. Logical invalidation must happen before the next retrieval, physical erasure may happen asynchronously, and backup expiry is a separate obligation. A perfect impact set on incomplete lineage is still an incomplete deletion.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of tracing a search by hand before trusting it.

### Q1 · Beginner: trace one deletion by hand

**Question.** The edges are `[("m1","f1"),("m1","s1"),("f1","v1"),("s1","cache"),("v1","cache"),("m2","s2")]`. What is the impact set of deleting `m1`, layer by layer? Here each edge reads as "the right-hand node was derived from the left-hand node".

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Start with the target: the set is $\{m1\}$ and the queue holds `m1`. Take `m1`: its children are `f1` and `s1`, both new, so the set becomes $\{m1, f1, s1\}$. Take `f1`: its child is `v1`, new, so the set becomes $\{m1, f1, s1, v1\}$. Take `s1`: its child is `cache`, new, so the set becomes $\{m1, f1, s1, v1, cache\}$.

Take `v1`: its child is `cache`, already seen, so nothing is added. Take `cache`: it has no children. The queue is empty. Layer 0 is $\{m1\}$, layer 1 is $\{f1, s1\}$, and layer 2 is $\{v1, cache\}$.

**Answer.** $\{m1, f1, s1, v1, cache\}$ — five nodes.

**What this teaches.** The cache is discovered twice and counted once, and that is the whole reason the search keeps a `seen` set.

</details>

### Q2 · Calculation: direct-only versus transitive

**Question.** On the same graph, how many nodes does direct-only invalidation of `m1` reach, how many does the transitive search reach, and how many nodes — and what fraction of the impact set — does direct-only miss? The impact set has $5$ nodes.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Direct-only invalidation reaches the target and its immediate children: $\{m1, f1, s1\}$, which is $3$ nodes. The transitive search reaches $\{m1, f1, s1, v1, cache\}$, which is $5$ nodes. The difference is $\{v1, cache\}$, which is $2$ nodes, and $2 / 5 = 0.4$, or $40\%$ of the impact set. The two missed nodes are the vector, which answers retrieval queries, and the cache, which starts the next conversation.

**Answer.** Direct-only reaches $3$ nodes; transitive reaches $5$; direct-only misses $2$ nodes, $40\%$ of the impact set.

**What this teaches.** The gap between direct-only and transitive is not a rounding error; it is the user-visible part of the deletion.

</details>

### Q3 · Coding: implement and test the guard

**Question.** Implement `affected(edges, targets)` and add tests for one cycle and one shared dependent.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The reference implementation is in [solution.py](solution.py): build the children map as sets, seed `seen` and the queue with the targets, and process the queue until it is empty, adding a child only if it is not already in `seen`. The tests in [test_lab.py](test_lab.py) already cover the cycle and the shared dependent — the cache is reached through both `s1` and `v1` and counted once. Add one test of your own for a self-loop, an edge from a node to itself:

```python
def test_self_loop(self):
    self.assertEqual(affected([("a", "a")], ["a"]), {"a"})
```

Trace it: the search starts with `seen = {"a"}` and the queue holding `a`. It takes `a`, finds child `a`, which is already in the set, so nothing is added. The queue is empty, and the search returns `{"a"}`.

**What this teaches.** The `seen` guard is the termination condition, not an optimization. A test that only checks acyclic graphs cannot catch an implementation that forgets the guard — and the guard is the one line that separates a search from an infinite loop. Negative tests — tests that something *must* terminate — are how you prove the guard works.

</details>

### Q4 · Intermediate: regenerate or delete?

**Question.** A summary is built from `m1` and `m2` together. The user deletes `m1` and keeps `m2`. The summary is in the impact set. Should it be deleted or regenerated, and what must happen to the cache built from the old summary?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The summary should be regenerated, not deleted: it can be rebuilt from `m2` alone, which is not in the impact set, and the user still wants a summary of what remains. The regenerated summary must carry a new revision identifier, so that no stale copy of the old revision can be served as if it were the new one.

The cache built from the old summary is also in the impact set, and it must not serve the old revision after the regeneration: either it is invalidated outright, or it is rebuilt from the regenerated summary under the new revision. What must not happen is the old cache serving the old summary after the user deleted its source — that is the deletion failing through the revision it forgot to change.

**Answer.** Regenerate the summary from `m2` alone under a new revision, and invalidate or rebuild the cache so the old revision never serves again.

**What this teaches.** The impact set says what is affected, not what to do about it. Regeneration is the decision for artifacts that are still useful without the deleted input, and the revision is the mechanism that separates the old artifact from the new one.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that transitive invalidation actually helps, rather than merely invalidating more nodes?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Build a multi-parent lineage graph with cycles, duplicate edges, and stale replica events: sources, facts, summaries, vectors, and caches, with shared dependents and at least one cycle. Implement two deletion strategies against the same graph and the same deletion targets: direct-only invalidation, and transitive invalidation with regeneration classification and tombstones.

For each strategy, measure the number of nodes invalidated, the number of stale artifacts still served afterwards — where a stale artifact is one derived from a deleted source that a retrieval query can still reach — and the number of useful artifacts destroyed unnecessarily, where a useful artifact is one that could have been regenerated from retained sources.

The transitive strategy should show zero stale artifacts served and fewer useful artifacts destroyed than a delete-everything variant, because regeneration preserves what can be rebuilt. Then inject a stale replica event — a cache restored from a backup after the deletion — and repeat: only the tombstone variant should refuse to serve it.


**Limits.** This experiment establishes mechanism behavior on a synthetic graph, not production deletion. It has no real stores, no real backups, no concurrent writes during the deletion, and no lineage gaps — and lineage gaps are the failure the experiment cannot see, because the graph it builds is complete by construction.

A real system has derivations that were never recorded, and no search can find them. State these limits in the report, alongside the results, and do not present synthetic stale-artifact counts as evidence about a deployed system. The deep dive extends this design into tombstone ordering, deletion coverage by store, and the separation of immediate online exclusion from backup retention.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

Deletion is a graph problem, not a row problem: a memory is a family of artifacts, and a source is deleted only when every artifact reachable from it is invalidated or regenerated. The impact set is the transitive closure of the deletion targets under the derivation edges, and the breadth-first search computes it in $O(|V| + |E|)$ time — $71.5$ milliseconds for a $10{,}000$-node chain, measured — because the `seen` set admits each node to the queue at most once.

On the lab graph, deleting `m1` reaches five nodes out of seven, and direct-only invalidation would miss two of them, `v1` and `cache`, which is $40\%$ of the impact set and exactly the part the user meets. Cycles, duplicate edges, and self-loops all terminate through the same guard, and a missing target is still in its own impact set.

After the search, each affected node is classified — deleted, regenerated from retained sources under a new revision, or tombstoned — and logical invalidation must happen before the next retrieval while physical erasure and backup expiry remain separate obligations.

**Self-check.** Can you trace a deletion through the queue by hand and name the layer each node is discovered in? Can you explain why direct-only invalidation misses the cache on the lab graph, and why no depth limit fixes that? Can you write a new assertion, add it to the tests, and show it failing on an implementation without the `seen` guard?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 43-memory-lineage --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into transitive invalidation and regeneration, tombstone ordering, and a layered research experiment. Lesson 44 turns from what a deletion affects to what a sample can prove — the point where lineage meets measurement.
