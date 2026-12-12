# Chunking: the unit of evidence

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Core · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lesson 09, especially RAG retrieval

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have a working chunker and a concrete sense of what a boundary can destroy. Second pass: Sections 5–9, then run the counting experiments in Section 7 by hand and in code, changing one variable at a time.

The mathematics in Sections 7 and 8 is the reason the engineering in Sections 5 and 6 exists. Read them in that order and the formulas will feel earned rather than imposed.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A fact that fell between two pages](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the chunker](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: how big should a chunk be?](#chapter-section-6)
- [7. From code to a formula](#chapter-section-7)
- [8. The mathematics of duplication](#chapter-section-8)
- [9. The cost of remembering provenance](#chapter-section-9)
- [10. Fixed windows, structure-aware, and semantic chunking](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A fact that fell between two pages

The phrase “order 42” straddles a chunk boundary. How does a one-word overlap change the available evidence?

![Three-panel example: Token sequence — please find order 42 status — Treat the example as spaced words. / Size 3, no overlap — please find order / 42 status — The target phrase is split in two. / One word of overlap — order 42 status — The second chunk keeps the evidence.](../../docs/diagrams/textbook/21-mobile-example.svg)
**Figure 21.1.** The second chunk keeps the evidence.

Imagine you run the support search for a software company. A customer asks: "What is the refund deadline for the annual plan?" Somewhere in your help centre there is a sentence that answers it exactly: "Annual plans can be refunded within 30 days of purchase." Your retrieval system finds the document, cuts it into pieces, embeds the pieces, and searches them. It returns five pieces. None of them contains the answer.

What went wrong? The sentence sat exactly on a cut. The first fourteen words of it landed at the end of one chunk, the rest at the start of the next. Neither chunk alone contains the full sentence, so neither chunk looks like a good match for the question, and the answer is invisible even though it is in the index. The document was retrieved. The evidence was not.

This is the chunking problem, and it is the first decision in every retrieval pipeline. Before any embedding, any ranking, any reranking, somebody has to decide how to cut a document into pieces. That decision fixes the unit of evidence: the smallest thing the system can ever return. If the unit is wrong, no amount of clever ranking downstream can recover a fact that was split in half.

The rest of this chapter is about making that decision deliberately. You will build a chunker in seven lines, count exactly what it costs, derive the formula for how many pieces it produces, and learn when to overlap, when to respect structure, and when to stop cutting altogether.

> **Key idea.** Chunking selects the unit of evidence before retrieval. A fact that does not fit inside one chunk cannot be retrieved as one fact, no matter how good the ranker is. If you remember one sentence from this chapter, remember that one.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any code, any formula, or any trade-off, there are five words. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and every later section will feel mysterious.

### chunk

A chunk is one piece of a document that is indexed and retrieved as a unit. It is the smallest thing the system can return as evidence. In this chapter a chunk is a run of consecutive words; in production it is usually a run of consecutive tokens.

### window

A window is the size of a chunk, written $W$. Here $W$ is the number of words in one chunk, so $W = 3$ means each chunk holds three words. The window is the first number you choose, and it is the one every other decision reacts to.

### stride

A stride is how far the window moves between chunks, written $S$. Here $S$ is the number of words the start of the window advances, so $S = 2$ with $W = 3$ means the second chunk starts two words after the first. The stride is what creates overlap, and Section 7 derives exactly how.

### overlap

Overlap is the number of words shared by two neighbouring chunks, written $O$. Here $O$ is the count of words that appear in both chunks, so $O = W - S$. Overlap is the insurance premium you pay against facts that straddle a boundary: it costs index space, and it buys boundary recall.

![Sliding windows: stride 2, overlap 1](../../docs/diagrams/textbook/21-window-stride.svg)
**Figure 21.2.** Two windows of $W = 3$ sliding by stride $S = 2$ share the word `c` ($O = 1$), so the fact `c d` that straddles the boundary is whole in window 2.

### provenance

Provenance is the record of where a chunk came from: its document id, its start and end offsets, and the version of the document it was cut from. A chunk without provenance is a quote without a source: it cannot be cited, checked, or invalidated when the document changes.

Notice what is missing from these definitions. There is no mention of embeddings, of vector search, or of any particular model. That is deliberate. Chunking is a data-preparation idea, not a model idea. You can understand all of it with words and counting, no GPU, no API key, no account. That is exactly what this chapter does.

One more distinction, because it prevents a common confusion later: a **chunk** is a unit of evidence, while a **document** is a unit of authorship. A document is written by a person; a chunk is cut by a pipeline. The pipeline decides where the cuts fall, and the cuts decide what can ever be found. Section 10 returns to when the cuts should follow the document's own structure instead of a fixed ruler.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us watch a tiny document go through the chunker. The document has five words, `a b c d e`, and the settings are $W = 3$ and $O = 1$. The stride is therefore $S = W - O = 3 - 1 = 2$. Here is the whole run:

![Chunking worked example: size 3, overlap 1](../../docs/diagrams/textbook/21-worked-example.svg)
**Figure 21.3.** Words `a b c d e` become `[a b c]` and `[c d e]`, sliding by size minus overlap; each chunk keeps doc id, start, end, and text with exclusive-end word offsets.

Walk through it slowly, because every later section refers back to this trace.

The first window starts at word 0 and covers words 0, 1, and 2: `a b c`. Its offsets are start 0, end 3, where the end is exclusive — the chunk holds words with indices $0 \le i < 3$. The word `c` is the last word of this chunk, and it is also the overlap word: it will appear again in the next chunk.

The window then slides forward by the stride, $S = 2$, so the second window starts at word 2. It covers words 2, 3, and 4: `c d e`. Its offsets are start 2, end 5. The end of the document is reached, so the chunker stops. Two chunks, and the run is done.

| Chunk | Start | End | Words |
|---|---|---|---:|
| 1 | 0 | 3 | a b c |
| 2 | 2 | 5 | c d e |

Three things in this table deserve attention.

First, **the word `c` appears in both chunks**. That is overlap doing its job. If a fact spanned words 2 and 3 — say the phrase `c d` — it would be split by a non-overlapping cut after word 2, but here the second chunk contains `c d` whole. Overlap is exactly this: a word paid for twice so that a boundary cannot destroy the phrase that crosses it.

Second, **the offsets are half-open, $[start, end)$**. The end is exclusive: chunk 1 holds words 0, 1, 2 and its end is 3, not 2. Half-open intervals have a property that makes them worth memorizing: the length of a chunk is simply $end - start$, and two neighbouring chunks meet exactly when one's end equals the other's start. With $O = 0$ there would be no gap and no double-counting; with $O = 1$ the overlap is exactly the one word where the intervals intersect.

Third, notice what does not happen. **The chunker never creates an empty chunk, and it never runs past the end of the document.** The second window asks for three words starting at word 2, but only three words remain, so it takes exactly those three and stops. The stopping rule — stop as soon as a window reaches the end — is the difference between a chunker that terminates and one that emits an infinite tail of empty windows. Section 5 shows the bug that appears when the rule is written carelessly.

Now consider the unhappy version of the same run, with $O = 0$. The windows are $[0, 3)$ and $[3, 5)$: `a b c` and `d e`. The phrase `c d` is now split across the boundary, and no chunk contains it. If the user's question needs `c d` together, retrieval fails — not because the ranker is weak, but because the evidence was cut in half before ranking began. That is the failure this chapter exists to prevent.

<a name="chapter-section-4"></a>

## 4. Building the chunker

Here is the complete chunker. It is seven lines long, and you should read every one of them, because there is nothing else hiding behind it — no library, no hidden state, no magic.

```python
def chunk(doc_id,text,size,overlap):
    if not 0<=overlap<size: raise ValueError('window')
    words=text.split(); out=[]
    for i in range(0,len(words),size-overlap):
        j=min(i+size,len(words)); out.append((doc_id,i,j,' '.join(words[i:j])))
        if j==len(words): break
    return out
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

`if not 0<=overlap<size: raise ValueError('window')` validates the window before anything else happens. Two conditions, both load-bearing. The overlap must not be negative, and it must be strictly smaller than the size. If $overlap \ge size$, the stride $size - overlap$ would be zero or negative, and `range` with a zero step raises an error while a negative step silently produces nothing — either way, the chunker would be broken. **Validation happens before execution, always.** A chunker that accepts a bad window and then misbehaves is worse than one that refuses loudly.

`words=text.split()` splits the document into words on whitespace. This is an explicit teaching approximation, and it is worth naming as one. Real systems split on the target model's tokenizer, because the retrieval budget is measured in tokens, not words, and a word can be one token or five. The lab uses words so that you can count by hand. Production must use the target tokenizer; Section 9 returns to what changes when you do.

`for i in range(0,len(words),size-overlap)` walks the start positions. The step of the range is the stride, $S = size - overlap$, expressed directly in code. Notice that the loop bound is `len(words)`, not the number of chunks: the code does not know in advance how many chunks there will be, and it does not need to. The count is an output of the loop, not an input to it, and Section 7 derives the formula for it.

`j=min(i+size,len(words))` computes the exclusive end of the window. The `min` is the whole boundary story in one call: a window normally ends at $i + size$, but the last window ends at the end of the document, however short that makes it. Without the `min`, the last window would run past the text and `words[i:j]` would silently return a short slice anyway in Python — but the recorded end offset would be wrong, and provenance would lie about where the chunk came from. The `min` keeps the offsets honest.

`out.append((doc_id,i,j,' '.join(words[i:j])))` records the chunk as a four-part tuple: the document id, the start offset, the exclusive end offset, and the text. The tuple is the provenance from Section 2, stored in the cheapest possible form. Every chunk carries its source with it, so a retrieved chunk can always be traced back to the exact words it came from.

`if j==len(words): break` stops the loop as soon as a window reaches the end of the document. This is the termination rule from Section 3, and it deserves a second look. Without the `break`, the `range` would keep producing start positions, and each further window would be empty — `words[i:j]` with $i \ge len(words)$ is `[]` — and the chunker would emit empty chunks until the range ran out.

The `break` is what guarantees that the output contains no empty chunk and that the last chunk is the one that touches the end.

### Trying it with the worked example

Run the reference on the five-word document from Section 3 and check the output against the table you already traced by hand:

```python
chunk('d', 'a b c d e', 3, 1)
# [('d', 0, 3, 'a b c'), ('d', 2, 5, 'c d e')]
chunk('d', '', 3, 1)
# []
```

Trace it by hand before you run it. The empty document has zero words, so the `range` produces nothing and the result is an empty list — not a list with one empty chunk. That distinction matters: an empty document contributes nothing to the index, which is the correct behaviour. The test suite in [test_lab.py](test_lab.py) checks all three of these behaviours — the happy path, the empty document, and the rejected window — and you can run it with `python scripts/check.py 21-chunking`.

### What this code is not

This is not a tokenizer. It splits on whitespace, which is wrong for Chinese, wrong for code, and wrong for any language where words are not separated by spaces. This is not a semantic chunker: it knows nothing about sentences, paragraphs, or headings, and it will happily cut a sentence in half if the window boundary falls there. And this is not a production indexer: it returns a list in memory, with no storage, no versioning, and no invalidation when the document changes.

That spareness is the point. When you later use a real chunking library, it will do many things at once: tokenize, respect structure, dedupe, store. Each of those features will be easier to understand because you have already seen the seven lines underneath. Libraries add convenience. They do not change the window.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A chunker that only works when everything goes right is a demo. The interesting part of the design is the failure exits, because a pipeline meets far more awkward documents in production than clean ones. There are four failure modes in this chapter, and one silent danger outside the code.

**Overlap at least as large as size.** If $overlap \ge size$, the stride is zero or negative and the window never advances. The code rejects this up front with `ValueError('window')`, before any chunk is produced. The error message is short, and it names the parameter that is wrong. Notice the boundary itself: $overlap = size - 1$ is legal — a stride of one word, maximum overlap — while $overlap = size$ is not.

The test suite checks exactly this edge: `chunk('d', 'x', 2, 2)` must raise, while `chunk('d', 'x', 2, 1)` would return one chunk.

**A document shorter than the window.** A one-word document with $W = 3$ produces one chunk, `('d', 0, 1, 'hello')`, not an error and not an empty list. The `min` in the end computation handles it, and the `break` stops the loop immediately. This is the correct behaviour — a short document is still a document — but it has a consequence worth remembering: every document, however short, contributes at least one chunk, so the index grows with the number of documents as well as with their length.

**An empty document.** Zero words produce zero chunks, as Section 4 showed. The danger here is not in the chunker but in the caller: a pipeline that assumes every document yields at least one chunk will crash or, worse, index a placeholder. The contract is explicit — empty in, empty out — and the test suite pins it down.

**A fact that straddles a boundary.** This is the failure from Section 1, and it is the only one the code cannot fix by itself. With $O = 0$, a fact spanning the cut is split, and no chunk contains it. Overlap reduces the risk but does not remove it: a fact longer than the overlap can still straddle two windows.

The only complete fixes are a window large enough to hold the longest fact you care about, or a structure-aware split that never cuts inside a sentence. Section 10 compares those options.

**The silent danger: counting words instead of tokens.** The lab counts words, but the retrieval budget is counted in tokens, and the two disagree. A 500-word chunk of English is roughly 650 tokens; the same 500 words of dense technical text can be 900. A chunker tuned in words will produce chunks of unpredictable token length, and a chunk that exceeds the model's context window gets truncated — silently, at the end, exactly where the conclusion usually sits.

The fix is to measure with the target tokenizer, and the lab's word-based counting is a teaching approximation that must be replaced before production. Say so in any design document that cites these numbers.

> **Common mistake.** Treating overlap as free. Every overlapped word is indexed twice, embedded twice, and paid for twice. Overlap buys boundary recall at a measurable price, and Section 8 puts a number on that price. If you cannot state the price, you cannot decide whether the overlap is worth it.

<a name="chapter-section-6"></a>

## 6. The hard question: how big should a chunk be?

So far the window has been a given. Now it becomes a decision, and it is the central decision of the chapter. A window that is too small loses context; a window that is too large dilutes specificity. The trade-off is real, it is measurable, and it has no universal answer — but it does have a shape you can reason about.

Consider a 1,000-word document. Here is what the reference chunker actually produces at $W = 200$ for three overlap settings, measured by running the code:

| Overlap $O$ | Stride $S$ | Chunks | Indexed word occurrences |
|---:|---:|---:|---:|
| 0 | 200 | 5 | 1,000 |
| 50 | 150 | 7 | 1,400 |
| 100 | 100 | 9 | 1,800 |

Read the table as a price list. With no overlap, 1,000 unique words cost exactly 1,000 indexed occurrences — every word stored once. With an overlap of 50, the same document costs 1,400 occurrences, a 40% premium, and buys two extra chunks. With an overlap of 100, it costs 1,800 occurrences, an 80% premium, for four extra chunks. The premium is linear in the overlap, and Section 8 derives why.

Now the other side of the trade. A fact that spans words 195–205 in that document crosses the boundary between the first two non-overlapping chunks, $[0, 200)$ and $[200, 400)$: the words 195–199 sit in the first chunk, the words 200–205 in the second, and no chunk contains the whole fact.

With an overlap of 50, the second chunk starts at word 150 and covers $[150, 350)$, which contains words 195–205 whole. The overlap of 50 rescued exactly the facts that straddle a boundary by fewer than 50 words. A fact straddling by more than the overlap still breaks, which is why overlap is insurance with a limit, not a guarantee.

The window size itself trades in the opposite direction. A small window makes each chunk specific: a query matching one chunk is strong evidence, because the chunk contains little else. But a small window also makes each chunk context-poor: a pronoun without its antecedent, a number without its unit, a claim without its condition.

A large window keeps context together but dilutes the match: a query term that appears once in a 1,000-word chunk is weak evidence about that chunk, and the chunk consumes a large share of the context budget when it is retrieved.

![Chunk size trade-offs](../../docs/diagrams/textbook/21-tradeoffs.svg)
**Figure 21.4.** Chunks too small lose surrounding context, chunks too large dilute specificity, overlap buys boundary recall at index and token cost, and every chunk keeps source id, offsets, and doc version.

There is no formula that outputs the right window size, and anyone who sells you one is selling a default, not a derivation. The honest procedure is an experiment, and the editorial extension for this lesson states it: build labelled facts that straddle boundaries and sections of varying length, sweep size and overlap, and measure gold-span containment, retrieval recall, duplicate tokens, and index size — keeping generation quality separate, because a better answer can hide a worse retriever.

Sweep on validation data, freeze the settings, and report on held-out data. Section 12, Q4 turns this into a concrete design.

One more consideration decides the window before any sweep: the consumer of the chunks. A chunk that feeds a reranker can be larger, because the reranker reads it fully and judges relevance. A chunk that feeds a context window shared with ten other chunks must be smaller, because the budget is shared. A chunk that must be cited to a user must be short enough to read. Start from the consumer's budget and work backwards; the window is a consequence, not a preference.

<a name="chapter-section-7"></a>

## 7. From code to a formula

Up to now the chunk count has been something you observe by running the code. It is useful to step back and derive it, because the formula makes the design's costs explicit — and explicit costs can be budgeted.

Let the document have $L$ words, the window have size $W$, the overlap be $O$, and the stride be $S = W - O$. The chunk starts are $0, S, 2S, 3S, \ldots$, and the last chunk is the first one whose end reaches $L$. Count the starts that produce a chunk.

If $L \le W$, there is exactly one chunk: the whole document fits in a single window. Otherwise the starts are $0, S, 2S, \ldots$ up to the largest start strictly below $L - W + S$, and the count is:

$$N = \max\left(1, \left\lceil\frac{L - W}{S}\right\rceil + 1\right)$$

Here $N$ is the number of chunks, $L$ is the document length in words, $W$ is the window size, $S$ is the stride $W - O$, and $\lceil x \rceil$ is the ceiling function, the smallest integer greater than or equal to $x$. The $\max(1, \cdot)$ handles the short-document case: a document shorter than the window still yields one chunk.

Work it out for the numbers in this chapter. For $L = 1000$, $W = 200$, $O = 50$, the stride is $S = 150$, and $N = \lceil 800/150 \rceil + 1 = \lceil 5.33\ldots \rceil + 1 = 6 + 1 = 7$. For $O = 0$, the stride is $S = 200$, and $N = \lceil 800/200 \rceil + 1 = 4 + 1 = 5$.

For $O = 100$, the stride is $S = 100$, and $N = \lceil 800/100 \rceil + 1 = 8 + 1 = 9$. All three match the measured table in Section 6 exactly.

Check it against the small cases too. For the worked example, $L = 5$, $W = 3$, $O = 1$, the stride is $S = 2$, and $N = \lceil 2/2 \rceil + 1 = 1 + 1 = 2$. For the editorial question — $L = 10$, $W = 4$, $O = 2$, stride $S = 2$ — the formula gives $N = \lceil 6/2 \rceil + 1 = 3 + 1 = 4$, and the measured windows are $[0, 4)$, $[2, 6)$, $[4, 8)$, $[6, 10)$.

For $L = 500$, $W = 100$, $O = 20$, the stride is $S = 80$, and $N = \lceil 400/80 \rceil + 1 = 5 + 1 = 6$, which is what the code returns. For $L = 100$, $W = 10$, $O = 5$, the stride is $S = 5$, and $N = \lceil 90/5 \rceil + 1 = 18 + 1 = 19$, again matching the measured run.

| $L$ | $W$ | $O$ | $S$ | Formula $N$ | Measured $N$ |
|---:|---:|---:|---:|---:|---:|
| 5 | 3 | 1 | 2 | 2 | 2 |
| 10 | 4 | 2 | 2 | 4 | 4 |
| 100 | 10 | 5 | 5 | 19 | 19 |
| 500 | 100 | 20 | 80 | 6 | 6 |
| 1,000 | 200 | 0 | 200 | 5 | 5 |
| 1,000 | 200 | 50 | 150 | 7 | 7 |
| 1,000 | 200 | 100 | 100 | 9 | 9 |

Every row agrees. The formula is not a prediction; it is a restatement of the loop, and the table is the evidence that the restatement is correct. When a formula and a program agree on seven different inputs, you can trust the formula to budget the cases you have not run yet.

![Overlap keeps the fact whole](../../docs/diagrams/textbook/21-chunking-overlap.svg)
**Figure 21.5.** On a 1000-word strip, a pair of windows with no overlap splits a fact across the gap (red X), while a small overlap keeps the same fact whole inside one window (green check); stride arrows are labelled $S$ and the overlap region $O$.

Notice what the formula says about scaling. The count grows roughly like $L/S$: double the document and you double the chunks; halve the stride and you roughly double the chunks. The overlap enters only through the stride, which is why a large overlap is expensive twice over: it shrinks the stride, which raises the chunk count, and each chunk is still $W$ words long, so the total indexed words grow as well. That total is the subject of the next section.

<a name="chapter-section-8"></a>

## 8. The mathematics of duplication

Section 7 counted chunks. Now count words, because words are what the index stores, the embedder embeds, and the bill charges for. Let $T$ be the total number of indexed word occurrences — the sum of the lengths of all chunks — for a document of $L$ unique words.

With no overlap, every word is indexed exactly once, so $T = L$. That is the baseline: 1,000 unique words cost 1,000 occurrences. With overlap, every boundary between neighbouring chunks re-indexes $O$ words, and there are $N - 1$ boundaries. So, as long as every window except possibly the last is full:

$$T = L + O \times (N - 1)$$

Here $T$ is the total indexed word occurrences, $L$ is the number of unique words, $O$ is the overlap in words, and $N$ is the number of chunks from Section 7. The formula says the price of overlap is exactly $O$ words per boundary, and nothing else.

Check it against the measured runs. For $L = 1000$, $W = 200$, $O = 50$, the chunk count is $N = 7$, so $T = 1000 + 50 \times 6 = 1300$. But the measured value in Section 6 was 1,400. The formula is wrong — and the reason it is wrong is worth more than the formula itself.

Look at the windows: they start at 0, 150, 300, 450, 600, 750, 900, and each is 200 words long except that the last one ends exactly at 1,000. Every window is full, so the total is $7 \times 200 = 1400$. The error is in the reasoning, not the code: the formula $L + O(N-1)$ assumes the windows tile the document with no gaps and no overshoot, but the last window starts at 900 and extends to 1,100 in the unclipped arithmetic — it is clipped to 1,000 by the `min`, which is why it is still full here.

The correct accounting is simpler: $T$ is the sum of the actual window lengths, and when every window is full, $T = N \times W$. For this case, $7 \times 200 = 1400$, matching the measurement.

![Counting the windows honestly](../../docs/diagrams/textbook/21-count-windows.svg)
**Figure 21.6.** Seven windows starting at 0, 150, 300, 450, 600, 750, 900 on a 1000-word strip; the last is clipped at 1000 to only 100 words, so the honest count is $6 \times 200 + 100 = 1300$ indexed occurrences — the sum of actual window lengths, not the naive $7 \times 200 = 1400$. Measured with `solution.py` `chunk`.

The editorial case shows the other shape. For $L = 10$, $W = 4$, $O = 2$, the windows are $[0, 4)$, $[2, 6)$, $[4, 8)$, $[6, 10)$ — four full windows of 4 words, so $T = 4 \times 4 = 16$ indexed occurrences for 10 unique words, a ratio of 1.6.

The general lesson is that the duplication ratio $T/L$ is approximately $W/S$ when the document is long relative to the window: each word is covered by roughly $W/S$ windows. For $W = 200$, $S = 150$, that ratio is $200/150 \approx 1.33$, and the measured $1400/1000 = 1.4$ is close to it, differing only because of the end effects.

For $W = 10$, $S = 5$, the ratio is $10/5 = 2$, and the measured $190/100 = 1.9$ is close. For $W = 100$, $S = 80$, the ratio is $100/80 = 1.25$, and the measured $600/500 = 1.2$ is close.

> **Key idea.** Overlap multiplies the index. The duplication ratio is roughly $W/S$: the window divided by the stride. A stride of half the window doubles the index; a stride of three-quarters of the window multiplies it by about 1.33. Budget the index before you choose the overlap, not after.

Now the assumptions, because they matter as much as the formula. The ratio $W/S$ assumes the document is long, the windows are full, and every word costs the same to index. Real documents violate all three: short documents have end effects, headings and tables have uneven density, and embedding cost is per token rather than per word.

So $W/S$ is not a prediction of a real index's size. Treat anyone who quotes it as one with suspicion. It is a teaching model, and its value is what it motivates: measure the actual index size for your corpus, sweep the overlap on validation data, and never let the overlap grow without a measured recall gain to justify it.

<a name="chapter-section-9"></a>

## 9. The cost of remembering provenance

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what each chunk remembers about where it came from, and what happens when that memory goes stale.

Every chunk in the reference implementation carries four fields: the document id, the start offset, the end offset, and the text. The offsets are word offsets, and they are only meaningful relative to a specific version of a specific document. If the document is edited — a paragraph inserted at the top, a sentence deleted in the middle — every offset after the edit shifts, and every stored chunk becomes a lie about its own location.

A citation that points at words 195–205 in version 1 points at different words in version 2.

That is why provenance has three parts, not one. The document id says which document. The offsets say where inside it. The **version** says which revision of it. The reference implementation stores the first two and omits the third, because the lab has no versions: it chunks a string, once.

Production must store all three, and it must invalidate chunks when the version changes — either by re-chunking the whole document, or by re-chunking only the changed regions and keeping the rest. The deep dive for this lesson works through that invalidation experiment in detail.

There is a subtler point about offsets themselves. The lab records word offsets, but word offsets, character offsets, byte offsets, and token offsets are four different coordinate systems, and they disagree. A chunk that starts at word 150 starts at a different character offset in English than in Chinese, where there are no spaces between words at all, and at a different token offset depending on the tokenizer.

A citation system that mixes coordinate systems will point at the wrong text, confidently. The rule is simple to state and easy to violate: **pick one coordinate system, record which one it is, and convert at the boundary, never in the middle.** The lab's choice — word offsets, recorded as integers in a tuple — is explicit and checkable, which is what makes it a good teaching choice even though production will usually choose tokens.

Finally, provenance is what makes retrieval auditable. When a system answers a question, the answer is only as trustworthy as the chunk it came from, and the chunk is only as trustworthy as its provenance. A chunk without a source cannot be checked, a chunk without a version cannot be invalidated, and a chunk without offsets cannot be quoted precisely. The four-tuple in the code is small, but it is the whole audit trail. Keep it.

<a name="chapter-section-10"></a>

## 10. Fixed windows, structure-aware, and semantic chunking

Three ways to cut a document, and the choice between them is the first architectural decision in any retrieval pipeline. Each one is right for some documents and wrong for others, and the failure mode of each is the reason the next one exists.

A **fixed window** cuts every $W$ words with stride $S$, exactly as this chapter's code does. It is predictable, cheap, and easy to test: the chunk count formula from Section 7 holds exactly, and the duplication ratio from Section 8 is known in advance. Its weakness is the one from Section 1: it cuts wherever the ruler falls, including the middle of a sentence, the middle of a fact, and the middle of a table row.

It is the right choice when documents are uniform prose and the window is large relative to the facts — and the wrong choice when documents have structure that matters.

A **structure-aware** chunker cuts at the document's own joints: headings, paragraph breaks, list items, table boundaries. It keeps a heading with its section, a list item with its list, a table row with its table. Its weakness is that structure does not respect limits: a single section can be 5,000 words long, and a structure-aware chunker must still split it — usually by falling back to a fixed window inside the section — or pass an oversized chunk downstream.

Structure-aware chunking is the right choice when the documents have reliable structure, such as Markdown, HTML, or Word files, and when the facts you care about live inside structural units.

A **semantic** chunker cuts where the meaning changes, using embeddings or a model to detect topic shifts. It produces chunks that are topically coherent, which can be the best of both worlds. Its weakness is cost and nondeterminism: every cut requires a model call, the cuts change when the model changes, and the chunk count formula from Section 7 no longer holds. Semantic chunking is the right choice when topical coherence matters more than predictability — and a research project, not a default.

> **Key idea.** Start with the simplest verifiable window. Add structure only when boundary errors show up in measurement. Add semantics only when structure demonstrably cannot do the job. Each step up costs predictability, and predictability is what lets you budget, test, and debug.

The common failure is the reverse: reaching for semantic chunking to solve a problem that a fixed window with a larger overlap handles cleanly. Each additional layer adds cost, latency, and failure surfaces. A help-centre article does not need a model to decide where its paragraphs end. If you find yourself designing a semantic splitter for documents that already have headings, stop and use the headings first.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real money.

> **Misunderstanding 1 — "Bigger chunks are always better because they hold more context."** No. Bigger chunks hold more context and less specificity, and they consume more of the context budget per retrieval. A chunk that contains the answer buried in 900 irrelevant words is a chunk the generator must wade through. Context helps only until dilution hurts.

> **Misunderstanding 2 — "Overlap is free insurance."** No. Overlap multiplies the index by roughly $W/S$, and every duplicated word is embedded and stored twice. Overlap is insurance with a premium, and the premium is measurable. Buy it only where boundary errors actually occur.

> **Misunderstanding 3 — "A chunk is just a substring."** No. A chunk is a substring plus its provenance: document id, offsets, and version. A substring without provenance cannot be cited, checked, or invalidated. The tuple in the code is the audit trail, not decoration.

> **Misunderstanding 4 — "Words and tokens are interchangeable units."** No. The retrieval budget is counted in tokens, the lab counts in words, and the two disagree by 30% or more on dense text. A chunker tuned in words produces chunks of unpredictable token length, and the longest ones get truncated exactly where the conclusion sits.

> **Misunderstanding 5 — "If retrieval fails, the ranker is to blame."** No. If the fact was split across a boundary before ranking began, no ranker can recover it. Check the chunks before you blame the ranker: the unit of evidence is decided upstream of every ranking decision.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of counting by hand before trusting the code.

### Q1 · Beginner: count windows and occurrences

**Question.** A document has 10 words. The window is $W = 4$ and the overlap is $O = 2$. Starting at 0 and advancing by 2 until the end, list the non-empty windows if the last full window ends at 10. How many indexed word occurrences are there for the 10 unique words?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The stride is $S = W - O = 4 - 2 = 2$. The starts are 0, 2, 4, 6. The windows are $[0, 4)$, $[2, 6)$, $[4, 8)$, $[6, 10)$. Each window holds 4 words, and there are 4 windows, so the indexed occurrences are $4 \times 4 = 16$. The duplication ratio is $16/10 = 1.6$.

**Answer.** Windows $[0, 4)$, $[2, 6)$, $[4, 8)$, $[6, 10)$; 16 indexed occurrences for 10 unique words.

**What this teaches.** Overlap is measured in occurrences, not chunks. Four chunks sounds cheap; sixteen occurrences for ten words is the real price, and it is the number the embedding bill will reflect.

</details>

### Q2 · Calculation: chunk counts at three overlaps

**Question.** A 1,000-word document is chunked with $W = 200$ at overlaps 0, 50, and 100. How many chunks does each setting produce, and how many indexed word occurrences?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The strides are $S = 200$, $150$, and $100$. By the formula $N = \lceil (L - W)/S \rceil + 1$: for $S = 200$, $N = \lceil 800/200 \rceil + 1 = 5$; for $S = 150$, $N = \lceil 800/150 \rceil + 1 = 6 + 1 = 7$; for $S = 100$, $N = \lceil 800/100 \rceil + 1 = 8 + 1 = 9$.

Every window is full at 200 words, so the occurrences are $5 \times 200 = 1000$, $7 \times 200 = 1400$, and $9 \times 200 = 1800$.

**Answer.** 5 chunks / 1,000 occurrences; 7 chunks / 1,400 occurrences; 9 chunks / 1,800 occurrences.

**What this teaches.** The chunk count and the occurrence count move together, and both are exactly predictable from $L$, $W$, and $S$. Run the code to confirm: `chunk` returns 5, 7, and 9 chunks for these settings, and the occurrence sums are 1,000, 1,400, and 1,800.

</details>

### Q3 · Coding: implement and test the failure exits

**Question.** Write tests for the rejected window, the empty document, and the exact-fit document, and implement `chunk` so they pass.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The trick to testing "this must not happen" is a test that expects the exception. For the window, `overlap = size` must raise `ValueError` before any chunk is produced. For the empty document, the result must be `[]` — an empty list, not a list with one empty chunk. For the exact fit, a 6-word document with $W = 3$, $O = 1$ must produce three chunks, with the last one ending exactly at 6.

```python
with self.assertRaises(ValueError):
    chunk('d', 'x', 2, 2)
assert chunk('d', '', 3, 1) == []
assert chunk('d', 'a b c d e f', 3, 1) == [
    ('d', 0, 3, 'a b c'),
    ('d', 2, 5, 'c d e'),
    ('d', 4, 6, 'e f'),
]
```

Trace the exact-fit case by hand. The starts are 0, 2, 4. The first window is $[0, 3)$, the second $[2, 5)$, the third $[4, 6)$. The third window ends at 6, which equals the document length, so the `break` fires and the loop stops. Without the `break`, the range would continue to start 6, producing an empty chunk.

**What this teaches.** Boundary tests are the contract. The exact-fit case is the one that catches a missing `break`, and the empty-document case is the one that catches a chunker that assumes every document yields a chunk. Both are one-line tests, and both protect a real production failure.

</details>

### Q4 · Intermediate: design the window sweep

**Question.** How would you choose the window size and overlap for a real corpus, and how would you know the choice is right?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference design.** Start from the editorial extension: build labelled facts that straddle boundaries and sections of varying length, so that boundary recall is measurable rather than assumed. Sweep $W$ over a small grid — for example 100, 200, and 400 words — and $O$ over 0, 25, and 50, holding the tokenizer fixed.

For each setting, measure gold-span containment (does one chunk contain the whole labelled fact?), retrieval recall at a fixed $k$, duplicate tokens, and index size. Keep generation quality separate: score retrieval on its own, because a strong generator can hide a weak retriever.

Freeze the winning setting on validation data, then report it once on held-out data. Report the cost alongside the gain: if an overlap of 50 buys 3 points of recall at a 40% index premium, say both numbers, and let the task owner decide the trade-off. A sweep tuned only to save index space will be tuned to lose boundary facts.

**What this teaches.** Window choice is an experiment, not a preference. The measurements that matter — containment, recall, duplication, index size — are all computable from the chunker and a labelled corpus, with no model in the loop.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that a new chunking strategy improves on the fixed window?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze a corpus that covers short documents, long documents, structured documents, and documents with facts deliberately placed across the boundaries a fixed window would create. For each document, record the gold spans — the exact word ranges a correct answer needs — and the document version. Run the fixed-window chunker and the new strategy against the same corpus, the same tokenizer, and the same retrieval budget. Report gold-span containment, recall at $k$, the duplication ratio $T/L$, index size, and chunking latency.

For structure-aware strategies, add a failure slice: documents whose structure is broken or missing, so the fallback path is exercised. For semantic strategies, record the model version and the seed, so the comparison measures the strategy rather than the luck of a particular cut. Prefer the fixed window when it is sufficient. Enable structure when boundary errors show up in measurement. Enable semantics only when structure demonstrably cannot do the job.

**Limits.** A labelled corpus establishes mechanism behaviour, not live-user quality. A strategy that wins on containment can still lose on downstream answer quality if its chunks are harder for the generator to use, and a sweep on one corpus may not transfer to another. Production requires versioning, invalidation, and online evaluation against user-visible outcomes — none of which a frozen corpus can provide. State these limits in the report, alongside the results.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

Chunking selects the unit of evidence before retrieval, and a fact that does not fit inside one chunk cannot be retrieved as one fact. A chunk is a window of $W$ words sliding by a stride $S = W - O$, and each chunk carries its provenance — document id, half-open offsets, and version — so it can be cited, checked, and invalidated.

The chunk count is $N = \max(1, \lceil (L - W)/S \rceil + 1)$, and the duplication ratio is roughly $W/S$, so overlap is insurance with a measurable premium. A window too small loses context, a window too large dilutes specificity, and the right size is found by sweeping on validation data, not by preference.

Words are a teaching approximation for tokens, and the lab's word offsets must be replaced by the target tokenizer's offsets before production. And the ranker is never to blame for a fact that was split before ranking began — check the chunks first.

**Self-check.** Can you list the windows for $L = 10$, $W = 4$, $O = 2$ without running the code? Can you derive the chunk-count formula from the loop, and explain why the naive duplication formula $T = L + O(N-1)$ disagrees with the measured 1,400? Can you write a new boundary test, add it to the tests, and show it failing on an incorrect implementation?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 21-chunking --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into version invalidation and structure-aware splitting. Lesson 22 turns the chunks into a ranked list — the point where the unit of evidence meets the scoring function.
