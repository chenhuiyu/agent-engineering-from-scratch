# Leakage graphs and grouped evaluation splits

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Core · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lesson 33, paired evals, especially the idea that an evaluation is only as honest as its split

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have split a grouped dataset by hand and in code, and you will know exactly which groups landed where. Second pass: Sections 5–9, then re-run the worked example with a different seed and a different test fraction and watch what changes and what does not.

The mathematics in Section 8 is the reason the engineering in Sections 6 and 7 exists. Read them in that order and the formulas will feel earned rather than imposed.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A question that needs a wall, not a shuffle](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the split](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: what counts as a group?](#chapter-section-6)
- [7. From a function to a split contract](#chapter-section-7)
- [8. The mathematics of hash assignment](#chapter-section-8)
- [9. The cost of a split](#chapter-section-9)
- [10. Row, group, component, temporal](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A question that needs a wall, not a shuffle

A ticket has an original, a paraphrase and an update on different rows. How can a split stop variants of one case leaking across partitions?

![Three-panel example: One underlying ticket — Original, paraphrase, update — Give all three the same group ID / Split by row — Original in train; rewrite in test — The same case leaks across the split / Split by group — All three share a partition — Shuffling rows does not break the group](../../docs/diagrams/textbook/46-mobile-example.svg)
**Figure 46.1.** Shuffling rows does not break the group.

Imagine you build a support agent and evaluate it on a thousand past tickets. You shuffle the tickets, hold out 30% for testing, and report 94% accuracy. Your team celebrates. Then someone deploys the agent, and on genuinely new tickets it scores 71%. Nothing was mismeasured in the ordinary sense. The test set was clean, the labels were right, the code was correct. What happened is subtler: the shuffle was the bug.

Many of those thousand tickets were near-duplicates. The same customer wrote three times about the same refund. The same error message appeared in forty tickets from one outage. The same knowledge-base article was quoted, paraphrased, in a dozen different wordings. When you shuffled rows, the near-duplicates landed on both sides of the split. The model did not learn to answer new questions. It learned to recognize old ones — and the test set, full of old ones in new clothing, rewarded it for that.

This is the exact point where a random split stops being an evaluation and becomes a rehearsal. The test set is supposed to answer one question: how will this system do on cases it has never seen? A row-random split answers a different question: how will it do on cases that look like the ones it trained on? When rows share provenance — a user, a ticket, a source document — those two questions have very different answers, and the gap between them is the leakage.

The fix is not a better model. The fix is a wall: decide what a "group" is, and never let one group straddle the split. That is what this chapter builds, in thirteen lines of code and one worked split you can check by hand.

> **Key idea.** A test set measures generalization only if nothing in it was ever seen in training — including in disguise. Near-duplicates, shared users, and shared sources are all the same thing seen in training. Group the rows that share provenance, and split the groups, not the rows.

That is the whole idea. The rest of this chapter is the engineering that makes it checkable: how to assign groups deterministically, how much imbalance to expect, and how to tell a genuinely clean split from one that only looks clean.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any formula, any code, or any hash, there are five words. Learn them properly and the rest of the chapter is variations on a theme. Rush past them and every later section will feel mysterious.

### group

A group is a set of rows that share provenance: the same user, the same ticket, the same source document, or any other relation that makes them non-independent. Here a group is identified by a string, such as a ticket ID, and every row carries its group's string.

### leakage

Leakage is information from the test set reaching the model through training. The classic form is a near-duplicate: a test row that is a paraphrase, a copy, or a continuation of a training row. The model scores well on it by memory, not by generalization, and the reported accuracy is inflated.

### grouped split

A grouped split assigns whole groups to train or test, so no group appears on both sides. If two rows share a group, they share a side. The split is a property of groups, and the rows follow.

### hash assignment

Hash assignment decides a group's side by hashing a seed together with the group ID and comparing the result against the test fraction. Here the hash is SHA-256 of the JSON pair `["seed", "group"]`, the first eight bytes are read as a 64-bit number, and the group goes to test when that number, divided by $2^{64}$, is below the test fraction.

### connected component

A connected component is a set of rows linked by any chain of shared relations: if A shares a ticket with B, and B shares a source with C, then A, B, and C are one component, even though A and C share nothing directly. When several relations overlap, the component — not any single relation — is the group.

Notice what is missing from these definitions. There is no mention of a particular model, a particular dataset, or a particular training procedure. That is deliberate. Leakage is a property of a split, not of a model. You can verify all of it with a hundred groups and a pocket calculator. That is exactly what this chapter does.

Two distinctions prevent the most common confusions later. First, **grouped is not stratified**. Stratification balances a label across train and test; grouping prevents shared provenance from crossing the split. You usually want both, and they can conflict: a group that is entirely one class cannot be split without breaking the group.

Second, **deterministic is not balanced**. A hash assignment is stable and reproducible, but it balances only in expectation. With unequal group sizes, the realized test fraction can be far from the requested one, and Section 8 quantifies exactly how far.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us watch a single tiny dataset go through the whole split. One hundred groups, three rows each, 300 rows in total. The seed is `"seed"` and the test fraction is 0.3:

```python
from solution import split
rows = [(str(g), i) for g in range(100) for i in range(3)]
train, test = split(rows, "seed", .3)
```

Here is what comes back, measured by running the code:

| Quantity | Train | Test | Total |
|---|---:|---:|---:|
| Rows | 210 | 90 | 300 |
| Groups | 70 | 30 | 100 |
| Test fraction of rows | — | $90/300 = 0.3$ | — |
| Test fraction of groups | — | $30/100 = 0.3$ | — |

Every cell in this table is a real run of the code, not a prediction. The test side holds exactly 30 groups — groups 11, 12, 13, 14, 16, 18, 25, 30, 33, 34, and twenty more — and because every group has exactly three rows, 30 groups is exactly 90 rows, exactly 30% of the total.

The realized fraction matches the requested fraction exactly here. That is luck, not a guarantee: with equal-sized groups and 100 of them, the count is binomial, and Section 8 computes how far it usually lands from 30.

Now check the two properties that make this split trustworthy. First, **no group crosses the boundary**: the set of train groups and the set of test groups are disjoint, which the test in [test_lab.py](test_lab.py) asserts directly with `{g for g, _ in a} & {g for g, _ in b}` being empty. Second, **nothing is lost**: `len(a) + len(b)` is 300, the size of the input. A split that drops rows silently is worse than a leaky one, because at least a leaky split can be detected.

Third, check the property that makes a hash split usable in practice: **stability**. Reverse the input order and split again:

```python
c, d = split(reversed(rows), "seed", .3)
assert set(a) == set(c) and set(b) == set(d)
```

The assignment is identical. The hash depends on the seed and the group ID only, never on the row's position, so reordering the data, adding rows to other groups, or re-running the split tomorrow all give the same answer. The test also checks the additivity case: append a new group `("new", 1)` and split again, and every old row keeps its old side. That is the property a real evaluation pipeline needs, because data grows and a split that reshuffles on every new arrival is a split nobody can reproduce.

![Ten boxes in four colour clusters split by a brick wall into train and test sides](../../docs/diagrams/textbook/46-grouped-wall.svg)

**Figure 46.2.** Ten boxes in four groups: whole clusters sit entirely on the train side or the test side, and the cluster straddling the wall is marked with a red X.

<a name="chapter-section-4"></a>

## 4. Building the split

Here is the complete split. It is thirteen lines long, and you should read every one of them, because there is nothing else hiding behind it — no framework, no hidden state, no magic.

```python
def split(rows, seed, test_fraction):
    import hashlib, json, math
    if not isinstance(seed,str) or not math.isfinite(test_fraction) or not 0 < test_fraction < 1:
        raise ValueError("invalid split parameters")
    train,test=[],[]
    for row in rows:
        group,_ = row
        if not isinstance(group,str) or not group:
            raise ValueError("invalid group")
        key=json.dumps([seed,group],ensure_ascii=False,separators=(",",":")).encode()
        bucket=int.from_bytes(hashlib.sha256(key).digest()[:8],"big")/2**64
        (test if bucket < test_fraction else train).append(row)
    return train,test
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

The guard clause, `if not isinstance(seed,str) or not math.isfinite(test_fraction) or not 0 < test_fraction < 1`, rejects three things at once: a seed that is not a string, a non-finite test fraction, and a test fraction outside the open interval $(0, 1)$. Note the strict inequalities: a test fraction of 0 would put everything in train, and a test fraction of 1 would put everything in test, and neither is a split.

The test in [test_lab.py](test_lab.py) checks the boundary: `split([], "s", 1)` must raise `ValueError`. A split with an empty side is not a split; it is a mistake wearing a split's name.

`train,test=[],[]` initializes the two output lists. Every row will land in exactly one of them, and the loop's job is only to decide which.

Inside the loop, `group,_ = row` unpacks the row: the first element is the group ID, the second is the payload, which this function never inspects. The split cares only about provenance, never about content. That is the point of the design: the assignment must not depend on the label, the text, or anything else that could correlate with difficulty, because an assignment that depends on content can silently bias the split.

The group is validated before it is used: `if not isinstance(group,str) or not group`. The group must be a non-empty string. The test checks the empty case: `split([("", 1)], "s", .5)` must raise `ValueError`. An empty group ID is not a group; it is a missing value, and missing values that hash quietly are how leaks hide.

Then the hash. `key=json.dumps([seed,group],ensure_ascii=False,separators=(",",":")).encode()` builds a canonical byte string from the seed and the group ID. The `separators=(",",":")` matters: it removes the spaces JSON would otherwise insert, so the key is exactly `["seed","11"]` and nothing else. The `ensure_ascii=False` matters too: it keeps non-ASCII group IDs as themselves rather than escaping them, so the same group always produces the same bytes. Canonicalization is the whole game here — two spellings of the same key would assign the same group to two different sides.

`bucket=int.from_bytes(hashlib.sha256(key).digest()[:8],"big")/2**64` turns the hash into a number in $[0, 1)$. SHA-256 produces 32 bytes; the first eight are read as a big-endian 64-bit integer, and dividing by $2^{64}$ maps it into the unit interval. A cryptographic hash is used not for security but for uniformity: the output bits behave like uniform random draws, so the bucket is effectively a uniform random number in $[0, 1)$ that is fixed forever for a given seed and group. That is the trick that makes the assignment both random-looking and perfectly reproducible.

`(test if bucket < test_fraction else train).append(row)` is the decision itself. When the bucket falls below the test fraction, the row goes to test; otherwise it goes to train. Because the bucket depends only on the seed and the group, every row of the same group gets the same bucket and the same side. The group never splits. That one line is the entire guarantee of the chapter, and everything else in the function exists to make it true.

### Trying it with the worked example

Run the function on the hundred-group dataset from Section 3 and check every number against the hand computation:

```python
from solution import split
rows = [(str(g), i) for g in range(100) for i in range(3)]
a, b = split(rows, "seed", .3)
assert len(a) == 210 and len(b) == 90
assert len({g for g, _ in a}) == 70 and len({g for g, _ in b}) == 30
assert not ({g for g, _ in a} & {g for g, _ in b})
assert len(a) + len(b) == len(rows)
```

Trace the assertions by hand before you run them. There are 300 rows and the test fraction is 0.3, so the expected test size is 90 rows — and the realized size is exactly 90, because the hash happened to place exactly 30 of the 100 equal-sized groups below 0.3. The third assertion is the no-leakage guarantee: the intersection of the two group sets is empty. The fourth is conservation: no row is lost and none is duplicated. Run them with `python scripts/check.py 46-grouped-eval-splits --exercise` after implementing [exercise.py](exercise.py).

### What this code is not

This is not a leakage detector. Nothing here finds near-duplicates or shared sources for you; the groups are an input, and deciding what counts as a group is your job, covered in Sections 6 and 7. This is not a stratification tool either; it does not balance labels across the split, and a group that is entirely one class will land entirely on one side.

And this is not a production data pipeline — it has no manifest file, no versioning of the split, and no record of which seed produced which assignment. Those are procedures around the function, and Section 7 states them as rules.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A split that only works when everything goes right is a demo. The interesting part of the design is the failure exits, because an evaluation pipeline meets far more confusing inputs in production than clean ones. There are four failure modes in this chapter, and one silent danger outside the code.

**Invalid parameters.** A non-string seed, a test fraction of 1, a test fraction that is not finite — all raise `ValueError` before any row is touched. The test in [test_lab.py](test_lab.py) checks the boundary: `split([], "s", 1)` raises. The guard clause exists so that a broken caller fails loudly at the split, instead of quietly producing a train set with no test set and reporting a meaningless accuracy.

**An empty group ID.** A row whose group is `""` raises `ValueError`. The test checks exactly this: `split([("", 1)], "s", .5)` raises. An empty string is not a group; it is a missing value, and if it were allowed to hash, every row with a missing group would land on the same side together — a phantom mega-group, invisible in the data, silently correlating the split.

**A giant group.** Group sizes are unequal in real data, and the hash balances groups, not rows. Section 8 works this out in numbers, but the shape of the failure is worth seeing here. Take one group of 50 rows and ten groups of 1 row, 60 rows in total, and split with seed `"seed"` and test fraction 0.3:

```python
rows2 = [("giant", i) for i in range(50)] + [(f"g{k}", 0) for k in range(10)]
a2, b2 = split(rows2, "seed", .3)
# test holds 3 rows; the giant group landed in train
```

The test side holds 3 rows — three small groups — against an expected $0.3 \times 60 = 18$. The giant group, 50 rows, fell in train, so the realized test fraction is $3/60 = 0.05$, not 0.3. The split is still valid — no group crosses, nothing is lost — but it is not the split you asked for. A giant group makes the realized fraction a lottery, and Section 7 says what to do about it.

**A changed seed.** The seed is part of the key, so changing it reshuffles every group. That is by design — different seeds give different splits — but it means the seed is part of the evaluation's identity. Two papers that report results on "the grouped split" with different seeds are reporting results on different test sets, and their numbers are not comparable. Freeze the seed, record it with the results, and treat a changed seed as a changed experiment.

> **Common mistake.** Splitting rows and then checking for leakage afterwards. By the time you check, the model has already trained on the leaked rows, and the only fix is to retrain. The group assignment must happen before any training, any tuning, and any feature computation that touches more than one row. If your pipeline computes features before it splits, the split is already too late.

**The silent danger: the group definition is wrong.** Nothing in this chapter's code checks whether your group IDs capture the real dependence. If you group by ticket ID but the same outage produced forty tickets with different IDs, the leak survives the split untouched — and the grouped split, now certified "leak-free," makes the inflated score look even more trustworthy than the row-random one did. A wrong group definition is worse than no grouping at all, because it launders the leak. Section 6 is entirely about getting the definition right.

<a name="chapter-section-6"></a>

## 6. The hard question: what counts as a group?

So far a group has been a string in the first column. Now the question underneath it: which string? The answer decides whether the split is honest, and it is the hardest judgment in the chapter, because the real dependence is almost never a single column.

Consider three rows. A1 and A2 are two messages in the same support ticket. A2 and B1 quote the same knowledge-base article. If you group by ticket ID only, A1 and A2 stay together — good — but A2 and B1 can land on opposite sides, and the shared article leaks across the split. If you group by quoted article only, A2 and B1 stay together, but A1 can separate from A2, and the shared ticket leaks. Either single relation leaves a leak.

The correct group is the **connected component**: link every pair of rows that share any relation, and take the whole linked cluster as one group. A1 links to A2 by ticket; A2 links to B1 by article; so A1, A2, and B1 are one group, even though A1 and B1 share nothing directly. The deep dive states this as its worked counterexample, and the rule generalizes: when several relations overlap, group by connected components, because any relation you leave out is a leak you kept.

That rule has a cost, and it is worth naming honestly. Components can grow. One shared article can link hundreds of tickets; one prolific user can link thousands of rows. A component that holds half the dataset cannot be split at all — it must land entirely on one side, and then the split is no longer a 70/30 split in any meaningful sense.

When that happens, the dataset is telling you something: the dependence is so dense that no clean split exists at the granularity you wanted. The honest responses are to revise the corpus, to split at a coarser level such as time, or to state the limitation plainly and report the component sizes alongside the results.

What you must not do is quietly fall back to a row-random split and keep the grouped-split label.

There is a second judgment layered on top: **temporal splits answer a different question**. A grouped split asks "how will this do on new groups like the old ones?" A temporal split asks "how will this do on the future?" If the deployment is future data, the temporal question is the right one — but time and grouping can conflict, because a long-lived group can span the time boundary.

When they conflict, document the intended deployment question first, then choose the split that answers it, and state what the other split would have measured. A split chosen without a stated question is a number without a meaning.

![Three circles A1, A2, B1 linked by a solid line and a dashed line inside one loop](../../docs/diagrams/textbook/46-grouped-links.svg)

**Figure 46.3.** A1 and A2 share a ticket, A2 and B1 share an article, so all three rows are one component and must sit on the same side.

<a name="chapter-section-7"></a>

## 7. From a function to a split contract

You have a hash and a group definition. How do you turn them into an evaluation you can defend? There are four steps, and the order matters.

**Step 1: define the group before you look at the data.** Write down the relations that create dependence — ticket, user, source document, outage, device — and the rule for combining them into components. Do this before measuring anything, because a group definition chosen after seeing the results is a definition chosen to flatter them.

**Step 2: split once, freeze the manifest.** Run the split, then write down the assignment: the seed, the test fraction, the list of groups on each side, and the row counts. Freeze it. Every later experiment — tuning, model selection, error analysis — uses the same manifest. If the manifest changes, the results before and after it are not comparable, and the change itself must be recorded as a new experiment.

**Step 3: audit the split before training.** Check three things and report all three: no group crosses the boundary; the realized test fraction and the group-size distribution on each side; and the label balance on each side. The audit is cheap and it catches the two most common failures — a giant group that skewed the fraction, and a group definition that left a whole class on one side. An unaudited split is an assumption, and assumptions about evaluations are exactly the ones that cost the most.

**Step 4: report the split with the score.** A reported accuracy without its split is an unanchored number. Report the seed, the test fraction, the realized group and row counts, the group definition, and the audit from Step 3. If a giant component forced a compromise, say so. The reader who cannot reproduce your split cannot reproduce your result, and a result that cannot be reproduced is a story, not a measurement.

One more discipline, because it is the easiest to skip: **never tune on the test side, even for the split itself.** If the realized test fraction comes out at 0.05 instead of 0.3, the temptation is to try another seed until the fraction looks right. That is seed shopping, and it biases the test set toward the seeds whose test sides happen to be easy. If the fraction is unacceptable, fix the group sizes or the fraction — change the design, not the seed — and record the change.

<a name="chapter-section-8"></a>

## 8. The mathematics of hash assignment

Everything so far has been procedure. Now the question underneath it: how much imbalance should you expect from a hash split, and how safe is the hash itself? Both questions have exact answers, and both are worth deriving, because they decide whether a realized split is normal variation or a warning sign.

Start with the group count. Suppose there are $G$ groups and the test fraction is $f$. Each group's bucket is effectively an independent uniform draw in $[0, 1)$, so each group lands in test with probability $f$, independently of the others. The number of test groups $T$ therefore follows a binomial distribution:

$$T \sim \text{Binomial}(G, f)$$

Here $T$ is the number of groups assigned to test, $G$ is the total number of groups, $f$ is the test fraction, and $\sim$ reads as "is distributed as." The mean is $E[T] = Gf$ and the variance is $\text{Var}(T) = Gf(1 - f)$, so the standard deviation is $\sqrt{Gf(1 - f)}$.

Work it out for the chapter's numbers: $G = 100$, $f = 0.3$. The mean is $100 \times 0.3 = 30$ test groups, and the standard deviation is $\sqrt{100 \times 0.3 \times 0.7} = \sqrt{21} \approx 4.58$ groups. The realized split placed exactly 30 groups in test — dead on the mean.

A split with 25 or 35 test groups would be ordinary variation, about one standard deviation away. A split with 20 test groups would be about $(20 - 30)/4.58 \approx -2.2$ standard deviations out, unusual but not impossible. The binomial tells you where "unlucky" ends and "something is wrong" begins — and the line is further out than most people's intuition.

Now the rows. When every group has the same size $s$, the test row count is $sT$, so its standard deviation is $s\sqrt{Gf(1 - f)}$. For the chapter's dataset, $s = 3$ rows per group, so the test row count has standard deviation $3 \times 4.58 \approx 13.7$ rows around the mean of 90.

The realized 90 rows is exactly the mean again. But when group sizes differ, the variance grows: a single giant group contributes its whole size to one side or the other, and the row-count variance becomes the sum over groups of $s_g^2 f(1 - f)$, where $s_g$ is the size of group $g$.

The squared sizes are the reason one 50-row group dominates ten 1-row groups in the variance, and the reason the Section 5 example landed at 3 test rows instead of the expected 18.

Next, the hash itself. The bucket uses the first eight bytes of a SHA-256 digest, a 64-bit number. Two different groups could in principle produce the same 64-bit prefix — a collision — and then they would always land on the same side, coupled together. How likely is that? For $G$ groups, the number of pairs is $\binom{G}{2}$, and each pair collides with probability about $2^{-64}$, so the collision probability is approximately:

$$P(\text{collision}) \approx \frac{\binom{G}{2}}{2^{64}} = \frac{G(G-1)}{2^{65}}$$

Here $\binom{G}{2}$ is the number of unordered pairs of groups and $2^{64}$ is the number of possible 64-bit prefixes. For $G = 100$, that is $4950 / 2^{64} \approx 4950 / 1.84 \times 10^{19} \approx 2.7 \times 10^{-16}$ — about one chance in four quadrillion. For a million groups it is still only about $2.7 \times 10^{-8}$.

Collisions are not a practical concern at any scale this course operates at; the 64-bit prefix is far more than enough, and the eight bytes are taken because they are convenient, not because they are marginal.

![A bell curve of test-group counts with mean 30, figures at 25 and 35, and one lonely figure at 20](../../docs/diagrams/textbook/46-grouped-spread.svg)

**Figure 46.4.** Test-group counts spread around a mean of 30; counts at 25 and 35 are ordinary luck, while 20 is unusual enough to check the groups.

Now the assumptions, because they matter as much as the derivation. The binomial argument assumed the buckets are independent uniform draws. A cryptographic hash is not a random number generator, but its output bits are designed to be indistinguishable from uniform, and no test in this course will ever distinguish them.

It also assumed every group is equally likely to land in test, which is true of the hash but false of the rows when group sizes differ — the row-level fraction is a weighted quantity, and the weights are the group sizes. So the binomial is not a verdict on a real split.

Treat anyone who quotes it as one with suspicion. It is a teaching model, and its value is what it motivates: expect variation, quantify it before panicking, and check the group sizes before blaming the seed.

<a name="chapter-section-9"></a>

## 9. The cost of a split

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what a split costs — not in accuracy, but in compute, in data, and in the experiments it forecloses.

The hash itself is cheap. Splitting $N$ rows costs one SHA-256 computation per row, which is $O(N)$ time and $O(1)$ extra memory beyond the two output lists. For a million rows that is a fraction of a second, and it is paid once: the manifest is frozen, and later experiments reuse it for free. The expensive part of a grouped split is never the hash. It is the data you give up.

A grouped split removes whole groups from training, and the groups it removes are not a random sample of rows — they are entire provenances. If one user wrote half the tickets, the test side holds half the users' worth of signal, and the training side loses it. If one outage produced forty tickets, the model never trains on that outage at all.

The effective training size shrinks by more than the test fraction suggests, and the shrinkage is concentrated exactly where the data was most repetitive — which is also where the model would have learned the most cheaply. That is the honest price of an honest split: the test set is cleaner, and the training set is smaller and less redundant.

There is also an opportunity cost that is easy to miss. A frozen manifest means every experiment uses the same test set, and a test set that is reused across many experiments is gradually fitted to, even without any single act of tuning on it. Model selection across fifty variants on one frozen test set is fifty chances to get lucky.

The defense is the same as in Lesson 45: keep a separate validation split for selection, evaluate on the frozen test set rarely, and record how many times it was consulted. A split is a resource that depletes with use, and the manifest should record its consultations alongside its seed.

Notice the pattern across Sections 8 and 9. Both are the same kind of argument: a small per-group quantity, aggregated over a dataset, becomes a structural decision. The response is also the same in both cases: do not just try harder. Change the structure — define groups by components, freeze the manifest, audit before training, and budget the test set's consultations. That is what evaluation engineering is.

![A pie with one giant 50-row slice and ten 1-row slivers, the giant slice on the train plate](../../docs/diagrams/textbook/46-grouped-giant.svg)

**Figure 46.5.** One giant group of 50 rows and ten groups of 1 row each: the giant slice fills the train plate and leaves the test plate almost empty.

<a name="chapter-section-10"></a>

## 10. Row, group, component, temporal

Four ways of splitting deserve a fuller treatment now that you have seen them working, because choosing between them is the first design decision in any evaluation, and it is easy to get wrong.

A **row split** shuffles rows and holds out a fraction. It is the default in most tutorials, and it is the right choice exactly when rows are independent — when no two rows share provenance. Its weakness is the one from Section 1: when rows share anything, the test set is a rehearsal, not an evaluation.

A **group split** assigns whole groups, as this chapter does. It is the right choice when rows cluster by a known relation — a user, a ticket, a document. Its weakness is imbalance: unequal groups make the realized fraction a lottery, and giant groups can dominate the split.

A **component split** groups by connected components across several relations. It is the right choice when relations overlap and chain, so that no single column captures the dependence. Its weakness is growth: components can merge into giants that cannot be split at all, and then the honest answer is to revise the corpus or state the limitation.

A **temporal split** holds out the future. It is the right choice when the deployment is future data and drift is the question. Its weakness is conflict: long-lived groups span the time boundary, and then grouping and time pull in opposite directions.

These four compose, and the rule for choosing is simple, and it is worth memorizing:

> **Key idea.** State the deployment question first, then choose the split that answers it. New groups like the old ones means a group split. The future means a temporal split. Overlapping relations mean components. Independent rows mean a row split is fine — and if you cannot say the rows are independent, assume they are not.

The common failure is the reverse: choosing the split that is easiest to code, and then reporting the score as if it answered the deployment question. A row split on grouped data does not measure generalization. It measures memory, and it reports the memory as if it were generalization.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real money.

> **Misunderstanding 1 — "Shuffling the rows is a fair split."** No. Shuffling is fair only when rows are independent. When rows share a user, a ticket, or a source, a shuffle puts near-duplicates on both sides, and the test set rewards memory. Fairness is a property of the groups, not of the shuffle.

> **Misunderstanding 2 — "A grouped split guarantees the test fraction."** No. The hash balances groups in expectation, not in fact. With 100 groups and a test fraction of 0.3, the test group count has a standard deviation of about 4.58 groups, and with unequal group sizes the row count can land far from the target — 3 rows instead of 18 in the Section 5 example. The fraction is a request, not a promise.

> **Misunderstanding 3 — "Changing the seed until the split looks good is harmless."** No. Trying seeds until the test fraction or the score looks right is fitting the test set by seed selection. The seed is part of the experiment's identity. Freeze it, record it, and change the design — not the seed — when the split is unacceptable.

> **Misunderstanding 4 — "Grouping by one ID is enough."** No. If rows are linked by several relations, grouping by one leaves the others leaking. A1 and A2 share a ticket, A2 and B1 share an article, and only the connected component keeps all three together. Any relation you leave out is a leak you kept.

> **Misunderstanding 5 — "A clean split means the evaluation is honest."** No. A clean split is necessary, not sufficient. Thresholds fitted on the test set, model selection across fifty variants on one frozen test set, and features computed before the split can all inflate a score that the split itself did nothing wrong to protect. The split is one wall. The evaluation needs all of them.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of checking a split by hand before trusting a score.

### Q1 · Beginner: count the split

**Question.** One hundred groups, three rows each, seed `"seed"`, test fraction 0.3. How many rows and groups land in test, and what did you expect?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** There are 300 rows in total. The expected test size is $0.3 \times 300 = 90$ rows, and the expected test group count is $0.3 \times 100 = 30$ groups. Running the code gives exactly 90 test rows and exactly 30 test groups — groups 11, 12, 13, 14, 16, 18, 25, 30, 33, 34, and twenty more. Because every group has exactly three rows, 30 groups is exactly 90 rows, and the realized fractions match the requested 0.3 exactly.

**Answer.** Test holds 90 rows in 30 groups; train holds 210 rows in 70 groups. Expected and realized agree exactly here — which is luck, not a guarantee, as Q2 quantifies.

**What this teaches.** With equal-sized groups, the group fraction and the row fraction agree, and the split is easy to verify by counting. The check that matters most is not the count but the disjointness: no group appears on both sides, and no row is lost. Count first, then check the boundary, then check conservation.

</details>

### Q2 · Calculation: how far can the split wander?

**Question.** With $G = 100$ groups and test fraction $f = 0.3$, what is the standard deviation of the test group count? How unusual is a split with only 20 test groups, and what is the standard deviation of the test row count when every group has 3 rows?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The test group count is binomial with mean $Gf = 30$ and variance $Gf(1 - f) = 100 \times 0.3 \times 0.7 = 21$, so the standard deviation is $\sqrt{21} \approx 4.58$ groups. A split with 20 test groups is $(20 - 30)/4.58 \approx -2.2$ standard deviations from the mean — unusual, roughly a 2% event under a normal approximation, and a reason to check the groups rather than to panic.

With 3 rows per group, the test row count has standard deviation $3 \times 4.58 \approx 13.7$ rows around the mean of 90.

**Answer.** About 4.58 groups; 20 test groups is about 2.2 standard deviations out, roughly a 2% event; the test row count varies by about 13.7 rows.

**What this teaches.** The hash balances only in expectation, and the binomial tells you how much variation to expect before you start blaming the seed. A split that lands one standard deviation from the target is ordinary luck. A split that lands two or more away deserves an audit of the group sizes, not a new seed.

</details>

### Q3 · Coding: implement and test the split

**Question.** Implement `split(rows, seed, test_fraction)` and add tests for disjointness, conservation, order-independence, and invalid inputs.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The trick to testing "no group crosses" is a set intersection: `{g for g, _ in a} & {g for g, _ in b}` must be empty. Conservation is an arithmetic check: `len(a) + len(b) == len(rows)`. Order-independence is a stability check: split the reversed input with the same seed and assert the two sides are the same sets.

Invalid inputs use `assertRaises`: an empty group ID and a test fraction of 1 must both raise `ValueError`. The empty-group case is the subtle one: an empty string would otherwise hash quietly and couple every missing-group row onto the same side.

```python
def split(rows, seed, test_fraction):
    import hashlib, json, math
    if not isinstance(seed, str) or not math.isfinite(test_fraction) or not 0 < test_fraction < 1:
        raise ValueError("invalid split parameters")
    train, test = [], []
    for row in rows:
        group, _ = row
        if not isinstance(group, str) or not group:
            raise ValueError("invalid group")
        key = json.dumps([seed, group], ensure_ascii=False, separators=(",", ":")).encode()
        bucket = int.from_bytes(hashlib.sha256(key).digest()[:8], "big") / 2**64
        (test if bucket < test_fraction else train).append(row)
    return train, test
```

Trace the canonicalization: the key for group `"11"` with seed `"seed"` is exactly the bytes of `["seed","11"]`, with no spaces, because `separators=(",",":")` removes them. Two spellings of the same key would assign the same group to two different sides, so the canonical form is load-bearing, not cosmetic. The tests for all of this are in [test_lab.py](test_lab.py); run them with `python scripts/check.py 46-grouped-eval-splits --exercise`.

**What this teaches.** Negative tests are as important as positive ones, and a split's contract is a set of invariants — disjointness, conservation, stability — each of which can be asserted directly. Notice the strict type check on the group ID: a split that accepts empty strings will silently couple every missing-group row together, and the coupling will look like an ordinary hash outcome.

</details>

### Q4 · Intermediate: tame a giant group

**Question.** One group has 50 rows and ten groups have 1 row each; the test fraction is 0.3. What does the split actually produce, what would happen if the giant group landed in test, and what do you do about it?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference design.** Running the code with seed `"seed"` puts the giant group in train and leaves 3 rows in test — three small groups — against an expected $0.3 \times 60 = 18$ rows, a realized test fraction of $3/60 = 0.05$. If the giant group had landed in test instead, which happens with probability 0.3, the test side would hold about $50 + 0.3 \times 10 = 53$ rows, nearly three times the intended size, and the training side would lose almost all of its most repetitive signal.

Both outcomes are valid splits — no group crosses, nothing is lost — but neither is the split you asked for. The design fix is to change the design, not the seed: cap the influence of giant groups by splitting them internally on a second key such as time, or by down-sampling them before the split, or by accepting the imbalance and reporting the realized group and row counts alongside the score.

What you must not do is try seeds until the giant group lands where you want it; that is seed shopping, and it biases the test set.

**Limits.** The numbers in this question are a real run of the code on a constructed 60-row dataset, not a production measurement. In real data, giant groups are usually the symptom of a group definition that is too coarse — one user, one outage, one template — and the right fix is often to refine the definition rather than to patch the split.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that a grouped split gives a more honest evaluation than a row-random split?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze a dataset with known near-duplicate groups — paraphrases of the same ticket, messages from the same user, rows quoting the same source. Build two splits of the same data with the same test fraction: a row-random split and a grouped split with a frozen seed and manifest.

Train the same memorizing baseline on both training sides — a model that can memorize training rows, such as a nearest-neighbor lookup over the training text — and evaluate it on both test sides. Report the accuracy gap between the two test sets, the group and row counts on each side, the cross-split overlap (which must be zero for the grouped split), the label balance on each side, and the realized test fraction.

Then repeat with a model that cannot memorize, and show that its gap is small: the gap measures the leakage, not the model. Record the seed, the manifest, and the group definition with the results.

For stochastic models, record model versions and seeds, and use paired comparisons on the same groups, so the comparison measures the split rather than the luck of a particular sample. Prefer the grouped split whenever the deployment question is about new groups, and keep a separate validation split for model selection so the frozen test set is consulted rarely.

**Limits.** This design is a reference experiment, not a claim that it was run. The numbers in this chapter come from a 300-row constructed dataset and the code in [solution.py](solution.py), not from a live model evaluation. A grouped split that works on a frozen corpus can still fail on live data if the group definition misses a relation — a shared template, a shared device, a shared outage — and the failure will look like a clean evaluation right up until deployment.

Production requires monitoring the live accuracy against the evaluated accuracy and investigating the gap — none of which a frozen split can provide. State these limits in the report, alongside the results.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

A test set measures generalization only if nothing in it was ever seen in training, including in disguise, so rows that share provenance must be grouped and the groups split, not the rows. Hash assignment — SHA-256 of the seed and group ID, the first eight bytes mapped into $[0, 1)$ — makes the split deterministic, order-independent, and stable when new groups arrive.

On a hundred groups of three rows with seed `"seed"` and test fraction 0.3, the split lands exactly on 30 test groups and 90 test rows, but the count is binomial with a standard deviation of about 4.58 groups, so variation is expected and only large deviations deserve an audit.

Giant groups break the row fraction — 3 test rows instead of 18 in the worked example — and the fix is to change the design, never to shop for seeds. When relations overlap and chain, the group is the connected component, and when a component grows too large to split, the honest answer is to revise the corpus or state the limitation.

And a clean split is necessary but not sufficient: thresholds fitted on the test set, features computed before the split, and fifty model variants selected on one frozen test set can all inflate a score the split did nothing wrong to protect.

**Self-check.** Can you split a grouped dataset by hand, and state which groups land in test without running the code? Can you explain why reversing the input order changes nothing, and why adding a new group changes nothing for the old ones? Can you derive the binomial standard deviation for a split, and say when a realized fraction is ordinary luck and when it deserves an audit?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 46-grouped-eval-splits --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into leakage graphs, component splits, and a layered research experiment. Lesson 47 turns from evaluation splits to the mathematics of returns — the point where the data is finally clean enough to learn from.
