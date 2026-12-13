# Monte Carlo tree search: learning which branch to trust

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Core · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lessons 01–02, especially Python data structures; Lesson 74 (the UCB bandit) helps but is not required

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have run a search that learns from its own samples, and you will know exactly which line of the code decides between exploring and exploiting. Second pass: Sections 5–9, then change one variable at a time — the step budget, the seed, the rewards — and watch the visit counts move.

The mathematics in Section 8 is the reason the code in Section 4 looks the way it does. Read them in that order and the square root will feel earned rather than imposed.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. Two doors, no map](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the search](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: how many samples are enough?](#chapter-section-6)
- [7. From code to a bandit](#chapter-section-7)
- [8. The mathematics of the exploration bonus](#chapter-section-8)
- [9. The cost of sampling](#chapter-section-9)
- [10. MCTS, greedy, exhaustive, epsilon-greedy](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. Two doors, no map

Plan A succeeded in its only trial. B has had eight trials. Should tree search trust the highest average alone?

![Three-panel example: Early evidence — A: 1 trial; B: 8 trials — A's mean rests on one sample. / Select the next trial — Mean plus exploration bonus — At equal means, try the less tested arm. / Back up the result — Update visits and total reward — Update this path, not other branches.](../../docs/diagrams/textbook/78-mobile-example.svg)
**Figure 78.1.** Update this path, not other branches.

Imagine you are playing a game you have never seen before. It is your turn, and there are two moves. One leads somewhere good, the other somewhere bad, and you cannot tell which is which by looking. You cannot search the whole game tree: it is far too big. You cannot ask an expert: there is none. All you can do is try moves, see what happens, and try again.

That is the situation Monte Carlo tree search was built for. Instead of proving which move is best, it samples. It plays out random continuations from each move, records the results, and gradually shifts its attention toward the move that keeps winning. The search is a gambler with a notebook: every sample is a small bet, and the notebook says which bets paid off.

The same situation shows up wherever an agent plans under uncertainty. An agent choosing between two tools does not know which one will work until it tries them, and a planner choosing between two subgoals cannot evaluate either one exactly. In all of these cases, the honest answer is not a proof but a budget: how many samples can you afford, and how do you spend them so the evidence is strongest where the doubt is greatest?

> **Key idea.** MCTS does not prove which branch is best. It samples until the evidence is strong enough to act on — and it spends its samples where the doubt is. If you remember one sentence from this chapter, remember that one.

The mechanism has four phases, and this chapter studies them on a tree so small that every number can be checked by hand: a root with two children, each leading to one leaf with a fixed reward. The tree is trivial. The sampling logic is not, and it is the same logic that searches game trees with millions of positions.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any formula, there are five ideas. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and the exploration bonus will look like a magic constant.

### tree

A tree is a set of nodes joined by parent-to-child edges, with one root and no cycles. Here a node is a state, an edge is one move from a state to the next, and a leaf is a node with no children. The tree in this chapter is a dictionary: each node maps to a list of its children, and the rewards dictionary maps each leaf to a number between 0 and 1.

### visit count

The visit count, written $n(v)$, is the number of simulations that have passed through node $v$. Here $n$ stands for the count, $v$ is the node, and $n(v)$ is the evidence: a node visited 190 times is understood far better than a node visited twice. Counts only ever increase, and they are the search's memory of where it has looked.

### mean reward

The mean reward, written $Q(v)$, is the average reward of all simulations that passed through node $v$. Here $Q$ stands for the estimated value, $v$ is the node, and $Q(v)$ is a number between 0 and 1. It is an estimate, not a fact: it is the average of what the search has seen so far, and it moves as new samples arrive.

### UCB score

The UCB score of a child $v$ under parent $p$ is $Q(v) + c \cdot \sqrt{\frac{2 \ln n(p)}{n(v)}}$, where $Q(v)$ is the child's mean reward, $n(p)$ is the parent's visit count, $n(v)$ is the child's visit count, $\ln$ is the natural logarithm, and $c$ is the exploration constant, set to $\sqrt{2}$ in this chapter.

The first term exploits what is known; the second term explores what is uncertain. A child with few visits gets a large bonus, so the search keeps checking it; a child with many visits gets a small bonus, so its score is mostly its mean.

### rollout

A rollout is a random play from a node down to a leaf, used when the search reaches a node it has not fully explored. Here the rollout is a sequence of uniform random choices among children, and the reward of the leaf it reaches is the sample. One rollout is one noisy observation. Many rollouts, averaged, are an estimate.

Notice what is missing from these definitions. There is no mention of games, boards, or opponents. That is deliberate. MCTS is a sampling idea, not a game idea. The nodes could be game positions, tool-call states, or plan prefixes. The definitions work for all of them, and the lab uses a deterministic single-player tree so that nothing distracts from the numbers.

![Tree with two branches: A visited twice, B visited 190 times](../../docs/diagrams/textbook/78-mcts-visits.svg)
**Figure 78.2.** A has 2 visits, B has 190: the search understands B far better than A, because visit counts are its memory of where it has looked.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us trace the lab tree by hand. The tree is `{"S": ["A", "B"], "A": ["X"], "B": ["Y"]}`, the rewards are `{"X": 0.1, "Y": 0.9}`, the root is S, the budget is 200 steps, and the seed is 7. The choice is between A, which leads to a leaf worth 0.1, and B, which leads to a leaf worth 0.9. The search does not know that. It has to learn it from samples.

Walk through the first ten steps slowly, because every later section refers back to this trace. The numbers below come from an instrumented copy of the reference implementation — the same algorithm with counters added, so the visit counts are visible.

Step 1: the root S has two children, A and B, both unvisited. The rule for unvisited children is to try one at random, and with seed 7 the random choice picks B. The rollout from B reaches leaf Y, with reward 0.9. Backpropagation adds 0.9 to S and to B. Counts: B has 1 visit, A has 0.

Step 2: B has been visited, A has not, so the unvisited rule picks A. The rollout from A reaches leaf X, with reward 0.1. Backpropagation adds 0.1 to S and to A. Counts: A has 1 visit, B has 1 visit, S has 2.

Step 3: both children have been visited, so the UCB rule decides. The parent count is $n(S) = 2$. Child A scores $0.1 + \sqrt{2 \ln 2 / 1} \approx 0.1 + 1.177 = 1.277$, where 0.1 is A's mean reward, 2 is the parent count, and 1 is A's visit count.

Child B scores $0.9 + \sqrt{2 \ln 2 / 1} \approx 0.9 + 1.177 = 2.077$. B wins, the search descends to B, and since B's child Y is unvisited, Y is expanded. The rollout reaches Y with reward 0.9. Counts: B has 2 visits, A has 1.

Steps 4 and 5 repeat the pattern: B's UCB score stays above A's, because B's mean of 0.9 beats A's mean of 0.1 by far more than the exploration bonus can compensate. Counts after step 5: B has 4 visits, A has 1.

Step 6 is the interesting one. After five steps, the counts are S with 5, A with 1, B with 4. Child A scores $0.1 + \sqrt{2 \ln 5 / 1} \approx 0.1 + 1.794 = 1.894$, where 1.794 is the exploration bonus for a child visited only once while its parent has been visited five times.

Child B scores $0.9 + \sqrt{2 \ln 5 / 4} \approx 0.9 + 0.897 = 1.797$. A wins — narrowly, by 0.097 — and the search revisits A, reaching leaf X with reward 0.1. This is exploration working as designed: A looks bad, but it has been visited so rarely that the search is not yet sure, and the bonus sends it back for one more look.

Steps 7 through 10 all select B. After step 10 the counts are: A with 2 visits and mean 0.1, B with 8 visits and mean 0.9, S with 10 visits and mean 0.74. The root mean is the average of all ten rewards: $8 \times 0.9 + 2 \times 0.1 = 7.4$, divided by 10, which is 0.74.

| Step | Path taken | Reward | Visits to A | Visits to B |
|---|---|---|---|---|
| 1 | S, B | 0.9 | 0 | 1 |
| 2 | S, A | 0.1 | 1 | 1 |
| 3 | S, B, Y | 0.9 | 1 | 2 |
| 4 | S, B, Y | 0.9 | 1 | 3 |
| 5 | S, B, Y | 0.9 | 1 | 4 |
| 6 | S, A, X | 0.1 | 2 | 4 |
| 7 | S, B, Y | 0.9 | 2 | 5 |
| 8 | S, B, Y | 0.9 | 2 | 6 |
| 9 | S, B, Y | 0.9 | 2 | 7 |
| 10 | S, B, Y | 0.9 | 2 | 8 |

Three things in this table deserve attention.

First, **the first two steps are not learning; they are inventory**. The search tries each child once because the unvisited rule says to, not because any evidence favors them. Only from step 3 on does UCB decide. A search that skipped the inventory would never discover that A is bad — it would simply never try it — and a search that kept inventorying forever would never exploit what it learned.

Second, **step 6 is the whole algorithm in miniature**. A losing branch gets revisited, not because it looks good, but because it has been visited too rarely to be sure. The exploration bonus is the mechanism that prevents premature certainty, and the numbers show it working: A's bonus of 1.794 beats B's mean advantage of 0.8. If you understand step 6, you understand UCB.

Third, **the path grows longer as the search learns**. Steps 1 and 2 stop at depth 1, because the rollout leaf is not added to the path. From step 3 on, the path includes Y or X, because selection descends through visited children and expands the unvisited grandchild. The path is the search's trail of decisions, and its length shows how deep the search has committed.

![Ten footprints: eight toward B at 0.9, two toward A at 0.1, step 6 circled](../../docs/diagrams/textbook/78-mcts-footprints.svg)
**Figure 78.3.** Ten steps of the trace: eight end at B (reward 0.9), two at A (0.1). Step 6 revisits the losing branch — not because it looks good, but because it has been visited too rarely to be sure.

<a name="chapter-section-4"></a>

## 4. Building the search

Here is the complete search. It is twenty lines long, and you should read every one of them, because there is nothing else hiding behind it — no neural network, no hidden state, no magic.

```python
def mcts(tree, rewards, root, steps, seed):
    import math, random
    from collections import defaultdict
    if type(steps) is not int or steps < 1 or not tree.get(root):
        raise ValueError("invalid budget/root")
    rng = random.Random(seed)
    n = defaultdict(int)
    total = defaultdict(float)
    for _ in range(steps):
        path = [root]
        u = root
        while tree.get(u):
            children = tree[u]
            unseen = [v for v in children if n[tuple(path + [v])] == 0]
            if unseen:
                u = rng.choice(unseen)
                path.append(u)
                leaf = u
                seen = set(path)
                while tree.get(leaf):
                    leaf = rng.choice(tree[leaf])
                    if leaf in seen:
                        raise ValueError("cycle")
                    seen.add(leaf)
                reward = rewards[leaf]
                break
            u = max(children, key=lambda v: total[tuple(path + [v])] / n[tuple(path + [v])] + math.sqrt(2 * math.log(n[tuple(path)]) / n[tuple(path + [v])]))
            if u in path:
                raise ValueError("cycle")
            path.append(u)
        else:
            reward = rewards[u]
        if not 0 <= reward <= 1:
            raise ValueError("invalid reward")
        for i in range(1, len(path) + 1):
            key = tuple(path[:i])
            n[key] += 1
            total[key] += reward
    return max(tree[root], key=lambda v: (n[(root, v)], total[(root, v)]))
```

This is the reference implementation in [solution.py](solution.py), reformatted for reading — the logic is identical — and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

The guard clause comes first, before any sampling happens: `if type(steps) is not int or steps < 1 or not tree.get(root)`. Three checks in one line. The budget must be a real integer — `type(steps) is not int` rejects booleans and floats, because `True` is an integer in Python and a budget of `True` would mean one step, silently.

It must be at least 1, because zero steps would return a choice backed by no evidence at all. And the root must have children, because a root with no moves is not a decision. All three failures raise `ValueError("invalid budget/root")`.

`rng = random.Random(seed)` creates a private random generator from the seed. Private matters: it does not touch the global random state, so running the search does not change the randomness of anything else in the program, and nothing else can change the search's randomness. The same seed always gives the same result, which is what makes the lab reproducible — and Section 5 explains why reproducibility is not the same as correctness.

`n = defaultdict(int)` and `total = defaultdict(float)` are the search's memory. The keys are paths as tuples: `(root,)` for the root, `(root, v)` for a child, `(root, v, w)` for a grandchild. The values are visit counts and cumulative rewards. A `defaultdict` returns 0 for a key never seen, which is exactly the "unvisited" test the selection loop needs — and it is also a trap, because merely reading `n[key]` creates the key. The code is careful to read counts only through keys it means to test.

The main loop runs `steps` times, and each iteration is one simulation. It starts with `path = [root]` and `u = root`, then walks down the tree while the current node has children. At each level it computes `unseen`, the children whose path has zero visits. If any child is unseen, the search picks one at random with `rng.choice(unseen)`, appends it to the path, and rolls out: from that child, it follows random children until it reaches a leaf, tracking visited nodes in `seen` so that a cycle raises `ValueError("cycle")` instead of looping forever. The leaf's reward is the sample, and `break` ends the descent.

If no child is unseen, the UCB rule decides: `max(children, key=lambda v: total[...] / n[...] + math.sqrt(2 * math.log(n[tuple(path)]) / n[tuple(path + [v])]))`. Read it as two terms. The first term is the child's mean reward: total reward divided by visits. The second term is the exploration bonus: the square root of twice the log of the parent's visits, divided by the child's visits.

The parent count grows with every simulation, so the bonus grows slowly for rarely-visited children and shrinks for often-visited ones. If the chosen child is already in the path, that is a cycle, and the code raises `ValueError("cycle")`. Otherwise the child is appended to the path and the descent continues.

The `while` loop has an `else` clause, which runs only when the loop ends without `break` — that is, when the descent reaches a node with no children by selection alone. In that case the reward is the reward of the node itself: `reward = rewards[u]`. Then the reward is validated: `if not 0 <= reward <= 1: raise ValueError("invalid reward")`.

Rewards outside the unit interval would break the UCB arithmetic, which assumes means between 0 and 1. The check happens after the simulation, because the reward is only known once a leaf is reached — but it happens before backpropagation, so a bad reward never contaminates the counts.

Backpropagation is the last block. For every prefix of the path, from length 1 to the full path, the visit count goes up by one and the total reward goes up by the sample: `n[key] += 1; total[key] += reward`. Every node on the path learns from the same sample, which is what makes the search efficient: one rollout updates the root, the child, and the grandchild all at once.

Note what is not updated: the rollout leaf, when it was reached by random rollout rather than by selection, is not in the path, so it gets no visit. That is why steps 1 and 2 in Section 3 have short paths.

The final line returns the choice: `max(tree[root], key=lambda v: (n[(root, v)], total[(root, v)]))`. The key is a pair: visit count first, total reward second. The child with the most visits wins; ties break toward the higher total reward. This is the most-visited rule, and it is deliberate. The mean reward says which branch looks best; the visit count says which branch the search trusts most.

When the two disagree, trust wins, because a high mean from two visits is a rumor and a slightly lower mean from 190 visits is evidence.

### Trying it with the lab tree

Run the lab tree through the function and check that the answers match your hand trace:

```python
tree = {"S": ["A", "B"], "A": ["X"], "B": ["Y"]}
assert mcts(tree, {"X": 0.1, "Y": 0.9}, "S", 200, 7) == "B"
assert mcts(tree, {"X": 0.1, "Y": 0.9}, "S", 200, 7) == mcts(tree, {"X": 0.1, "Y": 0.9}, "S", 200, 7)
assert mcts(tree, {"X": 0.9, "Y": 0.1}, "S", 200, 7) == "A"
```

The second assertion checks determinism: the same seed gives the same answer twice, because the private generator starts from the same state. The third assertion reverses the rewards, and the search follows: A now leads to 0.9, and the search returns A. That reversal test is the cheapest way to prove the search is reading the rewards rather than hard-coding an answer. Run them with `python scripts/check.py 78-mcts --exercise` after implementing [exercise.py](exercise.py).

### What this code is not

This is not a game-playing program. There is no opponent, no alternating turns, no win or loss — just a single player sampling a fixed tree. This is not a learned value function: nothing here generalizes from one node to another, and the search starts from zero knowledge on every run. And this is not a production planner — the tree is given in full, the rewards are exact numbers, and a random rollout is a poor substitute for a real simulation in any domain where random play is meaningless.

That spareness is the point. When you later use MCTS inside an agent — to choose between tool-call sequences, to plan subgoal orders, to search a game tree — it will be this same loop with a bigger tree and a smarter rollout. Each of those additions will be easier to judge because you have already seen the twenty lines underneath. The rollout changes. The loop does not.


<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A search that only works when everything goes right is a demo. The interesting part of the design is what happens when the inputs are wrong or the budget is too small, because a sampling search fails quietly: it returns a confident answer backed by too little evidence. There are four failure modes in this chapter, and only three of them are loud.

**An invalid budget or root.** A budget of zero steps would return a choice backed by no evidence at all, and a root with no children is not a decision. The code refuses both: `mcts({}, {}, "S", 0, 0)` raises `ValueError("invalid budget/root")`, and so does a call with a root that has no entry in the tree.

A non-integer budget is refused too — `True` is an integer in Python, and a budget of `True` would silently mean one step. Refusing is the right response. A search that runs with no budget returns a guess dressed as a decision.

**A reward outside the unit interval.** The UCB arithmetic assumes means between 0 and 1: the exploration bonus is calibrated for that range, and a reward of 1.5 would dominate the bonus and make the search exploit a branch for the wrong reason. The code checks after the simulation — because the reward is only known once a leaf is reached — and raises `ValueError("invalid reward")` before backpropagation, so the bad sample never contaminates the counts. The check is late, but it is before the damage.

**A cycle in the tree.** A tree with a cycle is not a tree, and a random rollout on it could loop forever. The code tracks the nodes seen during a rollout and raises `ValueError("cycle")` the moment a node repeats. The same check guards the selection descent: if UCB picks a child already in the path, that is a cycle too.

Both checks exist because the input is a dictionary, and a dictionary can describe any graph, including a cyclic one. The type does not enforce the promise; the code does.

**The silent danger: too few samples.** This one raises nothing. It returns a child, a string, well-formed — and possibly wrong. Run the lab tree with a budget of one step and seed 7:

```python
assert mcts(tree, {"X": 0.1, "Y": 0.9}, "S", 1, 7) == "B"
```

The answer is B, which happens to be right — but it is right by luck, not by learning. Step 1 tries one unseen child at random, and with seed 7 that child is B. One sample, one reward of 0.9, and the most-visited rule picks the only visited child.

Change the seed and the same one-step search can return A: the first random choice is a coin flip, and a one-step budget lets the coin decide. The search is deterministic given the seed — the same seed always gives the same answer — but determinism is reproducibility, not correctness. A reproducible coin flip is still a coin flip.

Here is the subtlety that makes this failure mode worth a whole section. More samples do not always fix it. On the lab tree, every budget from 1 to 200 steps returns B, because the reward gap is large and the rollout is exact. But imagine a deceptive tree, where the good branch starts with a bad-looking first step and only pays off deeper down.

Random rollouts from the good branch would mostly sample the bad-looking prefix and report low rewards, and more samples would entrench the wrong branch rather than correct it. Sampling fixes ignorance about values; it does not fix a rollout that systematically misleads.

> **Common mistake.** Treating the seed as a guarantee. A fixed seed guarantees the same result, not a good result. If your conclusion changes when you change the seed, the conclusion was never supported by the evidence — it was supported by one particular random draw. Sweep the seeds, as Section 6 does, and report the range.

![A coin flips above a two-branch tree; one branch circled in red, notebook empty](../../docs/diagrams/textbook/78-mcts-coin-flip.svg)
**Figure 78.4.** One step is a coin flip: the search tries one unseen child at random and reports whatever it finds. The notebook is empty because one sample teaches nothing about the tree.

<a name="chapter-section-6"></a>

## 6. The hard question: how many samples are enough?

So far the budget has been a number you set and forget: 200 steps, seed 7, answer B. But the budget is the whole question in a sampling search. Too few samples and the answer is luck; too many and you have wasted computation that could have been spent acting. The natural question is how many samples are enough — and the honest answer is that it depends on the tree, in a way that is easy to get wrong.

Run one experiment: the lab tree, seeds 0, 1, 2, 3, 7, and 42, budgets of 1, 2, 5, 10, 20, 50, 100, and 200 steps. Record the returned child and, from the instrumented copy of the algorithm, the visit counts for A and B.

| Steps | Returned child | Visits to A | Visits to B | Root mean |
|---|---|---|---|---|
| 1 | B | 0 | 1 | 0.90 |
| 2 | B | 1 | 1 | 0.50 |
| 5 | B | 1 | 4 | 0.74 |
| 10 | B | 2 | 8 | 0.74 |
| 20 | B | 3 | 17 | 0.78 |
| 50 | B | 6 | 44 | 0.80 |
| 100 | B | 8 | 92 | 0.84 |
| 200 | B | 10 | 190 | 0.86 |

Every budget returns B, and every seed from 0 to 42 returns B at 200 steps. The visit counts tell the real story: at 10 steps B has 8 visits against A's 2, at 50 steps 44 against 6, at 200 steps 190 against 10. The root mean climbs from 0.50 at 2 steps to 0.86 at 200 steps, approaching B's true reward of 0.9 as the search spends more of its budget on the good branch.

The share of visits to B grows from 80 percent at 10 steps to 88 percent at 50 steps, 92 percent at 100 steps, and 95 percent at 200 steps. That growth is the search learning: each additional sample is more likely to go to B, because B keeps winning.

Now the counterexample that breaks the naive story "more samples always means a better answer." At 1 step the search returns B — the right answer — with a single sample. At 2 steps it also returns B, but the root mean is 0.50, exactly halfway between the two rewards, because the search has tried each child once and learned nothing about which is better.

The answer is right at 1 step and the evidence is empty at 2 steps. More samples sharpen the estimate; they do not change the question. And on a deceptive tree, where the good branch starts with a bad-looking first step, more samples of a biased rollout can entrench the wrong branch rather than correct it.

The budget is not a cure for a misleading rollout. It is a dial, and the dial only helps when the samples are honest.

The practical question is not "how many steps" in the abstract but "how many steps on this tree." A useful rule is to watch the visit share: when the leading child's share stops moving as the budget doubles — 88 percent at 50 steps, 92 percent at 100, 95 percent at 200 — the search is converging, and more steps buy confidence rather than a different answer. When the share swings wildly between budgets, the search has not settled, and the answer is not yet trustworthy.

> **Key idea.** More samples sharpen the estimate; they do not change the question. A budget of 1 can return the right answer by luck, and a budget of 200 can return the wrong answer on a deceptive tree. Measure the visit share across budgets and seeds, not just the final child.

<a name="chapter-section-7"></a>

## 7. From code to a bandit

Up to now we have talked about the search as code. It is useful to step back and describe it as a bandit problem, because the bandit view makes the design's promises explicit — and explicit promises can be tested.

A multi-armed bandit is a gambler facing several slot machines, each with an unknown payout rate. Each pull costs one sample, and the gambler wants to maximize total payout. The tension is explore versus exploit: pull the machine that looks best, or pull an uncertain machine to learn whether it is better?

MCTS turns every node into a bandit: the node's children are the machines, the simulations are the pulls, and UCB is the rule for choosing which machine to pull next. The tree is a hierarchy of bandits, one per node, and a single simulation pulls one machine at every level on its path.

The most consequential promise is the final selection rule, and it deserves its own demonstration. The code returns the child with the most visits, not the child with the highest mean. Consider the state after 10 steps: A has mean 0.1 from 2 visits, B has mean 0.9 from 8 visits.

The means and the visits agree, so the distinction is invisible. Now consider a hypothetical state where A has mean 0.95 from 2 visits and B has mean 0.9 from 190 visits. The mean rule would pick A; the visit rule picks B, and rightly so. A's mean is two lucky samples; B's mean is 190 samples.

The visit count encodes the search's confidence, and the final choice should follow confidence, not the noisiest estimate.

A policy $\pi$ is not involved here either, and that is worth noting. MCTS is a planning procedure, not a learned policy: given the same tree, rewards, budget, and seed, it returns the same answer every time. That determinism is a feature. It means the search can be tested exactly, debugged by tracing visits, and trusted to behave the same way in production as it did in the lab.

When an agent replaces the random rollout with a learned value function, the determinism goes away, and the guarantees in Section 8 go with it unless the learned values are also calibrated. That trade is examined in the deep dive.

> **Common mistake.** Returning the child with the highest mean reward instead of the most visits. A high mean from two visits is a rumor. The visit count is the evidence, and the final choice should follow the evidence. The mean is for guiding the search; the count is for deciding.

<a name="chapter-section-8"></a>

## 8. The mathematics of the exploration bonus

Everything so far has been about one tree and a handful of visits. Now step back and ask where the exploration bonus comes from. The answer is a concentration inequality, and it deserves a slow reading, because the inequality is the reason the square root in the code looks the way it does.

Start with one child. Its true mean reward is some unknown number $\mu$, and the search has observed $n$ samples with empirical mean $\hat{\mu}$. Here $\mu$ is the truth, $n$ is the number of samples, and $\hat{\mu}$ is the average of what the search has seen. The question is: how far can $\hat{\mu}$ be from $\mu$?

Hoeffding's inequality answers it. For rewards in the interval $[0, 1]$, the probability that the empirical mean misses the truth by more than $\epsilon$ is at most $2 \exp(-2n\epsilon^2)$, where $\epsilon$ is the miss distance and $\exp$ is the exponential function. The bound shrinks exponentially as $n$ grows: more samples, less doubt.

UCB turns the bound around. Instead of asking "how likely is a miss of size $\epsilon$," it asks "how large a miss should I still allow, given how many samples I have?" Choose the allowed failure probability to shrink as the parent is visited more: set $2 \exp(-2n\epsilon^2) = 2N^{-4}$, where $N$ is the parent's visit count.

Solve for $\epsilon$: divide by 2, take logarithms, and rearrange. The steps are $\exp(-2n\epsilon^2) = N^{-4}$, then $-2n\epsilon^2 = -4 \ln N$, then $\epsilon^2 = \frac{2 \ln N}{n}$, then $\epsilon = \sqrt{\frac{2 \ln N}{n}}$. That is the bonus. Here $N$ is the parent's visit count, $n$ is the child's visit count, and $\ln$ is the natural logarithm.

The constant 2 inside the square root comes from the choice of $N^{-4}$ as the failure probability; a different choice would give a different constant, and the $\sqrt{2}$ exploration constant in this chapter's code is that choice made concrete.

Check the formula against the lab numbers. At step 3, the parent count is $N = 2$ and each child has $n = 1$, so the bonus is $\sqrt{2 \ln 2 / 1} \approx 1.177$, and the scores are $0.1 + 1.177 = 1.277$ for A and $0.9 + 1.177 = 2.077$ for B. At step 6, the parent count is $N = 5$: A's bonus is $\sqrt{2 \ln 5 / 1} \approx 1.794$, B's is $\sqrt{2 \ln 5 / 4} \approx 0.897$, and the scores are 1.894 against 1.797.

After 10 steps, the parent count is $N = 10$: A's bonus is $\sqrt{2 \ln 10 / 2} \approx 1.517$, B's is $\sqrt{2 \ln 10 / 8} \approx 0.759$, and the scores are 1.617 against 1.659. B still wins, but narrowly — the gap is 0.042, and one more visit to A would flip it.

That narrowness is not a bug. It is the search saying, honestly, that after 10 steps it is almost but not quite sure.

Now the guarantee the formula buys. For bandit problems, UCB1 has regret that grows like $O(\log T)$, where $T$ is the total number of pulls and regret is the reward lost by pulling suboptimal arms instead of the best one. Logarithmic regret means the search wastes only a slowly growing number of samples on bad branches: the number of pulls of a suboptimal child grows like the logarithm of the total pulls, not linearly.

On the lab tree the counts show it: A's visits grow from 2 at 10 steps to 6 at 50 steps to 10 at 200 steps — roughly logarithmic, while B's visits grow almost linearly. That is the theory visible in the table.

Now the assumptions, because they matter as much as the formula. Hoeffding's inequality assumes the samples are independent and the rewards are bounded in $[0, 1]$. In a tree search, the samples are not independent: the selection rule itself decides which child to sample next based on past samples, so the samples are adaptive.

The textbook guarantee for UCB1 is proven for the bandit setting, where each pull is independent given the arm; the tree setting inherits the intuition, not the proof. And the rewards in a real agent are rarely bounded in $[0, 1]$ — they are scores, costs, or success flags that must be normalized first.

So the formula is not a promise about a real agent's plan. It is a teaching model, and its value is what it motivates: explore in proportion to uncertainty, shrink the bonus as evidence accumulates, and never trust a mean without its count.

<a name="chapter-section-9"></a>

## 9. The cost of sampling

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what the search pays per sample, and what sampling costs in total.

Look again at the code. Each simulation walks down the tree one level at a time, and each level does a UCB computation over the children. If the tree depth is $d$, where $d$ is the number of edges from the root to the leaf, selection costs $O(d)$ UCB evaluations, each over the children of one node.

The rollout costs $O(d)$ random choices in the worst case. Backpropagation costs $O(d)$ updates, one per prefix of the path. So one simulation costs $O(d)$, and the whole search costs $O(T \cdot d)$, where $T$ is the step budget. On the lab tree, $d$ is at most 2, so 200 steps cost a few hundred operations — invisible.

In a real game tree with depth 50 and a budget of 100,000 simulations, the same arithmetic is the entire compute budget.

The memory is the other half of the cost story. The search stores two numbers per visited path: a count and a total reward. If $V$ is the number of visited paths, the memory is $O(V)$. On the lab tree, $V$ is at most 5 paths: the root, two children, two grandchildren.

In a large tree, $V$ grows with the budget, because each simulation can visit a new path — but it grows at most linearly in $T$, since each simulation adds at most $d$ new paths. The search never stores the tree itself beyond the input dictionary; the counts are the only state it accumulates.

The fix for a search that is too slow is not to stop sampling. It is to sample smarter: reuse simulations across moves, so the tree built for one decision seeds the next; parallelize the rollouts, since simulations are independent given the current counts; and replace random rollouts with a cheap value estimate, so each simulation carries more information. The teaching code does none of these, because it is the simplest correct behavior — one simulation at a time, from scratch, with random rollouts.

The worst-case sample count is the other half of the cost story. To distinguish two children whose true means differ by $\Delta$, where $\Delta$ is the gap, the search needs roughly $O(1 / \Delta^2)$ samples — the gap appears squared, because the standard error of a mean shrinks like one over the square root of the sample count.

On the lab tree the gap is $0.9 - 0.1 = 0.8$, so a handful of samples suffice: 10 steps already give B 8 visits against A's 2. If the gap were 0.05 instead, the search would need hundreds of times more samples to tell the branches apart. That is the same lesson as Section 6, stated as complexity: the budget buys confidence, and the price of confidence grows as the square of the inverse gap.


<a name="chapter-section-10"></a>

## 10. MCTS, greedy, exhaustive, epsilon-greedy

Four ways to choose, one decision, and choosing between them is the first design decision in any planning problem under uncertainty. They differ in exactly one place: how they spend their samples.

**Exhaustive search** evaluates every branch exactly. It is optimal and needs no sampling at all, which makes it the right tool when the tree is small enough to enumerate. Its weakness is the one from Section 1: on a large tree it is impossible, and on a tree with uncertain rewards it is meaningless, because there is nothing exact to evaluate.

**Greedy selection** tries each branch once and then always picks the highest mean. It is cheap — one sample per branch, then exploit forever — and it is wrong whenever the first sample misleads. On the lab tree, greedy after two steps picks B, which happens to be right. On a tree where the first sample from the good branch is unlucky, greedy locks in the wrong branch after two samples and never looks back.

**Epsilon-greedy** picks the best-looking branch most of the time and a random branch with probability $\epsilon$, where $\epsilon$ is a small number like 0.1. It never stops exploring, which is both its strength and its weakness: it keeps checking bad branches long after the evidence is conclusive, wasting a fixed fraction of every budget. It is simple and robust, and it is the right tool when the exploration rate can be tuned by hand and the cost of a wasted sample is low.

**MCTS with UCB** picks the branch with the highest UCB score, which balances the mean against the visit count. It explores a lot early, when counts are low and bonuses are large, and exploits more as evidence accumulates. It is the right tool when the tree is too big to enumerate, the rewards are uncertain, and the budget is limited. Its weakness is everything in Sections 5 and 6: a misleading rollout misleads the search, and a small budget returns luck dressed as a decision.

These four compose. A planner can run exhaustive search on a small subtree and MCTS above it. A system can start epsilon-greedy while it calibrates its rewards and switch to UCB once the means are stable. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Start with exhaustive search when the tree is small enough to enumerate. Add sampling only when enumeration is impossible, and add UCB only when you need the sampling to adapt — to spend more where the doubt is greatest. Add randomness only when you have measured what it costs.

![Four panels comparing how Exhaustive, Greedy, Epsilon and MCTS spend samples](../../docs/diagrams/textbook/78-mcts-four-strategies.svg)
**Figure 78.5.** Four ways to spend samples on the same tree: exhaustive dots every leaf, greedy dots one per branch then commits, epsilon-greedy scatters a few strays, and MCTS piles samples where the doubt is greatest.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real money.

> **Misunderstanding 1 — "More simulations always mean a better answer."** No. At 1 step the search returns B by luck, and at 2 steps the root mean is 0.50 — no information at all. More samples sharpen the estimate, and on a deceptive tree more samples of a biased rollout entrench the wrong branch. The budget is a dial, not a cure.

> **Misunderstanding 2 — "MCTS returns the child with the highest mean reward."** No. It returns the child with the most visits, ties broken by total reward. The mean guides the search; the count decides. A mean of 0.95 from 2 visits loses to a mean of 0.9 from 190 visits, and rightly so.

> **Misunderstanding 3 — "UCB explores forever."** No. The bonus is $\sqrt{2 \ln N / n}$, and it shrinks as the child's visits $n$ grow. At 200 steps, A's bonus is small enough that B holds 190 visits against A's 10. Exploration fades as evidence accumulates — that is the point of the square root.

> **Misunderstanding 4 — "The rollout reward is the true value of the branch."** No. One rollout is one noisy observation. The mean over visits is the estimate, and the estimate moves as new samples arrive. A branch whose mean is 0.9 after 8 visits could fall to 0.7 after 80 visits, and the search would follow it down.

> **Misunderstanding 5 — "A fixed seed guarantees a good result."** No. A fixed seed guarantees the same result, not a good one. If the answer changes when the seed changes, the answer was supported by one random draw, not by the evidence. Sweep the seeds and report the range.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of computing a score by hand before trusting it.

### Q1 · Beginner: compute UCB by hand

**Question.** A parent has been visited 100 times. Child A has mean 0.8 from 90 visits; child B has mean 0.6 from 10 visits. The exploration bonus is $\sqrt{2 \ln 100 / n}$, where $n$ is the child's visit count. Compute both UCB scores. Which child is selected?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** First the logarithm: $\ln 100 \approx 4.605$, so $2 \ln 100 \approx 9.21$. For A, divide by 90: $9.21 / 90 \approx 0.102$, and the square root is $\sqrt{0.102} \approx 0.320$. A's score is $0.8 + 0.320 = 1.12$. For B, divide by 10: $9.21 / 10 = 0.921$, and the square root is $\sqrt{0.921} \approx 0.960$. B's score is $0.6 + 0.960 = 1.56$. B wins, 1.56 against 1.12.

**Answer.** A scores about 1.12, B scores about 1.56, so B is selected.

**What this teaches.** A lower empirical mean can be worth exploring. B looks worse — 0.6 against 0.8 — but it has been visited only 10 times against A's 90, so its bonus of 0.960 outweighs A's mean advantage of 0.2. The bonus is the search admitting it does not know enough about B yet. If you only ever picked the highest mean, you would never learn whether B was actually better.

</details>

### Q2 · Calculation: visits after ten steps

**Question.** After 10 steps on the lab tree with seed 7, how many visits do A and B have, what is the root mean, and why does B have more visits?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The trace in Section 3 gives the steps: step 1 visits B, step 2 visits A, steps 3 to 5 visit B, step 6 visits A, steps 7 to 10 visit B. Count them: A is visited in steps 2 and 6, so 2 visits; B is visited in steps 1, 3, 4, 5, 7, 8, 9, and 10, so 8 visits. The root mean is the average of all ten rewards: $8 \times 0.9 + 2 \times 0.1 = 7.4$, divided by 10, which is 0.74.

**Answer.** A has 2 visits, B has 8 visits, and the root mean is 0.74.

**What this teaches.** B has more visits because its mean of 0.9 beats A's mean of 0.1 by far more than the exploration bonus can compensate — except at step 6, where A's bonus of 1.794 briefly outweighs B's advantage. Visit counts are the record of those decisions: every visit is a moment when UCB judged that branch worth sampling. If you can explain the counts, you can explain the search.

</details>

### Q3 · Coding: test determinism and invalid inputs

**Question.** Add tests for same-seed determinism, an invalid step budget, and a root with no children.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Determinism is tested by running the same call twice and asserting equality — if the private generator were shared or unseeded, the two runs could differ. The invalid-input tests use a try/except block that fails if nothing raises, and each one pins a specific error message so that a future change cannot silently weaken the guard.

```python
tree = {"S": ["A", "B"], "A": ["X"], "B": ["Y"]}
assert mcts(tree, {"X": 0.1, "Y": 0.9}, "S", 200, 7) == mcts(tree, {"X": 0.1, "Y": 0.9}, "S", 200, 7)
for bad in (({"S": ["A"]}, 0), ({}, 10)):
    try:
        mcts(bad[0], {}, "S", bad[1], 7)
    except ValueError as exc:
        assert "invalid budget/root" in str(exc)
    else:
        raise AssertionError("expected invalid budget/root")
```

Trace the loop: with an empty tree and 10 steps, the root has no children, so the guard raises. With a one-child tree and 0 steps, the budget check raises. Both raise before any sampling, so no random state is consumed and no counts are polluted.

**What this teaches.** Negative tests are as important as positive ones, and the determinism test is the most important test in this chapter: it proves the search is reproducible, which is the precondition for every other claim about it. Notice the `else` clause on the `try`: without it, a test that never raises would pass silently. The `else` turns "nothing happened" into a failure, which is exactly what a negative test must do.

</details>

### Q4 · Intermediate: plan an agent's tool calls with MCTS

**Question.** An agent must choose between two multi-step plans — a fast plan that sometimes fails and a slow plan that usually works — but the success rates are unknown. Design an MCTS search over plan prefixes, say what a rollout is, and say what breaks the design.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference design.** Let a node be a plan prefix: the sequence of tool calls made so far. The root is the empty prefix; its children are the first tool calls of each plan; deeper nodes extend the prefix by one call. A leaf is a completed plan, and its reward is 1 if the task succeeded and 0 if it failed.

A rollout is a random completion of the prefix: from the current node, pick random tool calls until the plan ends, then run it — or simulate it — and record success or failure. Backpropagation updates every prefix on the path, so a successful completion raises the value of all its prefixes at once.

What breaks it: a reward that is only known at the end of a long plan makes the signal sparse — most rollouts return 0, and the search learns slowly. A rollout that is expensive — a real tool call with latency and cost — makes each sample precious, and the budget in steps becomes a budget in money.

A stochastic environment breaks the assumption that the same prefix always leads to the same leaf: the tree is no longer deterministic, and the visit counts mix together outcomes from different worlds. In that case the search still returns a plan, but the plan is a guess about averages, not a proven optimum.

**What this teaches.** Designing a search is designing a sample: what counts as one observation, what it costs, and what it can tell you. Write those down — the rollout, the reward, the cost per sample — and check each one against the real system before trusting the plan.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that MCTS with UCB actually beats greedy selection on your trees?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze a tree suite that covers the cases in this chapter: the lab tree, the same tree with reversed rewards, a deeper tree where the good branch starts with a bad-looking first step, and a tree with a cycle to test the guard. For each tree, record the exact edge list, the reward table, the root, and the budget.

Run MCTS with UCB and greedy selection — one sample per child, then always the highest mean — on the same trees, across seeds 0, 1, 2, 3, 7, and 42, and report the returned child, the visit share of the best child, the root mean, and the number of seeds on which each method returns the optimal child.

The measured numbers from this chapter are the baseline: on the lab tree MCTS returns B at every budget from 1 to 200 steps, with B's visit share growing from 80 percent at 10 steps to 95 percent at 200 steps, and every seed from 0 to 42 returns B at 200 steps.

A claim that "UCB helps" must beat greedy on a tree where the first sample misleads — greedy locks in after two samples, while UCB revisits the losing branch at step 6 and keeps checking it — and a claim that "the budget is enough" must survive the seed sweep: if the answer changes across seeds, the budget is too small.

**Limits.** Fixed small trees establish mechanism behavior, not production performance. A rollout that is exact on a two-level tree can be meaningless on a deep tree, and a reward gap of 0.8 hides the sample complexity that dominates when the gap is 0.05. Production requires timing on realistic trees, cost measurement per rollout, and an online check that the reward signal is still informative as the environment changes. State these limits in the report, alongside the results.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

MCTS samples instead of proving: it plays out random continuations, records the rewards, and shifts its attention toward the branch that keeps winning. Each simulation has four phases — selection by UCB, expansion of an unvisited child, a random rollout to a leaf, and backpropagation of the reward up the path.

The UCB score is a mean plus an exploration bonus, $\sqrt{2 \ln N / n}$, and the bonus is what sends the search back to a losing branch at step 6, because one visit is not enough to be sure. The final choice follows the visit count, not the mean, because the count is the evidence and the mean is only an estimate.

More samples sharpen the estimate — B's visit share grows from 80 percent at 10 steps to 95 percent at 200 — but they do not change the question, and a misleading rollout misleads no matter how many samples you buy. And the search is deterministic given the seed and exactly testable, which is what makes the guarantees in this chapter worth having.

**Self-check.** Can you explain the inputs, the state, the outputs, and the termination conditions without naming a framework? Can you compute the UCB scores at step 6 by hand, and say why A wins that step? Can you write a new assertion, add it to the tests, and show it failing on an implementation that returns the child with the highest mean instead of the most visits?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 78-mcts --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into delayed rewards, exploration constants, and layered experiments. Lesson 79 turns from sampling to scheduling: the critical path, where the question is not which branch to trust but which task sets the finish time.
