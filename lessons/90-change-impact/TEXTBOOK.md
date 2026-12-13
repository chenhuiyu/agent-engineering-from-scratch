# Change one module, find everything it can break

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** L3 · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lessons 89, especially the import graph (Lesson 89)

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have computed a real impact set by hand and in code, and you will know exactly why the answer includes the changed module itself. Second pass: Sections 5–9, then work through the extension in [DEEP_DIVE.md](DEEP_DIVE.md) and change one variable at a time.

The mathematics in Sections 7 and 8 is the reason the code in Section 4 looks the way it does. Read them in that order and the reverse edges will feel earned rather than arbitrary.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A question that needs a backwards map](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the impact computation](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: when is the impact set too big to use?](#chapter-section-6)
- [7. From code to reachability](#chapter-section-7)
- [8. The mathematics of cycles and condensation](#chapter-section-8)
- [9. The cost of a large impact set](#chapter-section-9)
- [10. Direct dependents, transitive closure, coverage](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A question that needs a backwards map

The UI imports a service, and the service imports storage. Which owners may be affected by a storage change?

![Three-panel example: Read the import edges — UI → service → storage — Arrows point to dependencies. / Walk backwards from storage — Storage → service → UI — Both downstream owners may be affected. / Separate module — Formatter has no path — No path in this graph is not proof.](../../docs/diagrams/textbook/90-mobile-example.svg)
**Figure 90.1.** No path in this graph is not proof.

Imagine you change one function in the deepest module of a service — a small utility that formats dates, say. You run the tests for that module, they pass, and you ship. An hour later, the billing page breaks. Nobody changed the billing page. What happened is that the billing page imports a report module, the report module imports a pricing module, and the pricing module imports your date utility. Your change travelled up that chain, through three modules you never opened, and broke something you never tested.

This is the everyday version of a problem every coding agent faces. Lesson 89 gave you the forward map: for each file, the modules it imports. But the question a change asks is backwards: given the module that changed, which modules can it reach — not by importing them, but by being imported by them, transitively, through any number of steps?

The forward map answers "what does A need?" The change asks "who needs C?" Those are different questions, and answering the second one from the first requires turning every edge around.

The tool for that is the **reverse dependency graph**, and the operation on it is **reachability**: start from the changed modules, follow the reversed edges, and collect everything you can reach. The result is the **impact set** — the conservative list of modules that might be affected, and therefore the modules whose tests are worth running first.

> **Key idea.** Impact flows backwards along imports. If A imports B, then changing B may affect A — so the impact of changing B is everything that can reach B by following imports in reverse. If you remember one sentence from this chapter, remember that one.

The rest of this chapter is the engineering that makes that sentence precise: how to build the reversed edges, how the traversal terminates even when the imports form a cycle, what the answer does and does not promise, and how much of a test suite it can save you.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any code, there are five ideas. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and every later section will feel mysterious.

### dependency

A dependency is an import edge from one module to another: module $u$ depends on module $v$ when $u$ imports $v$. Here $u$ is the importer, $v$ is the imported module, and the edge is written $u \to v$, where the arrow reads as "imports". The dependencies of a module are the modules it names, and Lesson 89 is about extracting exactly those edges.

### reverse edge

A reverse edge is the same import edge read backwards: for every dependency $u \to v$, the reverse edge is $v \to u$, where $v$ is the changed module and $u$ is one of its direct dependents. Here "direct" means one step: $u$ imports $v$ itself, not through an intermediate module. The reverse graph has the same edges as the dependency graph, with every arrow flipped.

### impact set

The impact set of a changed set $S$ is the set of all modules that can reach some module of $S$ by following dependency edges forward — equivalently, all modules reachable from $S$ by following reverse edges. Here $S$ is the set of changed modules, and the impact set always includes $S$ itself: a changed module is affected by its own change. A module outside the impact set cannot be affected through any chain of imports in the modeled graph.

### transitive closure

The transitive closure of a set $S$ under reverse edges is everything reachable from $S$ in any number of steps: the direct dependents, the dependents of those dependents, and so on until nothing new appears. Here "transitive" means "through any number of intermediate modules", and the closure is the smallest set that contains $S$ and is closed under taking reverse neighbours. The impact set is the transitive closure of the changed set under reverse edges.

### strongly connected component

A strongly connected component, written SCC, is a maximal set of modules in which every module can reach every other module by following dependency edges. Here "maximal" means no module can be added without breaking that property, and a cycle such as $B \to C$ and $C \to B$ puts $B$ and $C$ in the same SCC. Modules in one SCC always share the same impact fate: changing one can affect all of them, so they are affected together or not at all.

Notice what is missing from these definitions. There is no mention of whether a change actually alters behavior, whether a test covers the affected code, or whether a module is even loaded at run time. That is deliberate. This chapter isolates one component — reachability over a modeled graph — and studies it until it is boring.

One more distinction, because it prevents a common confusion later: the impact set is a **candidate** set, not a verdict. It says "these modules might be affected", not "these modules are broken". A comment-only change affects nothing, but it still lands in the impact set, because the graph cannot see what the change means — only that it happened.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us compute an impact set by hand for a small graph, then check the answer against the code. The dependencies are:

```python
{"A": {"B"}, "B": {"C"}, "C": {"B"}, "D": set()}
```

Read it as edges: $A \to B$, $B \to C$, $C \to B$, and $D$ imports nothing. Here $D$ is the independent module: it neither imports nor is imported by anything in this graph. The change is $S = \{C\}$: module $C$ changed, and nothing else did.

![Four boxes A, B, C, D with forward edges and teal reverse arrows climbing from C up to B and A](../../docs/diagrams/textbook/90-reverse-arrows.svg)
**Figure 90.2.** Forward edges run A → B → C → B, with D alone. Changing C (shaded teal) sends reverse arrows up to B and then to A, so the impact set is {A, B, C}.

Walk through the traversal slowly, because every later section refers back to this example.

Start with the changed set itself: $I_0 = \{C\}$. Here $I_0$ is the impact set after zero steps, and it contains exactly the changed module. The changed module is always in its own impact set — that is part of the definition, and forgetting it is the single most common mistake in this chapter, showing up again in Exercise Q1.

Now take one reverse step. The reverse neighbours of $C$ are the modules that import $C$: looking at the edges, $B \to C$, so $B$ is a direct dependent of $C$. Nothing else imports $C$. So $I_1 = \{C, B\}$. Here $I_1$ is the impact set after one reverse step, and it has grown by one module.

Take another reverse step. The reverse neighbours of $B$ are the modules that import $B$: the edges show $A \to B$ and $C \to B$, so $A$ is new and $C$ is already in the set. So $I_2 = \{C, B, A\}$. Here $I_2$ is the impact set after two reverse steps, and it has grown by one more module.

Take a third reverse step. The reverse neighbours of $A$ are the modules that import $A$: none. The reverse neighbours of the modules already in the set add nothing new either — $B$'s importers are $A$ and $C$, both already present. So $I_3 = I_2$, and the traversal stops: nothing new appeared, so nothing more can appear. The answer is $\{A, B, C\}$.

| Step | Newly added | Impact set so far |
|---|---|---|
| 0 | $C$ (changed) | $\{C\}$ |
| 1 | $B$ (imports $C$) | $\{B, C\}$ |
| 2 | $A$ (imports $B$) | $\{A, B, C\}$ |
| 3 | nothing new | $\{A, B, C\}$ — stop |

Three things in this table deserve attention.

First, **the cycle does not loop forever**. $B$ and $C$ import each other, so the traversal visits $B$, then $C$, then $B$ again — but the second visit to $B$ adds nothing, because $B$ is already in the set. The `seen` set is what terminates the traversal, not the shape of the graph. Without it, a cycle would loop forever; with it, every module is processed at most once. Section 4 shows the two lines that do this.

Second, **$D$ never appears**. $D$ imports nothing and nothing imports $D$, so no reverse path from $C$ can reach it. That is the whole point of the computation: in a graph of four modules, only three need their tests run. The one that is spared is spared by proof, not by luck — under the modeled graph, no import chain connects $D$ to $C$.

Third, **$B$ and $C$ form an SCC**. They reach each other, so they are affected together: any change to either one reaches the other in a single step. That is why the impact set contains both of them whole, and why Section 8 treats an SCC as a single node when it condenses the graph.

Now run the same graph through the reference implementation and confirm the hand computation:

```python
impact({"A": {"B"}, "B": {"C"}, "C": {"B"}, "D": set()}, {"C"})
# {"A", "B", "C"}
```

The order of the names in the printed set will vary from run to run, because a set has no order. The membership is what matters: the same three modules, no more, no fewer. If your implementation in [exercise.py](exercise.py) returns exactly this set, it agrees with the hand computation. Run it with `python scripts/check.py 90-change-impact --exercise`.

<a name="chapter-section-4"></a>

## 4. Building the impact computation

Here is the complete teaching implementation. It is nine lines long, and you should read every one of them, because there is nothing else hiding behind it — no test runner, no file lookup, no hidden state.

```python
def impact(dependencies,changed):
    from collections import defaultdict,deque
    reverse=defaultdict(set)
    for module,imports in dependencies.items():
        for target in imports:reverse[target].add(module)
    seen=set(changed);todo=deque(seen)
    while todo:
        for parent in reverse[todo.popleft()]:
            if parent not in seen:seen.add(parent);todo.append(parent)
    return seen
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

`from collections import defaultdict,deque` brings in the two containers the traversal needs. Here `defaultdict(set)` is a dictionary that creates an empty set for any key that is missing, so looking up a module with no dependents returns an empty set instead of raising an error; `deque` is a double-ended queue, used here as the work list of modules still to process. Both are standard library, and neither hides any behavior.

`reverse=defaultdict(set)` creates the reverse adjacency map. It is empty at first, and the next two lines fill it. The map's keys are modules, and the value for a key is the set of modules that import it — the direct dependents. This map is the whole data structure of the chapter: once it exists, the traversal is a few lines.

`for module,imports in dependencies.items():` walks every module and its import set in the forward graph. Here `module` is one key of the dependency map and `imports` is the set of modules it imports. The loop visits each forward edge exactly once, which is why building the reverse map costs one pass over the edges and no more.

`for target in imports:reverse[target].add(module)` flips each edge. For every forward edge $module \to target$, it adds $module$ to the reverse set of $target$. Here $target$ is the imported module and $module$ is the importer, so after this line, `reverse[target]` holds exactly the modules that import `target`. Note what happens for a module that is imported but never appears as a key — a module outside the modeled graph, or a changed module that is new: `defaultdict(set)` creates its entry on first access, so it simply gains a reverse set.

And a module that nothing imports never becomes a key at all, which is fine: looking it up later creates an empty set.

`seen=set(changed);todo=deque(seen)` initializes the two working sets. Here `seen` is the impact set under construction, starting as exactly the changed modules, and `todo` is the queue of modules whose reverse neighbours have not been explored yet, starting with the same modules. Starting `seen` from `changed` is the line that puts the changed modules in their own impact set, and starting `todo` from the same modules is what seeds the traversal. Both start together, and they stay in step: every module enters `todo` exactly when it enters `seen`.

`while todo:` runs until the queue is empty. The loop ends exactly when there is nothing left to explore, which is the termination condition from Section 3: the traversal stops when a step adds nothing new. There is no step counter, no depth limit, no timeout. The queue going empty is the proof that the closure is complete.

`for parent in reverse[todo.popleft()]:` takes the next module from the front of the queue and iterates over its direct dependents. Here `popleft()` removes and returns the leftmost module, so the traversal is breadth-first: modules are explored in order of their distance from the changed set. Breadth-first or depth-first makes no difference to the final set — reachability is order-independent — but the queue makes the order explicit and the termination easy to see.

`if parent not in seen:seen.add(parent);todo.append(parent)` is the line that prevents infinite loops. A dependent that is already in `seen` is skipped: it was already explored, or is already queued, and exploring it again would add nothing. A dependent that is new is added to `seen` and appended to `todo`, so its own dependents will be explored in turn.

This is the only line that touches both sets, and it is the invariant that makes the whole function correct: `todo` always holds exactly the modules in `seen` whose neighbours have not been explored yet.

`return seen` hands back the impact set. There is no sorting, no filtering, no further processing. The function promises exactly one thing: the transitive closure of the changed set under reverse edges, including the changed set itself.

### Trying it with the tricky cases

A changed module that nothing imports affects only itself. Run this and check the result:

```python
assert impact({"A": {"B"}, "B": {"C"}, "C": {"B"}, "D": set()}, {"A"}) == {"A"}
```

Nothing imports $A$, so the reverse set of $A$ is empty, the queue empties after the first pop, and the answer is the changed set alone. This is the smallest possible impact set, and it is the case that catches implementations that forget to include the changed modules themselves: an implementation that starts `seen` empty would return an empty set here, which is wrong by definition.

A changed module that is not in the graph at all is still in its own impact set. Run this:

```python
assert impact({}, {"new"}) == {"new"}
```

The dependency map is empty, the reverse map stays empty, and the answer is `{"new"}`. The function does not require the changed module to be a key in the graph — a new file, or a module the extractor never saw, still counts as changed, and its impact set is itself plus whatever imports it, which the graph does not know about. The lab test in [test_lab.py](test_lab.py) checks exactly this case.

A cycle does not loop forever. Run this:

```python
assert impact({"A": {"B"}, "B": {"A"}}, {"A"}) == {"A", "B"}
```

$A$ imports $B$ and $B$ imports $A$, so the traversal visits $A$, adds $B$, visits $B$, finds $A$ already seen, and stops. Two modules, two queue pops, one `seen` check that prevents the loop. If your implementation omitted the `seen` check, this case would run forever — which is why the test exists.

### What this code is not

This is not a test selector. Nothing here knows which tests cover which module, how long they take, or which ones are flaky. This is not a behavior analysis: it never asks whether the change actually alters what a module does. And this is not a proof of safety — it cannot prove that a module outside the impact set is unaffected in reality, only that no modeled import chain connects it to the change.

That spareness is the point. When you later build a test selector on top of this function, each of those features will be easier to understand because you have already seen the nine lines underneath.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A traversal that only works when the graph is clean is a demo. The interesting part of the design is the failure modes, because a coding agent meets far more confusing graphs in production than clean ones. There are four failure modes in this chapter, and one silent danger outside the code.

**A missing edge makes the answer too small.** If the graph omits a real dependency — a dynamic import the Lesson 89 extractor could not see, a plugin loaded from configuration, a module the extractor could not parse — then the impact set misses every module that depended on the change through that edge.

Here the failure is a false negative: the computation says "safe" about a module that is actually affected, and the tests that would have caught the breakage never run. A missing edge is the most dangerous failure in this chapter, because the answer looks complete and is not. The honest response is the one from Lesson 89: mark the unknown edge explicitly, and treat the impact set as a lower bound, not as a guarantee.

**A comment-only change makes the answer too big.** If the change alters no behavior — a comment, a reformatting, a renamed local variable — then nothing downstream can break, but the impact set still contains every transitive dependent. Here the failure is a false positive: the computation says "maybe affected" about modules that cannot be affected, and the tests run anyway.

That is the safe direction — overapproximation wastes test time but never hides a breakage — and it is the price of a graph that cannot see what a change means. Section 9 measures that price.

**A cycle makes a naive traversal loop forever.** A graph with $B \to C$ and $C \to B$ will trap any traversal that revisits modules without remembering them. The reference implementation avoids this with the `seen` check, which is the only line standing between the traversal and an infinite loop.

The lab test checks exactly this case with `impact({"A": {"B"}, "B": {"A"}}, {"A"})`. If you ever reimplement this function, that test is the first one to run: a traversal that cannot handle a cycle cannot handle a real repository, where import cycles are common and legal.

**A changed module outside the graph is easy to drop.** If the changed module is not a key in the dependency map — a new file, a deleted file, a module from another repository — then a careless implementation that iterates over the map's keys will never seed the traversal with it, and the answer will omit the changed module itself. The reference implementation avoids this by seeding `seen` and `todo` from `changed` directly, never from the map. The lab test checks this with `impact({}, {"new"})`, which must return `{"new"}`.

> **Common mistake.** Treating the impact set as the set of modules that are broken. It is not. It is the set of modules that *might* be affected — the candidates for testing, not the verdict. A module in the impact set may be perfectly fine, because the change did not alter the behavior it depends on. A module outside the impact set may still break, if the graph missed an edge. The set is a testing priority list, and any claim about actual breakage needs the tests themselves to back it.

One more detail deserves a second look: the function trusts its input completely. It never checks that the dependency map is consistent, that a module's import set contains only strings, or that the changed set is non-empty. An empty changed set returns an empty impact set, which is correct by definition — nothing changed, nothing is affected — but a caller that passes an empty set by accident will get a reassuring empty answer for the wrong reason.

<a name="chapter-section-6"></a>

## 6. The hard question: when is the impact set too big to use?

So far the impact set has been small: three modules out of four, five out of five. Now ask the question that decides whether this whole technique is useful: what happens when the changed module sits at the bottom of a large graph, and the impact set is nearly everything?

Consider a five-module service with a shared utility at the bottom. The dependencies are:

```python
{"app": {"api", "db"}, "api": {"db", "util"}, "db": {"util"}, "util": set(), "cli": {"app"}}
```

Read it as edges: $app \to api$, $app \to db$, $api \to db$, $api \to util$, $db \to util$, $cli \to app$. Here `util` is the shared bottom: two modules import it directly, and the rest reach it through them. The direct dependents of `util` are $api$ and $db$ — two modules.

But the impact set of changing `util` is all five modules: `util` itself, then $api$ and $db$, then $app$ (which imports both), then $cli$ (which imports $app$). Two direct dependents, five affected modules. The direct count understates the impact by more than half, and that gap is the whole reason the traversal exists: "who imports this directly?" is the wrong question, and "who can reach this?" is the right one.

![Five boxes stacked from util at the bottom to cli at the top, with reverse arrows climbing from util to every box](../../docs/diagrams/textbook/90-layer-stack.svg)
**Figure 90.3.** util sits at the bottom (amber); forward import arrows point down, reverse arrows climb up from util to every box. db and api are direct dependents (one ring); app and cli are transitive (two rings). Two direct dependents, five affected modules.

Now scale the same shape up. In a layered service, a utility at the bottom is imported, directly or indirectly, by almost everything above it. Change it, and the impact set is nearly the whole repository — and an impact set that is the whole repository saves no test time at all.

That is the technique's real limit, and it is not a bug in the traversal: the traversal is correctly reporting that the change really can reach everywhere. The problem is the architecture: a change to a widely-shared bottom module genuinely risks everything above it, and no amount of clever graph work can make that risk smaller.

The fixes are architectural, not algorithmic — split the utility, stabilize its interface, version it, or test it so thoroughly that its dependents need less re-testing. Section 9 measures how fast the set grows, and Section 10 compares the techniques that cope with it.

The mirror image is just as instructive. Change a leaf module at the top — `cli`, which nothing imports — and the impact set is `{"cli"}` alone: one module out of five. Change `app`, and the set is `{"app", "cli"}`: two out of five. The impact set is small exactly when the change is high in the graph, and large exactly when the change is low.

That asymmetry is the practical rule for reading any impact report: look at where the changed module sits, not just at how big the set is.

> **Key idea.** The impact set is only useful when it is smaller than the whole graph. A bottom module's impact set is honestly large, and the fix is to make the bottom stable, not to make the traversal lie about it. If you remember one rule from this section, remember that one.

A production test selector needs more than reachability. It needs coverage data — which tests exercise which modules — so that it can select tests rather than modules, and it needs the change's meaning, so that a comment-only change selects nothing. It also needs a fallback: when the impact set is too large, run the full suite, and say so.

<a name="chapter-section-7"></a>

## 7. From code to reachability

Up to now we have talked about the impact computation as code. It is useful to step back and describe it as reachability, because the reachability makes the design's promises explicit — and explicit promises can be tested.

Let $V$ be the set of modules in the graph and $E$ the set of dependency edges, where an edge $u \to v$ means $u$ imports $v$. Here $V$ is the vertex set, $E$ is the edge set, and a module that appears only as an import target is still a vertex, even if it never appears as a key.

Define the reverse neighbours of a set $X$ as $N(X) = \{u \in V : \text{there is } v \in X \text{ with } u \to v\}$, where $N(X)$ is the set of modules that import some module of $X$ directly, $X$ is any set of modules, and $u \to v$ is one dependency edge. Then the impact set is built in rounds:

$$I_0 = S, \quad I_{k+1} = I_k \cup N(I_k)$$

Here $S$ is the changed set, $I_k$ is the impact set after $k$ rounds, and $N(I_k)$ is the reverse neighbours of everything found so far. Each round adds the direct dependents of everything the previous rounds found, and the process stops at the first round where nothing new appears. The impact set $I$ is the union of all rounds, $I = \bigcup_{k \geq 0} I_k$, where the union runs over all rounds until the fixed point.

The fixed point is reached after at most $|V|$ rounds, because each round before the last adds at least one new module, and there are only $|V|$ modules to add.

Check it against the worked example in Section 3. There $V = \{A, B, C, D\}$ and $S = \{C\}$, so $I_0 = \{C\}$. The reverse neighbours are $N(\{C\}) = \{B\}$, so $I_1 = \{B, C\}$. Then $N(I_1) = \{A, B, C\}$ — $A$ imports $B$, $C$ imports $B$, $B$ imports $C$ — and the new module is $A$, so $I_2 = \{A, B, C\}$.

Then $N(I_2) = \{A, B, C\}$, nothing new, so $I_3 = I_2$ and the process stops. Three rounds, four modules in the graph, and the answer is $\{A, B, C\}$, exactly as the code computed.

The cost follows from the same rounds. Building the reverse map visits each forward edge once, which costs $O(|E|)$, where $|E|$ is the number of edges. The traversal pops each module from the queue at most once — the `seen` check guarantees it — and each pop scans that module's reverse neighbours, so the total scanning cost is $O(|V| + |E|)$, where $|V|$ is the number of modules and $|E|$ is the number of edges.

The whole computation is $O(|V| + |E|)$: linear in the size of the graph, with no hidden quadratic term. Doubling the graph doubles the work, and nothing more.

Measure it rather than trusting the notation. A chain of $N$ modules, where each module imports the next and the deepest one changes, forces the traversal to visit every module: the impact set is the whole chain. On the machine that ran this chapter's checks, a chain of 100 modules takes 0.19 milliseconds, a chain of 1000 takes 1.09 milliseconds, and a chain of 5000 takes 9.62 milliseconds. The impact sizes are 100, 1000, and 5000 — the whole chain in each case — and the times grow roughly linearly.

<a name="chapter-section-8"></a>

## 8. The mathematics of cycles and condensation

Everything so far has been about one traversal. Now step back and derive what cycles do to the graph, because the derivation shows where the traversal's guarantee comes from — and where it stops.

Start with the SCC from Section 2. Two modules $u$ and $v$ are in the same SCC when $u$ can reach $v$ and $v$ can reach $u$ by following dependency edges. Here "reach" means through any number of intermediate modules, and the relation is an equivalence: it is reflexive, symmetric, and transitive, so it partitions the graph into disjoint SCCs, where each module belongs to exactly one SCC.

In the Section 3 example, $B$ and $C$ reach each other, so they form one SCC, $\{B, C\}$, while $A$ and $D$ are SCCs of one module each.

Now condense the graph: replace each SCC with a single node, and draw an edge between two condensed nodes whenever any module of one imports any module of the other. The result is the **condensation**, and it has one crucial property: it is a directed acyclic graph, a DAG, with no cycles at all.

Here a DAG is a directed graph with no directed cycle, and the condensation is acyclic because any cycle in it would merge its nodes into a single SCC by definition. The condensation of the Section 3 graph has three nodes — $\{A\}$, $\{B, C\}$, $\{D\}$ — with one edge from $\{A\}$ to $\{B, C\}$, because $A$ imports $B$.

![B and C inside an SCC blob with A above and D aside, and below the condensed graph as a straight line of three dots](../../docs/diagrams/textbook/90-scc-condense.svg)
**Figure 90.4.** B and C form one SCC (they reach each other), A points into it, D stands alone. Condensing turns the SCC into a single dot, and the graph becomes a straight line with no loops.

The impact set respects the condensation exactly. If a changed module sits in an SCC, the whole SCC is affected, because every module in the SCC can reach the changed one. And the impact set of a condensed node is the set of condensed nodes that can reach it in the DAG — which is the same reachability problem, but on a smaller graph with no cycles.

That is why SCC condensation is the standard first step in production impact tools: it shrinks the graph before the traversal runs, and it makes the "affected together" structure visible instead of leaving it hidden inside cycles.

Work it out for a second example, measured with the reference implementation. Take the dependencies `{"A": {"B"}, "B": {"A", "C"}, "C": {"D"}, "D": set()}`, where $A$ and $B$ form an SCC and $C$ and $D$ are singletons. Change $D$: the reverse neighbours of $D$ are $\{C\}$, then of $C$ are $\{B\}$, then of $B$ are $\{A\}$ — and $A$ is in the same SCC as $B$, so it comes along.

The impact set is $\{A, B, C, D\}$: all four modules, because the chain runs through the SCC. Change $C$ instead: the reverse neighbours of $C$ are $\{B\}$, then $\{A\}$, and the impact set is $\{A, B, C\}$ — $D$ is spared, because nothing downstream of $C$ can reach back up to it.

Both results were computed by running `impact()` on the machine that ran this chapter's checks, not by hand-waving.

Now the guarantee, stated honestly. The traversal computes the exact transitive closure of the changed set under the modeled reverse edges — no more, no less. It does not guarantee that the modeled edges are the real edges, that a module in the set is actually broken, or that a module outside the set is actually safe.

The exactness is about the graph, not about the world, and the graph is only as good as Lesson 89's extraction. A traversal that is exact on a wrong graph is still wrong, and the only remedy is a better graph.

<a name="chapter-section-9"></a>

## 9. The cost of a large impact set

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what the impact set costs you when it is large — which is exactly the case Section 6 warned about.

Suppose the repository has $|V|$ modules and the full test suite takes $T$ minutes, where $T$ is the wall-clock time of running every test. If the impact set has size $|I|$, and test time is spread evenly across modules — a teaching assumption, stated as one, because real suites are never evenly spread — then running only the impacted modules' tests takes about $\frac{|I|}{|V|} \cdot T$ minutes, where $|I|$ is the impact size, $|V|$ is the module count, and $T$ is the full-suite time.

The saving is $T - \frac{|I|}{|V|} \cdot T$, which is large exactly when $|I|$ is small compared with $|V|$. For the five-module example of Section 6, changing `util` gives $|I| = 5$ out of $|V| = 5$, so the saving is zero: the selector recommends the whole suite. Changing `cli` gives $|I| = 1$ out of $|V| = 5$, so the saving is $\frac{4}{5}$ of $T$ — four fifths of the suite skipped.

The same formula, the same suite, and the value of the technique depends entirely on where the change sits.

The traversal itself is cheap: $O(|V| + |E|)$, linear, measured at 9.62 milliseconds for a 5000-module chain. The tests it selects are the expensive part, and the selector's value is the test time it avoids. That is the right way to price this chapter's function: not by how fast it runs, but by how much test time the set it returns can save — and by how much breakage it risks hiding when the graph is incomplete.

Notice the pattern across Sections 7, 8, and 9. The traversal is exact, linear, and cheap; the graph is where the risk lives, and the set size is where the value lives. That is what change-impact engineering is: a fast, exact computation over a graph you must keep honest, used to spend test time where it matters.

<a name="chapter-section-10"></a>

## 10. Direct dependents, transitive closure, coverage

Three ways to choose what to test after a change sit on the same spectrum, and choosing between them is easier once you have seen the traversal working. They differ in one thing: how far they look.

**Direct dependents** are the modules that import the changed module and nothing else: one reverse step, no traversal. They are cheap to compute — one lookup in the reverse map — and they are the answer when the change is small and the graph is shallow. Their weakness is the one Section 6 proved with numbers: two direct dependents of `util` hid five affected modules. Direct dependents understate the impact whenever a chain is longer than one step. Use them as a quick triage, never as the final answer.

**Transitive closure**, the method of this chapter, follows reverse edges until nothing new appears. It is exact on the modeled graph, linear in the graph size, and immune to cycles because of the `seen` set. Its weakness is the one Section 5 proved: it is exact about the graph, not about the world.

A missing edge makes it too small, and a behavior-preserving change makes it too big. Use it as the candidate set — the modules worth testing first — and never as a proof that the rest are safe.

**Coverage-assisted selection** adds a second source of evidence: which tests actually exercise which modules. It intersects the impact set with the coverage map, and selects the tests that cover impacted modules, rather than all the tests of all impacted modules. Its weakness is that coverage data goes stale — a test added yesterday may not be in the map yet — and that coverage says "this test ran this code", not "this test would catch this breakage".

These three compose in a pipeline, not in competition: direct dependents for a first glance, transitive closure for the candidate set, coverage for the test list. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Start with the transitive closure, because it is the only one of the three that is exact on the graph. Add coverage when you need a test list rather than a module list. Fall back to the full suite whenever the closure is nearly the whole graph, or whenever the graph has unknown edges — because a selector that cannot say what it does not know is a selector that hides breakage.

The common failure is the reverse: selecting only direct dependents to save time, and concluding that a module two steps away is a module that cannot break. A chain is not a long direct dependency. It is a chain, and only the closure sees it whole.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real debugging time.

> **Misunderstanding 1 — "The impact set is the set of broken modules."** No. It is the set of modules that might be affected. A module in the set may be perfectly fine, and a module outside the set may still break if the graph missed an edge. The set is a testing priority list, not a diagnosis.

> **Misunderstanding 2 — "Direct dependents are enough."** No. In the Section 6 example, `util` has two direct dependents and five affected modules. Any chain longer than one step is invisible to a direct-dependents check, and real repositories are built out of chains.

> **Misunderstanding 3 — "A cycle breaks the traversal."** No. A cycle breaks a traversal that has no memory. The `seen` set makes each module processed at most once, so a cycle adds nothing on its second visit and the traversal terminates. Cycles are common and legal, and the reference implementation handles them in one line.

> **Misunderstanding 4 — "The changed module is not in its own impact set."** No. The changed module is always in its own impact set, by definition: it is affected by its own change. An implementation that returns an empty set for a change to an isolated module has the definition wrong, and the lab test catches it with `impact({"A": {"B"}}, {"A"})`.

> **Misunderstanding 5 — "A small impact set proves the change is safe."** No. A small impact set proves that the modeled graph connects the change to few modules. It proves nothing about edges the graph missed, and nothing about behavior: a one-line change to a core function can break a dependent in a way no graph can see. Safety is established by the tests, not by the set.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of tracing a traversal by hand before trusting code.

### Q1 · Beginner: trace the traversal

**Question.** The dependencies are `{"A": {"B"}, "B": {"C"}, "D": set()}`, and the changed set is `{"C"}`. Trace the rounds $I_0, I_1, I_2$ and give the impact set. Here $I_0 = S$ is the changed set, $I_{k+1} = I_k \cup N(I_k)$ adds the reverse neighbours, and $N(X)$ is the set of modules importing some module of $X$.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Round zero is the changed set itself: $I_0 = \{C\}$. The reverse neighbours of $C$ are the modules importing $C$: $B$ imports $C$, and nothing else does, so $I_1 = \{B, C\}$. The reverse neighbours of $I_1$ are the modules importing $B$ or $C$: $A$ imports $B$, and $B$ imports $C$ but is already in the set, so the new module is $A$ and $I_2 = \{A, B, C\}$. The next round adds nothing — nothing imports $A$ — so the traversal stops.

**Answer.** $\{A, B, C\}$.

**What this teaches.** The changed module is in its own impact set from round zero, and the traversal stops when a round adds nothing new. If you answered $\{A, B\}$, you dropped the changed module; if you answered $\{B, C\}$, you stopped one round early.

</details>

### Q2 · Calculation: direct versus transitive

**Question.** The dependencies are `{"app": {"api", "db"}, "api": {"db", "util"}, "db": {"util"}, "util": set(), "cli": {"app"}}`, and the changed set is `{"util"}`. How many direct dependents does `util` have, how many modules are in the impact set, and how many are in the impact set but are not direct dependents? Here a direct dependent imports `util` itself, and the impact set is the transitive closure under reverse edges.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The modules importing `util` directly are $api$ and $db$ — two direct dependents. The traversal then continues: $app$ imports both $api$ and $db$, so $app$ joins; $cli$ imports $app$, so $cli$ joins; and `util` itself is in the set from round zero. The impact set is $\{util, api, db, app, cli\}$: five modules out of five.

The modules in the impact set that are not direct dependents are `util` itself, $app$, and $cli$ — three modules. The direct count understates the impact by three modules, which is more than half the graph.

**Answer.** 2 direct dependents; 5 modules in the impact set; 3 of them are not direct dependents.

**What this teaches.** "Who imports this directly?" and "who can this change reach?" are different questions, and the gap between their answers is the value of the traversal. A selector that tests only direct dependents would skip $app$ and $cli$ — and $cli$ is the module the user actually runs.

</details>

### Q3 · Coding: implement and test the traversal

**Question.** Implement `impact(dependencies, changed)` and add tests for the cycle case, the empty-graph case, and the multiple-changed case.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The reference implementation is in [solution.py](solution.py): build the reverse map, seed `seen` and `todo` from `changed`, and traverse breadth-first, adding each new dependent to both. The cycle case checks that `impact({"A": {"B"}, "B": {"A"}}, {"A"})` returns `{"A", "B"}` and terminates: $A$ adds $B$, $B$ finds $A$ already seen, and the queue empties.

The empty-graph case checks that `impact({}, {"new"})` returns `{"new"}`: a changed module outside the graph is still in its own impact set. The multiple-changed case checks that `impact({"A": {"B"}, "B": {"C"}, "D": {"C"}}, {"B", "C"})` returns `{"A", "B", "C", "D"}`: changing $B$ and $C$ together reaches $A$ through $B$ and $D$ through $C$.

```python
def test_cycle(self):
    self.assertEqual(impact({"A": {"B"}, "B": {"A"}}, {"A"}), {"A", "B"})

def test_empty_graph(self):
    self.assertEqual(impact({}, {"new"}), {"new"})

def test_multiple_changed(self):
    self.assertEqual(
        impact({"A": {"B"}, "B": {"C"}, "D": {"C"}}, {"B", "C"}),
        {"A", "B", "C", "D"})
```

**What this teaches.** The three tests pin down the three decisions that make the traversal correct: the `seen` check terminates cycles, seeding from `changed` keeps unknown modules in their own impact set, and the queue handles several changed modules at once. A test that only checks the happy path cannot catch an implementation that loops on a cycle or drops a new file.

</details>

### Q4 · Intermediate: the SCC shortcut

**Question.** The dependencies are `{"A": {"B"}, "B": {"A", "C"}, "C": {"D"}, "D": set()}`. Which modules form an SCC, what is the impact set of changing `{"D"}`, and what is the impact set of changing `{"C"}`? Here an SCC is a maximal set of modules that reach each other, and the impact set is the transitive closure under reverse edges.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** $A$ reaches $B$ directly, and $B$ reaches $A$ directly, so $A$ and $B$ are in one SCC, $\{A, B\}$. $C$ and $D$ are singletons: $C$ reaches $D$ but $D$ reaches nothing. Change $D$: the reverse neighbours of $D$ are $\{C\}$, then of $C$ are $\{B\}$, then of $B$ are $\{A\}$ — and $A$ comes along with $B$ because they share an SCC — so the impact set is $\{A, B, C, D\}$.

Change $C$: the reverse neighbours of $C$ are $\{B\}$, then of $B$ are $\{A\}$, and the impact set is $\{A, B, C\}$ — $D$ is spared, because the traversal follows reverse edges, and no reverse path leads from $C$ down to $D$.

**Answer.** SCC $\{A, B\}$; changing $D$ affects $\{A, B, C, D\}$; changing $C$ affects $\{A, B, C\}$.

**What this teaches.** An SCC moves as a unit: changing one member can reach all of them, so the impact set never contains half an SCC. And direction matters: changing $D$ reaches up through $C$, $B$, and $A$, but changing $C$ never reaches down to $D$.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that impact-based test selection actually saves time without hiding breakages, rather than merely looking plausible?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Take a repository with a known test suite and a history of real changes. For each past change, compute the impact set from the modeled graph, select the tests covering impacted modules, and run only those tests. Record three numbers per change: the fraction of the suite skipped, whether the selected tests caught every breakage the full suite caught, and whether any breakage was missed.

Then inject a known regression into a module the graph connects weakly — for example, a behaviour change in a module whose only dependent reaches it through a dynamic import the extractor cannot see — and check whether the selector misses it. If it does, that miss is the finding: the selector's recall is bounded by the graph's completeness, and the report must say so.

**Limits.** A historical replay establishes mechanism behavior, not production safety. Past changes are not future changes, coverage maps go stale, and a seeded regression is one breakage, not the distribution of breakages. A selector that is perfect on history can still miss a breakage through an edge nobody modeled. State these limits in the report, alongside the three numbers, and retain the full release regression as the backstop: impact selection is a way to spend test time wisely during development, not a replacement for running everything before release.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

Impact flows backwards along imports: if $A$ imports $B$, changing $B$ may affect $A$, so the impact set of a change is the transitive closure of the changed set under reverse edges, built in rounds $I_{k+1} = I_k \cup N(I_k)$ until a round adds nothing new. The changed modules are always in their own impact set, the `seen` set is what keeps a cycle from looping forever, and the whole computation costs $O(|V| + |E|)$, measured at 9.62 milliseconds for a 5000-module chain.

Modules in one SCC are affected together, and condensing each SCC to a single node turns the graph into a DAG without changing any impact set. The set is a candidate list for testing, not a verdict: a missing edge makes it too small, a behavior-preserving change makes it too big, and only the tests themselves establish breakage.

And the set is only useful when it is smaller than the whole graph — a bottom module's impact set is honestly large, and the fix is to make the bottom stable, not to make the traversal lie.

**Self-check.** Can you trace the rounds $I_0, I_1, I_2$ for a four-module graph by hand? Can you explain why a cycle terminates, and why the changed module is in its own impact set? Can you write a new assertion, add it to the tests, and show it failing on an implementation that only checks direct dependents?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 90-change-impact --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into SCC condensation, coverage-assisted selection, and the limits of static impact. Lesson 91 turns impact into action — applying the patch that the change requires, at exactly the lines it names.
