# Byte-pair encoding: one merge step

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Core · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lessons 01–04, especially LLM foundations (Lesson 04)

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have counted weighted pairs by hand and in code, and you will know exactly why an overlapping pair merges only once per pass. Second pass: Sections 5–9, then change one variable at a time in the merge chain and watch the vocabulary grow.

The mathematics in Sections 6 and 8 is the reason the code in Section 4 looks the way it does. Read them in that order and the tie-break will feel earned rather than arbitrary.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A question that needs a vocabulary](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the merge step](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: why does the count say two but the merge do one?](#chapter-section-6)
- [7. From code to the merge list](#chapter-section-7)
- [8. The mathematics of weighted counting](#chapter-section-8)
- [9. The cost of rescanning the corpus](#chapter-section-9)
- [10. BPE, characters, and whole words](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A question that needs a vocabulary

A word appears three times in training. Should the byte pairs inside it be counted only once?

![Three-panel example: Count the common word — ab occurs 3 times — Add three counts for (a,b) / Count the rarer word — ac occurs once — Add one count for (a,c) / Apply one merge — Merge (a,b) first — ac contains no matching pair](../../docs/diagrams/textbook/65-mobile-example.svg)
**Figure 65.1.** ac contains no matching pair.

Imagine you build a language model and you must decide what its tokens are. Characters are the obvious choice: 26 letters, a handful of punctuation marks, and every word is just a string of characters. But characters make sequences very long. The word `newest` is six characters, six tokens, six steps of generation for one word. And characters know nothing about the structure of words: the fact that `new` and `est` are meaningful pieces is invisible to them.

Whole words are the other extreme. A vocabulary of whole words can represent `newest` in one token, but it can never represent a word it has never seen. A new name, a typo, a word in another language — all of them are out of vocabulary, and the model has nothing to say about them. Worse, the vocabulary grows with the corpus: every rare word costs a slot, and most slots are barely used.

Byte-pair encoding, BPE, is the middle path. Start with single characters. Find the most frequent adjacent pair, merge it into a new symbol, and repeat. Frequent pieces become single tokens — `new` becomes one token instead of three characters — while rare words still fall back to characters, so nothing is ever out of vocabulary. The vocabulary is learned from the data, not fixed in advance, and its size is a choice: stop merging whenever you like.

> **Key idea.** Do not choose the vocabulary in advance. Learn it: repeatedly merge the most frequent adjacent pair, and stop when the vocabulary is the size you want. If you remember one sentence from this chapter, remember that one.

This chapter studies one step of that process: a single merge. It is the smallest unit of BPE, but every part of the real algorithm is already visible in it — the weighted pair count, the deterministic tie-break, the non-overlapping left-to-right replacement, and the terminal case where nothing is left to merge.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any formula, there are five ideas. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and the merge will look like a trick.

### corpus

A corpus is a mapping from words to counts. Here a word is a tuple of symbols, such as `("a", "b")`, and a count is a positive integer saying how many times that word occurs. In symbols, the corpus is a dictionary $\{w: n_w\}$, where $w$ is a word and $n_w$ is its count. The corpus `{("a", "b"): 3, ("a", "c"): 1}` means the word `ab` occurs 3 times and the word `ac` occurs once.

### pair count

The pair count of an adjacent pair $(x, y)$ is the total number of times $x$ is immediately followed by $y$, weighted by word frequency. In symbols, $c(x, y) = \sum_w n_w \cdot \text{occ}_w(x, y)$, where $w$ ranges over the words in the corpus, $n_w$ is the count of word $w$, and $\text{occ}_w(x, y)$ is the number of occurrences of the adjacent pair $(x, y)$ inside word $w$. A pair that occurs twice in a word with count $3$ contributes $2 \times 3 = 6$ to its pair count.

### merge

A merge replaces every non-overlapping occurrence of the winning pair $(x, y)$ with the single new symbol $xy$, scanning each word once from left to right. Here $xy$ is the concatenation of $x$ and $y$ — the two strings joined together, so merging `("a", "b")` produces the symbol `"ab"` — and non-overlapping means that once two symbols are merged, the scan moves past both of them and never reuses either one in the same pass.

### tie-break

The tie-break is the rule that decides the winner when two pairs have the same count. In this chapter the winner is the pair with the largest count, and among pairs tied on count, the lexicographically smallest pair — the one that comes first in dictionary order. Here lexicographic order compares tuples element by element, so `("a", "b")` beats `("a", "c")` because `"b"` comes before `"c"`. The tie-break exists so that training is deterministic: the same corpus always learns the same merges in the same order.

### vocabulary

The vocabulary is the set of symbols the tokenizer may emit. Here it starts as the set of single characters appearing in the corpus, and each merge adds exactly one new symbol: the merged pair. After $M$ merges, the vocabulary has $|V_0| + M$ symbols, where $|V_0|$ is the number of distinct starting characters and $M$ is the number of merges performed. The vocabulary grows by one per merge, never more, never less.

Notice what is missing from these definitions. There is no byte-level alphabet, no Unicode pretokenizer, no encoder that applies the learned merges to new text. That is deliberate. This chapter isolates one component — a single training step on symbol tuples — and studies it until it is boring. A full tokenizer adds an encoder that replays the learned merges in order, and Section 10 says exactly where that encoder plugs in.

One more distinction, because it prevents a common confusion later: a merge step **trains** the vocabulary; it does not **encode** new text. Training counts pairs in the corpus and picks a winner. Encoding takes a fresh word and applies the learned merges in the order they were learned. The two operations share the merge list but run in opposite directions: training builds the list, encoding replays it. Confusing them is how people apply merges in the wrong order and get a different tokenization from the one they trained.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us count pairs by hand for a small corpus. Take the corpus `{("a", "b"): 3, ("a", "c"): 1}`, where the word `("a", "b")` occurs 3 times and the word `("a", "c")` occurs once. Work through each pair slowly, because every later section refers back to this table.

**Pair `("a", "b")`.** It occurs once inside the word `("a", "b")`, and that word has count $3$, so it contributes $1 \times 3 = 3$. It does not occur inside `("a", "c")`. So $c(\text{"a"}, \text{"b"}) = 3$.

**Pair `("a", "c")`.** It occurs once inside the word `("a", "c")`, and that word has count $1$, so it contributes $1 \times 1 = 1$. It does not occur inside `("a", "b")`. So $c(\text{"a"}, \text{"c"}) = 1$.

The winner is `("a", "b")`, with count $3$ against $1$. There is no tie to break.

Now merge it. In the word `("a", "b")`, the pair `("a", "b")` occurs once, and merging it produces the single symbol `"ab"`, so the word becomes `("ab",)` with count $3$. In the word `("a", "c")`, the pair does not occur, so the word is unchanged: `("a", "c")` with count $1$. The merge step returns the pair `("a", "b")` and the new corpus `{("ab",): 3, ("a", "c"): 1}`.

| Word | Count $n_w$ | Pairs inside | Contribution |
|---|---|---|---|
| `("a", "b")` | 3 | `("a", "b")` once | $c(\text{"a"}, \text{"b"}) += 3$ |
| `("a", "c")` | 1 | `("a", "c")` once | $c(\text{"a"}, \text{"c"}) += 1$ |

Three things in this table deserve attention.

First, **counts are weighted by word frequency**. The pair `("a", "b")` occurs once per word, exactly like `("a", "c")`, but its word is three times as frequent, so its pair count is three times as large. An unweighted count would call the two pairs equal. The weighting is what makes BPE learn the pieces of frequent words first.

Second, **the merge replaces the pair everywhere it occurs, in one pass**. All three copies of `("a", "b")` become `("ab",)` at once. A merge step is a corpus-wide operation, not a single-word edit.

Third, **the merged symbol is a new symbol, not a new word**. After the merge, the corpus contains the symbol `"ab"` alongside the symbols `"a"` and `"c"`. The vocabulary has grown by one: from the starting symbols `{"a", "b", "c"}` to `{"a", "b", "c", "ab"}`. The symbol `"b"` is still in the vocabulary, and it can still appear in other words — merging does not delete the pieces.

### The overlap case, worked by hand

Now the case that trips people up. Take the corpus `{("a", "a", "a"): 1}`: one word, three `a` symbols, count $1$. The pair `("a", "a")` occurs at positions $0$– $1$ and at positions $1$– $2$, so $\text{occ}_w(\text{"a"}, \text{"a"}) = 2$ and the pair count is $c(\text{"a"}, \text{"a"}) = 2 \times 1 = 2$.

But the merge produces `("aa", "a")`, not `("aaa",)`. Here is why. The scan moves left to right: at position $0$ it sees the pair `("a", "a")`, merges it into `"aa"`, and advances by two positions, landing on position $2$. The symbol at position $2$ is the last `a`, and there is nothing after it to pair with, so it stays as `"a"`.

The two occurrences of the pair overlap — they share the middle `a` — and one `a` cannot be merged twice in the same pass. The pair count said $2$; the number of merges performed is $1$.

![Three a tiles: the first two merge, the second pair is blocked](../../docs/diagrams/textbook/65-overlap-merge.svg)
**Figure 65.2.** In (a, a, a) the pair (a, a) occurs twice, but the middle a is spent by the first merge, so only one merge happens.

That gap between the count and the merges is the most important detail in this chapter. The count measures how often the pair occurs; the merge measures how often it can be replaced without overlapping. For a pair like `("a", "b")` in `("a", "b", "a", "b")`, the occurrences do not overlap, so both merge: the word becomes `("ab", "ab")`. For `("a", "a")` in `("a", "a", "a")`, they do overlap, so only one merges. Section 6 derives the general rule.

### A longer chain, worked by hand

One merge is a step; a vocabulary is a chain. Take the corpus `{("l", "o", "w"): 5, ("l", "o", "w", "e", "r"): 2, ("n", "e", "w", "e", "s", "t"): 6}`: the words `low` five times, `lower` twice, and `newest` six times. The starting symbols are `{"l", "o", "w", "e", "r", "n", "s", "t"}`, eight in total. Here is what four merge steps do, with the pair counts verified against the code:

**Step 1.** Count every adjacent pair. The pair `("w", "e")` occurs once in `lower` (count $2$) and once in `newest` (count $6$), so $c(\text{"w"}, \text{"e"}) = 2 + 6 = 8$. The nearest rivals are `("n", "e")` and `("e", "w")`, each $6$, from `newest` alone. The winner is `("w", "e")` with $8$. After merging, the corpus is `{("l", "o", "w"): 5, ("l", "o", "we", "r"): 2, ("n", "e", "we", "s", "t"): 6}`.

**Step 2.** Now `("l", "o")` occurs in `low` (count $5$) and in `lower` (count $2$), so $c(\text{"l"}, \text{"o"}) = 5 + 2 = 7$, which beats every other pair. After merging, the corpus is `{("lo", "w"): 5, ("lo", "we", "r"): 2, ("n", "e", "we", "s", "t"): 6}`.

**Step 3.** Three pairs tie at $6$: `("e", "we")`, `("n", "e")`, and `("we", "s")`, all from `newest`. The tie-break picks the lexicographically smallest, `("e", "we")`, because `"e"` comes before `"n"` and `"we"`. After merging, the corpus is `{("lo", "w"): 5, ("lo", "we", "r"): 2, ("n", "ewe", "s", "t"): 6}`.

**Step 4.** Three pairs tie at $6$ again: `("ewe", "s")`, `("n", "ewe")`, and `("s", "t")`. The lexicographically smallest is `("ewe", "s")`, because `"ewe"` comes before `"n"` and `"s"`. After merging, the corpus is `{("lo", "w"): 5, ("lo", "we", "r"): 2, ("n", "ewes", "t"): 6}`.

After four merges the vocabulary has $8 + 4 = 12$ symbols. The weighted token count has fallen from $61$ to $34$: `low` went from $3$ symbols to $2$ (`"lo"`, `"w"`), and `newest` went from $6$ symbols to $3$ (`"n"`, `"ewes"`, `"t"`). The compression ratio is $34 / 61 \approx 0.557$ — the corpus is now about 56% of its original token count, and every word is still exactly representable. That is the whole point of BPE in one number.

<a name="chapter-section-4"></a>

## 4. Building the merge step

Here is the complete teaching implementation. It is eighteen lines long, and you should read every one of them, because there is nothing else hiding behind it — no encoder, no byte alphabet, no hidden state.

```python
def merge_step(corpus):
    from collections import Counter
    pairs = Counter()
    for word, n in corpus.items():
        if type(n) is not int or n < 1:
            raise ValueError("invalid count")
        for p in zip(word, word[1:]):
            pairs[p] += n
    if not pairs:
        return None, dict(corpus)
    pair = min(pairs, key=lambda p: (-pairs[p], p))
    result = Counter()
    for word, n in corpus.items():
        out = []
        i = 0
        while i < len(word):
            if tuple(word[i:i + 2]) == pair:
                out.append("".join(pair))
                i += 2
            else:
                out.append(word[i])
                i += 1
        result[tuple(out)] += n
    return pair, dict(result)
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

`pairs = Counter()` creates the pair-count table. A `Counter` is a dictionary that defaults missing keys to zero, so `pairs[p] += n` works even the first time a pair is seen.

The first loop counts. For each word and its count `n`, the guard `if type(n) is not int or n < 1: raise ValueError("invalid count")` rejects counts that are not positive integers. Here `type(n) is not int` rejects booleans and floats alike — in Python, `True` is an instance of `int`, but its type is `bool`, so the strict type check rejects it — and `n < 1` rejects zero and negative counts.

A count of zero would mean a word that occurs zero times, which should not be in the corpus at all; a negative count is meaningless. The guard exists so that a corrupted corpus fails loudly instead of silently producing a wrong winner.

The counting itself is one line: `for p in zip(word, word[1:]): pairs[p] += n`. Here `zip(word, word[1:])` pairs each symbol with the one after it, so a word of length $k$ contributes $k - 1$ pairs, and each contribution is weighted by the word count $n$. That is the formula $c(x, y) = \sum_w n_w \cdot \text{occ}_w(x, y)$ from Section 2, computed directly.

Note that overlapping occurrences are counted separately here: in `("a", "a", "a")`, `zip` yields `("a", "a")` twice, so the pair count is $2$, exactly as Section 3 computed by hand. Counting and merging disagree about overlaps on purpose — the count counts occurrences, the merge replaces non-overlapping ones.

`if not pairs: return None, dict(corpus)` is the terminal case. When the corpus has no adjacent pairs at all — every word is a single symbol — there is nothing to merge. The function returns `None` as the pair and an unchanged copy of the corpus. Here `None` is the signal "no merge happened", and `dict(corpus)` is a copy, so the caller cannot mutate the original by accident.

`pair = min(pairs, key=lambda p: (-pairs[p], p))` picks the winner. Read the key carefully: for each pair `p`, the key is the tuple `(-pairs[p], p)`, where `-pairs[p]` is the negated count and `p` is the pair itself. Taking the minimum of these keys picks the largest count first, because negating reverses the order, and among pairs with equal counts it picks the lexicographically smallest pair, because tuples compare element by element. That is the tie-break from Section 2, expressed as one expression: maximum count, lexicographically smallest pair.

The second loop merges. For each word, it scans left to right with an index `i`. At each position it checks `tuple(word[i:i + 2]) == pair`: the two symbols starting at `i`, compared against the winning pair. If they match, it appends `"".join(pair)` — the two symbols concatenated into one new symbol — and advances by two, `i += 2`.

If they do not match, it appends the single symbol `word[i]` and advances by one, `i += 1`. The `i += 2` is the non-overlap rule in code: after a merge, the scan jumps past both consumed symbols, so the second symbol can never be reused in the same pass. That is why `("a", "a", "a")` becomes `("aa", "a")` and not `("aaa",)`.

Finally, `result[tuple(out)] += n` accumulates the merged word with its original count, and `return pair, dict(result)` hands back the winning pair and the new corpus. Note that two different words can merge into the same tuple — for example, if the corpus already contained `("ab",)` as a word — and the `Counter` adds their counts together. The return value is a pair: the merge that was performed, and the corpus that results from it.

### Trying it with the three cases

Run the three cases from Section 3 through the function and check that the answers match your hand computation:

```python
assert merge_step({("a", "b"): 3, ("a", "c"): 1}) == (("a", "b"), {("ab",): 3, ("a", "c"): 1})
assert merge_step({("a", "a", "a"): 1}) == (("a", "a"), {("aa", "a"): 1})
assert merge_step({("a",): 1}) == (None, {("a",): 1})
```

These assertions are the contract, written as checks. If your implementation in [exercise.py](exercise.py) passes them, it agrees with the hand computation. Run them with `python scripts/check.py 65-bpe --exercise`. The test file [test_lab.py](test_lab.py) checks the first two rows plus the terminal case.

### Two more cases worth tracing by hand

First, a weighted contest where the winner is decided by frequency, not by occurrences per word: `merge_step({("a", "b", "a", "b"): 2, ("a", "c"): 3})` returns `(("a", "b"), {("ab", "ab"): 2, ("a", "c"): 3})`. Here `("a", "b")` occurs twice inside the first word and that word has count $2$, so $c(\text{"a"}, \text{"b"}) = 2 \times 2 = 4$; `("a", "c")` has count $3$; `("b", "a")` has count $2$.

The winner is `("a", "b")` with $4$, and both of its occurrences merge because they do not overlap: `("a", "b", "a", "b")` becomes `("ab", "ab")`. Run it and confirm.

Second, a pure tie: `merge_step({("a", "b"): 1, ("a", "c"): 1})` returns `(("a", "b"), {("ab",): 1, ("a", "c"): 1})`. Both pairs have count $1$, and the tie-break picks `("a", "b")` because `"b"` comes before `"c"` lexicographically. If your implementation picked `("a", "c")` instead — for example by taking the maximum over counts with an unstable order — this is the case that catches it.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A merge step that only works when the inputs are clean is a demo. The interesting part of the design is the failure modes, because a training corpus meets far more confusing inputs in production than clean ones. There are four failure modes in this chapter, and one silent danger outside the code.

**Invalid counts.** A count that is not a positive integer raises `ValueError` before any pair is counted. Here a count of $0$ would mean a word that occurs zero times, a negative count is meaningless, and a float count such as $2.5$ would silently corrupt the weighting — a pair weighted by $2.5$ is not a count of anything.

The guard clause exists so that a broken corpus fails loudly at the merge step, instead of quietly training a vocabulary on garbage. The test file does not check this case directly, so add one of your own: `merge_step({("a", "b"): 0})` must raise `ValueError`.

**The terminal case is not an error.** When every word is a single symbol, the function returns `(None, dict(corpus))` — no merge, corpus unchanged. Here `None` is a value, not a failure: it means the vocabulary is fully merged for this corpus, and the training loop should stop. A training loop that treats `None` as an error will crash on a corpus that is already maximally compressed; a loop that ignores `None` and keeps calling will spin forever, returning the same corpus each time. The correct loop checks for `None` and stops.

**Overlapping pairs merge once, not twice.** The pair count for `("a", "a")` in `("a", "a", "a")` is $2$, but the merge performs one replacement. If you expected two, you confused counting with merging. The code is correct and the expectation is wrong — but the confusion is so common that it deserves a test of its own, which is exactly what [test_lab.py](test_lab.py) checks: `merge_step({("a", "a", "a"): 1})` must return `("a", "a")` with the corpus `{("aa", "a"): 1}`, not `{("aaa",): 1}`.

**Merges never cross word boundaries.** In this teaching variant, each word is merged independently, and a pair is only counted inside a single word. The pair `("w", "e")` in `lower` and the pair `("n", "e")` in `newest` never combine across the space between the words, because there is no space in the corpus representation at all — the corpus is a mapping from words to counts, and words are separate tuples.

A real tokenizer must decide explicitly where word boundaries are, usually with a pretokenizer that splits text before BPE runs. If that splitting is wrong — if it glues two words together or splits one word in half — the learned merges will be wrong in a way no merge-step test can catch, because the error is in the input, not in the merge.

> **Common mistake.** Treating the pair count as the number of merges. The count says how often the pair occurs; the merge count says how often it can be replaced without overlapping. For non-overlapping pairs the two agree, which is the common case and the reason the mistake survives so long. For overlapping pairs they differ, and the difference is the whole content of Section 3's overlap case.

**The silent danger: the tie-break is a choice, not a law.** Nothing in the mathematics forces the lexicographically smallest pair to win a tie. Another implementation could pick the largest pair, or the first pair seen, or a random one, and still be a valid BPE trainer — it would just learn a different vocabulary.

The danger is inconsistency: if training uses one tie-break and encoding assumes another, the encoder replays the merges in a different order and produces a different tokenization from the one that was trained. The tie-break must be written down, tested, and shared between training and encoding. This chapter's rule — largest count, then lexicographically smallest pair — is a convention. Conventions only work when everyone follows the same one.

<a name="chapter-section-6"></a>

## 6. The hard question: why does the count say two but the merge do one?

So far we have used the rule. Now let us derive it, because the derivation is where the overlap stops looking like a bug and starts looking like a definition.

Fix a word $w$ of length $k$ and a pair $(x, y)$. The occurrences of the pair in $w$ are the positions $i$ where $w[i] = x$ and $w[i+1] = y$. Here $w[i]$ is the symbol at position $i$, and an occurrence is a starting position, not a pair of symbols. The count $\text{occ}_w(x, y)$ is the number of such positions. For $w = (\text{"a"}, \text{"a"}, \text{"a"})$ and the pair $(\text{"a"}, \text{"a"})$, the occurrences are positions $0$ and $1$, so $\text{occ}_w = 2$.

A merge is a set of occurrences that can be replaced simultaneously. Two occurrences at positions $i$ and $j$ conflict when they share a symbol: that happens exactly when $|i - j| = 1$, because occurrence $i$ uses positions $i$ and $i+1$, and occurrence $j$ uses $j$ and $j+1$, and these two pairs of positions overlap exactly when the starting positions differ by one.

Occurrences that start two or more positions apart never conflict. So the merge problem for one word is: choose as many occurrences as possible such that no two chosen positions differ by one.

The left-to-right scan solves this greedily, and the greedy choice is optimal here. Scan from the left; whenever an occurrence starts at the current position, take it and jump two positions forward; otherwise move one position forward. For the overlapping occurrences at positions $0$ and $1$ in `("a", "a", "a")`, the scan takes position $0$ and jumps to position $2$, where no occurrence starts.

One merge. For the non-overlapping occurrences at positions $0$ and $2$ in `("a", "b", "a", "b")`, the scan takes position $0$, jumps to $2$, and takes position $2$ as well. Two merges.

Why is the greedy choice optimal? Because taking the leftmost available occurrence can never hurt: it blocks at most one later occurrence — the one starting one position later — and any solution that skips the leftmost occurrence in favor of a later one can be transformed into a solution that takes the leftmost instead without losing count.

This is the standard exchange argument for interval scheduling, and the occurrences here are intervals of length two on a line. The scan is not an approximation. It finds the maximum number of non-overlapping occurrences, and it finds it in one pass.

There is a second consequence worth stating plainly. The number of merges in a word is at most $\lfloor k / 2 \rfloor$, where $k$ is the word length and $\lfloor \cdot \rfloor$ is the floor function, the greatest integer less than or equal to its argument. A word of length $3$ merges at most once; a word of length $4$ at most twice.

The pair count has no such bound: in `("a", "a", "a", "a")`, the pair `("a", "a")` occurs $3$ times, but at most $2$ merges happen. The count and the merge count diverge exactly when occurrences overlap, and the divergence grows with repetition — which is why the most repetitive words in a corpus are the ones where the distinction matters most.

![Four a tiles packed into two merges; a merge over tiles 2-3 is forbidden](../../docs/diagrams/textbook/65-packing.svg)
**Figure 65.3.** Four a's pack at most two merges: positions 1–2 and 3–4. A merge covering 2–3 would reuse a tile and is forbidden.

One more consequence deserves a line of its own. The merge is deterministic given the winning pair: the same word always merges the same way, because the scan always moves left to right and always jumps two after a merge. There is no choice to make during the scan, and therefore no randomness to control.

The only choices in a merge step are which pair wins — decided by the count and the tie-break — and the scan itself is forced. That determinism is what makes the vocabulary reproducible, and reproducibility is what makes the encoder's replay possible.

<a name="chapter-section-7"></a>

## 7. From code to the merge list

Up to now we have talked about one merge step. It is useful to step back and describe a whole training run as a list, because the list is the artifact that training produces and encoding consumes.

Run `merge_step` repeatedly. Each call returns a winning pair and a new corpus. Collect the pairs in order: $m_1, m_2, m_3, \ldots, m_M$, where $m_i$ is the pair merged at step $i$ and $M$ is the total number of merges. Here the list $[m_1, \ldots, m_M]$ is the merge list, and it is the entire learned vocabulary in compressed form: the starting symbols plus this list determine every token the tokenizer can ever produce.

For the chain in Section 3, the merge list begins $[(\text{"w"}, \text{"e"}), (\text{"l"}, \text{"o"}), (\text{"e"}, \text{"we"}), (\text{"ewe"}, \text{"s"})]$, and the vocabulary after four steps is the eight starting symbols plus these four merged symbols.

The order of the list is load-bearing. To encode a new word, the encoder starts from its characters and applies the merges in the order they were learned: first merge every occurrence of $m_1$, then every occurrence of $m_2$, and so on. Applying them in a different order gives a different tokenization.

Consider the word `newest` after the four merges of Section 3: applying the list in order gives `("n", "ewes", "t")`, three tokens. Applying the merges in reverse order would try to merge `("ewe", "s")` before `("w", "e")` exists, and the symbol `"ewe"` would never form. The list is a program, and its order is its semantics.

The merge list also explains why BPE training and BPE encoding are different costs. Training rescans the whole corpus at every step: each step counts all pairs in all words, which is the $48$ pair slots of Section 3's starting corpus, and then merges. Encoding a single word applies $M$ merges to one word, which costs at most $M$ passes over that word.

Training is corpus-wide and repeated; encoding is word-local and ordered. A production trainer avoids rescanning everything by updating pair counts incrementally — only the words containing the merged pair change — but the merge list it produces is identical to the naive rescan's list, as long as the tie-break is the same. The optimization changes the cost, not the result.

A merge list has a natural stopping rule. Each merge reduces the token count of the corpus, but by less and less: the first merges capture the most frequent pieces, and later merges capture rarer ones. The compression ratio after four merges in Section 3 is $34 / 61 \approx 0.557$.

A fifth merge would win a smaller count and save fewer tokens. There is no formula that says when to stop — the vocabulary size is a design choice, traded against sequence length, model size, and the cost of a large embedding table. What the merge list gives you is the ability to stop anywhere: the list is a prefix-closed artifact, and any prefix of it is a valid smaller vocabulary.

<a name="chapter-section-8"></a>

## 8. The mathematics of weighted counting

Everything so far has been about one corpus. Now step back and derive the counting formula from the beginning, because the derivation shows where each piece comes from — and where the guarantees stop.

Start with the corpus as a distribution over words. The total weighted token count is $T = \sum_w n_w \cdot |w|$, where $w$ ranges over the words, $n_w$ is the count of word $w$, and $|w|$ is the length of word $w$ in symbols. For the Section 3 chain corpus, $T = 5 \times 3 + 2 \times 5 + 6 \times 6 = 15 + 10 + 36 = 61$ weighted tokens.

Here $15$ is the contribution of `low`, $10$ is the contribution of `lower`, and $36$ is the contribution of `newest`. The total number of adjacent pair slots — the positions where a pair can occur — is $P = \sum_w n_w \cdot (|w| - 1)$, which is $5 \times 2 + 2 \times 4 + 6 \times 5 = 10 + 8 + 30 = 48$.

Each pair slot holds exactly one pair, so the pair counts over all pairs sum to $48$: $\sum_{(x, y)} c(x, y) = P = 48$. That identity is a check on any implementation: if your pair counts sum to anything other than the number of pair slots, the counting is wrong.

Now the winner. The winning pair is the argmax of the pair counts, with ties broken lexicographically: $(x^*, y^*) = \arg\min_{(x, y)} (-c(x, y), (x, y))$, where $c(x, y)$ is the pair count and the minimum is taken over all pairs with nonzero count. Here $\arg\min$ means "the argument that minimizes", and the key $(-c(x, y), (x, y))$ is a pair whose first element is the negated count and whose second element is the pair itself.

Minimizing the negated count maximizes the count; minimizing the pair itself, among equal counts, picks the lexicographically smallest. That is the code's `min(pairs, key=lambda p: (-pairs[p], p))`, written as mathematics.

Next, what does a merge do to the token count? Merging the pair $(x, y)$ replaces two symbols with one wherever it merges, so each individual merge reduces the token count of its word by exactly one. If the pair merges $K$ times across the corpus — counting non-overlapping occurrences, weighted by word frequency — then the total token count falls by exactly $K$: $T' = T - K$, where $T$ is the token count before the merge and $T'$ is the token count after it.

For the first merge of the chain, the pair `("w", "e")` merges once in `lower` (count $2$) and once in `newest` (count $6$), so $K = 2 + 6 = 8$, and the token count falls from $61$ to $53$. Check it: after step 1 the corpus is `{("l", "o", "w"): 5, ("l", "o", "we", "r"): 2, ("n", "e", "we", "s", "t"): 6}`, whose weighted token count is $5 \times 3 + 2 \times 4 + 6 \times 5 = 15 + 8 + 30 = 53$. The arithmetic closes.

That identity gives the greedy algorithm its justification. At each step, BPE merges the pair with the largest pair count — but the token reduction is $K$, the number of non-overlapping merges, not the pair count $c(x, y)$. For non-overlapping pairs, $K = c(x, y)$, and the most frequent pair is also the most compressive.

For overlapping pairs, $K < c(x, y)$, and the most frequent pair may not be the most compressive. BPE does not check: it picks by count and accepts the gap. In practice the gap is small, because heavily overlapping pairs are rare in real text — the pathological case is a word of one repeated character — but the gap is real, and it is the precise sense in which BPE's merge choice is a heuristic rather than an optimal compression step.

The optimal choice would maximize $K$, the actual token reduction; BPE maximizes $c(x, y)$, the occurrence count, and trusts the two to agree.

Finally, the vocabulary arithmetic. The starting vocabulary $V_0$ is the set of distinct characters in the corpus: $|V_0| = 8$ for the chain corpus. After $M$ merges, $|V_M| = |V_0| + M$, because each merge adds exactly one symbol. After four merges, $|V_4| = 12$. The token count after $M$ merges is $T_M = T_0 - \sum_{i=1}^{M} K_i$, where $K_i$ is the number of non-overlapping merges at step $i$.

For the chain, $K_1 = 8$, $K_2 = 7$, $K_3 = 6$, $K_4 = 6$, so $T_4 = 61 - (8 + 7 + 6 + 6) = 61 - 27 = 34$, matching the direct count from Section 3. Every number in the chain is now accounted for twice: once by direct counting, once by the formula.

<a name="chapter-section-9"></a>

## 9. The cost of rescanning the corpus

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what training costs, and when that cost starts to matter.

The naive trainer rescans the whole corpus at every merge step. Each step counts all pair slots — $48$ in the chain corpus — and then merges, which scans all words again. If the corpus has $P$ pair slots and the trainer performs $M$ merges, the counting alone costs about $M \times P$ pair visits.

For the chain corpus with $M = 4$ merges, that is $4 \times 48 = 192$ pair visits. That is arithmetic from the formula, not a benchmark — the real number depends on early exits and on how the corpus is stored — but the scaling is the point: the cost multiplies the number of merges by the size of the corpus, and both grow in practice.

Work it out for numbers you can feel. Take a corpus with $P = 1{,}000{,}000$ pair slots and a target vocabulary that needs $M = 10{,}000$ merges. The naive trainer costs $10{,}000 \times 1{,}000{,}000 = 10^{10}$ pair visits — ten billion. That is the same shape of argument as the scan cost in Lesson 64: a per-step cost multiplied by a horizon.

And the fix is the same shape too: do not rescan everything. An incremental trainer keeps the pair counts in a table and, after merging a pair, updates only the words that contained that pair — because only their neighborhoods change. The counting cost per step drops from the whole corpus to the affected words, and the merge list produced is identical, as long as the tie-break is the same.

There is a second cost, paid at encoding time rather than training time. Encoding a word of length $k$ with a merge list of $M$ merges costs at most $M$ passes over the word in the naive replay — one pass per merge — which is $O(M \times k)$ operations.

For $M = 10{,}000$ merges and a word of $k = 20$ characters, that is $200{,}000$ operations per word, which is far too slow for a tokenizer that runs on every word of every input. Production encoders avoid this by applying merges in a single pass driven by a priority queue, or by caching the tokenization of frequent words: the first time a word is seen it is tokenized slowly, and every later occurrence is a dictionary lookup.

The cache is the reason a tokenizer can be fast in practice while its worst-case analysis looks slow — most text is made of words the tokenizer has already seen.

![A tall stack rescanned every step and a short stack updated only where changed, both yielding the same merge list](../../docs/diagrams/textbook/65-rescan.svg)
**Figure 65.4.** Rescanning the whole corpus every step and updating only the changed words produce the identical merge list; the second just does less work.

Notice the pattern across Sections 8 and 9. Both are the same kind of argument: a small per-step cost, repeated across merges and a corpus, becomes a structural problem. The response is also the same in both cases: do not just try harder. Change the structure — incremental counts instead of rescans, a cache instead of a replay. That is what tokenizer engineering is.

<a name="chapter-section-10"></a>

## 10. BPE, characters, and whole words

Three vocabularies sit on the same spectrum, and choosing between them is easier once you have seen a merge working. They differ in one thing: what the atomic unit is.

**Characters** make the vocabulary tiny — a few dozen symbols — and nothing is ever out of vocabulary, because every word is a string of characters. Their weakness is the one from Section 1: sequences are long, generation is slow, and the model must rediscover the structure of words from scratch at every word. Use characters when the vocabulary must be minimal and the sequences are short.

**Whole words** make sequences short — one token per word — and the model sees word structure directly. Their weakness is also from Section 1: the vocabulary grows with the corpus, rare words cost slots they barely use, and any unseen word is out of vocabulary. Use whole words when the vocabulary is genuinely closed, such as a fixed menu of commands — and almost nowhere else.

**BPE** learns the middle: frequent pieces become single tokens, rare words fall back to characters, and the vocabulary size is a choice rather than a property of the data. Its weakness is the one Section 8 named: the merge choice maximizes the occurrence count, not the actual token reduction, so it is a heuristic rather than an optimal compressor. It also has a failure mode the other two do not: training and encoding must share the merge list and the tie-break, or the tokenization drifts.

These three compose in history, not in code: BPE replaced whole-word vocabularies in most practice because it is more compact and never out of vocabulary, and characters remain the fallback it degrades to. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Start with characters as the base alphabet, learn merges until the vocabulary is the size you can afford, and stop there. If the tokenizer produces pieces that look wrong on your data, check the corpus and the pretokenizer before touching the merge rule — the merges only reflect what they were trained on.

The common failure is the reverse: tuning the merge count up and down while the pretokenizer is splitting words wrongly, and concluding that "BPE doesn't work" when the vocabulary was never the problem. The merge list is the last place to look, not the first.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real vocabularies.

> **Misunderstanding 1 — "The pair count is the number of merges."** No. The count says how often the pair occurs; the merge count says how often it can be replaced without overlapping. In `("a", "a", "a")` the count is $2$ and the merges are $1$. They agree for non-overlapping pairs, which is the common case and the reason the mistake survives so long.

> **Misunderstanding 2 — "BPE finds the optimal compression."** No. BPE merges the most frequent pair, and the most frequent pair is not always the most compressive one — Section 8 showed the gap is exactly the overlapping occurrences. BPE is a greedy heuristic, and its justification is that it works well in practice, not that it is optimal.

> **Misunderstanding 3 — "A tie does not matter."** No. A tie decides which symbol enters the vocabulary, and different tie-breaks learn different vocabularies. Worse, if training and encoding disagree on the tie-break, the encoder replays the merges in a different order and produces a different tokenization. The tie-break is a convention, and conventions only work when everyone follows the same one.

> **Misunderstanding 4 — "Merging deletes the pieces."** No. Merging `("a", "b")` into `"ab"` adds a symbol; it does not remove `"a"` or `"b"` from the vocabulary. The pieces remain available for other words. The vocabulary grows by exactly one per merge, and it never shrinks during training.

> **Misunderstanding 5 — "Training and encoding are the same operation."** No. Training counts pairs in a corpus and picks winners; encoding replays the learned merge list on a new word, in order. They share the merge list but run in opposite directions, and applying the merges in the wrong order gives a different tokenization from the one that was trained.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of counting pairs by hand before trusting code.

### Q1 · Beginner: count and merge

**Question.** For the corpus `{("a", "b"): 3, ("a", "c"): 1}`, compute both pair counts, name the winner, and give the corpus after the merge. Here $c(x, y)$ is the weighted pair count and $n_w$ is the count of word $w$.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The pair `("a", "b")` occurs once in a word with count $3$, so $c(\text{"a"}, \text{"b"}) = 1 \times 3 = 3$. The pair `("a", "c")` occurs once in a word with count $1$, so $c(\text{"a"}, \text{"c"}) = 1 \times 1 = 1$. The winner is `("a", "b")` with $3$ against $1$. Merging it turns all three copies of `("a", "b")` into `("ab",)`, while `("a", "c")` is unchanged.

**Answer.** $c(\text{"a"}, \text{"b"}) = 3$, $c(\text{"a"}, \text{"c"}) = 1$; the winner is `("a", "b")`; the new corpus is `{("ab",): 3, ("a", "c"): 1}`.

**What this teaches.** Pair counts are weighted by word frequency: two pairs that occur once per word can have different counts. If you counted both as $1$, you forgot the weighting. If you merged `("a", "c")` as well, you forgot that a merge step merges one pair, not all pairs.

</details>

### Q2 · Calculation: the overlap and the tie

**Question.** First, for the corpus `{("a", "a", "a"): 1}`, compute the pair count of `("a", "a")` and the corpus after merging it. Second, for the corpus `{("a", "b"): 1, ("a", "c"): 1}`, name the winning pair and explain why. Here $\text{occ}_w(x, y)$ is the number of occurrences of the pair inside word $w$.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** In `("a", "a", "a")`, the pair `("a", "a")` occurs at positions $0$ and $1$, so $\text{occ}_w = 2$ and $c(\text{"a"}, \text{"a"}) = 2 \times 1 = 2$. But the left-to-right scan merges at position $0$ and jumps to position $2$, so only one merge happens, and the word becomes `("aa", "a")`. For the second corpus, both pairs have count $1$, so the tie-break decides: `("a", "b")` wins because `"b"` comes before `"c"` lexicographically, and the corpus becomes `{("ab",): 1, ("a", "c"): 1}`.

**Answer.** The pair count is $2$ but the merged corpus is `{("aa", "a"): 1}`; the tie winner is `("a", "b")`, by the lexicographic tie-break.

**What this teaches.** Counting and merging are different operations: the count counts overlapping occurrences, the merge replaces non-overlapping ones. And a tie is decided by the rule, not by luck — an implementation that picks the winner by iteration order will fail the tie test on some inputs and pass it on others, which is worse than failing always.

</details>

### Q3 · Coding: implement and test the merge step

**Question.** Implement `merge_step(corpus)` and add tests for the basic merge, the overlap case, the terminal case, and one invalid input.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The reference implementation is in [solution.py](solution.py): count weighted pairs with `zip`, return `(None, dict(corpus))` when there are no pairs, pick the winner with `min` over the key `(-count, pair)`, and merge left to right with an index that jumps by two after a match. The tests in [test_lab.py](test_lab.py) check the basic merge `{("a", "b"): 3, ("a", "c"): 1}`, the overlap case `{("a", "a", "a"): 1}`, and the terminal case `{("a",): 1}`. Add an invalid-input test of your own:

```python
def test_invalid_count(self):
    with self.assertRaises(ValueError):
        merge_step({("a", "b"): 0})
```

Trace it: the count $0$ fails the guard `type(n) is not int or n < 1`, so the function raises `ValueError("invalid count")` before any pair is counted. Without the guard, a zero-count word would contribute nothing to any pair count and silently survive in the corpus as a word that occurs zero times.

**What this teaches.** The guard clause is part of the contract, not decoration. A test that only checks correct merges cannot catch an implementation that silently accepts a corrupted corpus. Negative tests — tests that something *must* fail — are how you prove the guard works.

</details>

### Q4 · Intermediate: four merges on a three-word corpus

**Question.** Starting from `{("l", "o", "w"): 5, ("l", "o", "w", "e", "r"): 2, ("n", "e", "w", "e", "s", "t"): 6}`, name the winning pair at each of four merge steps, give the weighted token count after each step, and compute the final compression ratio. Here $T$ is the weighted token count and $K_i$ is the number of merges at step $i$.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The starting token count is $T_0 = 5 \times 3 + 2 \times 5 + 6 \times 6 = 61$. Step 1: $c(\text{"w"}, \text{"e"}) = 2 + 6 = 8$ wins, $K_1 = 8$, so $T_1 = 61 - 8 = 53$. Step 2: $c(\text{"l"}, \text{"o"}) = 5 + 2 = 7$ wins, $K_2 = 7$, so $T_2 = 53 - 7 = 46$.

Step 3: three pairs tie at $6$ — `("e", "we")`, `("n", "e")`, `("we", "s")` — and the lexicographically smallest, `("e", "we")`, wins, $K_3 = 6$, so $T_3 = 46 - 6 = 40$. Step 4: three pairs tie at $6$ again — `("ewe", "s")`, `("n", "ewe")`, `("s", "t")` — and `("ewe", "s")` wins, $K_4 = 6$, so $T_4 = 40 - 6 = 34$.

The final corpus is `{("lo", "w"): 5, ("lo", "we", "r"): 2, ("n", "ewes", "t"): 6}`, and the compression ratio is $34 / 61 \approx 0.557$.

**Answer.** Winners: `("w", "e")`, `("l", "o")`, `("e", "we")`, `("ewe", "s")`; token counts $61 \to 53 \to 46 \to 40 \to 34$; compression ratio about $0.557$.

**What this teaches.** Every number in a merge chain is checkable twice: by direct counting and by the formula $T' = T - K$. If the two disagree, either the pair counts or the merge scan is wrong. The two ties also show the tie-break doing real work: without it, steps 3 and 4 would be ambiguous, and two runs could learn different vocabularies.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that BPE actually helps, rather than merely changing the numbers?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze a small multilingual symbol corpus with a fixed train/test split. Train merge lists of several sizes — for example, $0$, $4$, $20$, and $100$ merges — and for each one, encode the held-out text by replaying the merge list in order. Report the token count before and after encoding, the compression ratio, the vocabulary size, and whether decoding the tokens reproduces the original text exactly.

Then test the edge cases separately: an unseen Unicode character must fall back to its bytes or characters rather than failing, an empty word must encode to nothing, and a corpus with a tie must produce the same merge list on a second run. If the compression improves with more merges but the vocabulary grows faster than the savings, say so in the report rather than claiming that more merges are always better.

**Limits.** A toy symbol corpus establishes mechanism behavior, not production performance. It has no byte-level alphabet, no Unicode pretokenizer, no normalization, and no real text — the compression numbers say nothing about any natural language. A real tokenizer adds all four, and any of them can dominate the effect of the merge count. State these limits in the report, alongside the results, and do not present toy numbers as evidence about a production tokenizer.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

A corpus maps words to counts, and the pair count $c(x, y) = \sum_w n_w \cdot \text{occ}_w(x, y)$ weights each occurrence by its word's frequency, so the most frequent pair wins the merge. The winner is the largest count, with ties broken by the lexicographically smallest pair, which makes training deterministic and the merge list reproducible.

A merge replaces non-overlapping occurrences left to right, so the pair count and the merge count agree except when occurrences overlap — in `("a", "a", "a")` the count is $2$ but only one merge happens. Each merge adds exactly one symbol to the vocabulary and reduces the token count by the number of merges performed: on the chain corpus, four merges take the weighted token count from $61$ to $34$, a compression ratio of about $0.557$.

And a merge step trains the vocabulary while encoding replays the learned merge list in order — two operations that share the list but run in opposite directions, and that must agree on the tie-break or the tokenization drifts.

**Self-check.** Can you compute $c(\text{"a"}, \text{"b"})$ for `{("a", "b"): 3, ("a", "c"): 1}` without looking at the table, including why the weighting matters? Can you explain why `("a", "a", "a")` becomes `("aa", "a")` and not `("aaa",)`, using the positions of the occurrences? Can you derive the token count after a merge from $T' = T - K$, and say when $K$ is smaller than the pair count?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 65-bpe --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into weighted pair counts and deterministic vocabulary training. Lesson 66 turns from the vocabulary to the numbers the vocabulary is embedded into — and Lesson 69, later in the course, returns to streaming, where the same left-to-right discipline decides when to stop.
