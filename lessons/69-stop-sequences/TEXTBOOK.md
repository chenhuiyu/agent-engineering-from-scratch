# Stop sequences: ending the stream at the right token

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Core · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lessons 01–04 and Lesson 19, especially streaming (Lesson 19)

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have traced a stop sequence across a chunk boundary by hand and in code, and you will know exactly which tokens may be emitted and which must be held back.

Second pass: Sections 5–9, then enumerate every chunk split of a short stream and check that the answer never changes. The mathematics in Sections 6 and 8 is the reason the code in Section 4 looks the way it does. Read them in that order and the buffer will feel earned rather than arbitrary.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A question that needs a clean ending](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the collector](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: why does the buffer never hold too much?](#chapter-section-6)
- [7. From code to the failure function](#chapter-section-7)
- [8. The mathematics of earliest match](#chapter-section-8)
- [9. The cost of rescanning the stream](#chapter-section-9)
- [10. One stop, many stops, and no stops](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A question that needs a clean ending

The stop pattern is [2, 3]. You receive 2 and then 4. When is it safe to release 2 to the caller?

![Three-panel example: Possible pattern start — Read 2 — Hold it instead of emitting it / Next token mismatches — Then read 4 — The two tokens are not a stop / Release the safe tokens — Emit 2, 4 — Had 3 arrived, neither would be emitted](../../docs/diagrams/textbook/69-mobile-example.svg)
**Figure 69.1.** Had 3 arrived, neither would be emitted.

Imagine you stream a model's answer to a user, token by token, as it arrives. The model is supposed to stop after the answer, and the stop signal is a fixed sequence of tokens — say `END`, or in this chapter's token IDs, the sequence $[2, 3]$. The problem is that the tokens do not arrive in one piece.

They arrive in chunks, and a chunk boundary can fall in the middle of the stop sequence: one chunk ends with $2$ and the next begins with $3$. If you search each chunk separately for the stop sequence, you will miss it. The $2$ sits at the end of one chunk, the $3$ sits at the start of the next, and neither chunk contains $[2, 3]$ on its own.

The stop text leaks into the output, the stream keeps going, and the user sees the model's private stop signal on screen.

You could wait for the whole stream before emitting anything. That works, but it destroys the point of streaming: the user waits for the entire answer before seeing a single token. You could search the concatenated stream so far after every chunk. That also works, but it rescans everything after every chunk, and the cost grows with the stream.

The right design is a buffer with one rule: **never emit a token that might still turn out to be part of the stop sequence**. Hold back any suffix of what you have seen that is also a prefix of the stop sequence, and emit everything else immediately. When the stop sequence completes, stop — discard the buffer, do not read any more chunks, and report that the stop was found.

When the stream ends without a stop, flush the buffer: a partial match at the end of the stream is just ordinary output.

> **Key idea.** Hold back what might still become the stop sequence; emit everything else at once. If you remember one sentence from this chapter, remember that one.

This chapter studies the simplest version of that idea: one stop sequence, a stream of token chunks, and a buffer that is never longer than the stop sequence itself. It is the toy version, but every part of the real version is already visible in it — the cross-chunk match, the overlapping prefix, the flush at end of stream, and the rule that nothing is read after the stop.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any formula, there are five ideas. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and the buffer will look like a trick.

### stream

A stream is a sequence of chunks, where each chunk is a list of tokens. Here a token is one element, such as the integer $2$ or the character `"E"`, and a chunk is one delivery from the source: `[[1, 2], [3, 4]]` is a stream of two chunks, the first holding tokens $1$ and $2$, the second holding tokens $3$ and $4$. The stream is read in order, one chunk at a time, and a chunk boundary is an artifact of delivery, not of content.

### stop sequence

A stop sequence, written $S$, is a fixed nonempty sequence of tokens that ends the output. Here $S = [2, 3]$ is the running example: the token $2$ followed by the token $3$. The stop sequence is a pattern to match against the concatenated stream, and the match is defined on the token sequence, not on the chunks: a stop that straddles a chunk boundary is still a stop.

### buffer

The buffer, written $B$, is the list of tokens seen so far that have not yet been emitted, because they might still become the stop sequence. Here $B$ is always a prefix of the stop sequence $S$: every token in $B$ matches the beginning of $S$, in order. The buffer is the memory of the matcher — everything it needs to remember about the past, and nothing more.

### earliest match

The earliest match is the first position in the concatenated stream where the stop sequence completes. Here the output is everything before that position, and everything from the stop sequence onward — including any tokens in later chunks — is discarded. If the stop sequence never completes, there is no match, and the output is the whole stream.

### flush

A flush happens at the end of the stream, when no more chunks will arrive. Here the buffer is appended to the output, because a partial match that never completed is ordinary output, not a stop. Flushing is the only way buffered tokens reach the user without a match, and it happens exactly once, at the end.

Notice what is missing from these definitions. There is no KMP automaton, no Aho-Corasick machine for multiple patterns, no byte-to-token alignment. That is deliberate. This chapter isolates one component — online matching of a single stop sequence — and studies it until it is boring. Multiple stop sequences add a failure-link automaton around it, and Section 10 says exactly where that machine plugs in.

One more distinction, because it prevents a common confusion later: matching is at **token granularity**, not substring granularity. The function compares whole tokens for equality. A chunk containing the single string token `"abE"` does not contain the token `"E"`, so a stop sequence of `["E", "N", "D"]` does not match inside it — verified by running the code, which returns the whole stream unstopped.

If your tokens are characters, the same code matches character by character; if your tokens are words, it matches word by word. The matcher sees tokens, never the insides of tokens.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us trace the matcher by hand for one small stream. Take the stream `[[1, 2], [3, 4]]` and the stop sequence $S = [2, 3]$. Here the first chunk holds tokens $1$ and $2$, the second holds tokens $3$ and $4$, and the stop sequence is the token $2$ followed by the token $3$.

The stop straddles the chunk boundary: the $2$ is the last token of the first chunk and the $3$ is the first token of the second. Work through each token slowly, because every later section refers back to this trace.

**Token $1$.** The buffer is empty. Append $1$: the buffer is $[1]$. Is $[1]$ a prefix of $S = [2, 3]$? No — $S$ starts with $2$. So $1$ cannot be part of a stop, and it is emitted immediately. Output so far: $[1]$. Buffer: $[]$.

**Token $2$.** Append $2$: the buffer is $[2]$. Is $[2]$ a prefix of $S$? Yes — it is the first token of $S$. So $2$ might still become a stop, and it is held back. Output so far: $[1]$. Buffer: $[2]$.

**Token $3$, first token of the second chunk.** Append $3$: the buffer is $[2, 3]$. Is $[2, 3]$ equal to $S$? Yes. The stop sequence has completed. The matcher returns the output $[1]$ and the flag `True`, and it never reads the token $4$ — or any later chunk. The $2$ and the $3$ are discarded, not emitted.

| Token | Buffer after appending | Action |
|---|---|---|
| $1$ | $[1]$, not a prefix of $S$ | Emit $1$ |
| $2$ | $[2]$, a prefix of $S$ | Hold |
| $3$ | $[2, 3]$, equal to $S$ | Stop, return $([1], \text{True})$ |
| $4$ | never read | Discarded with the rest of the stream |

Three things in this table deserve attention.

First, **the $2$ was held back for exactly one token**. It could not be emitted when it arrived, because the next token might have been $3$. It was not held forever: as soon as $3$ arrived, the match resolved. Holding back is temporary by design, and the buffer is the place where "not yet decided" lives.

Second, **the token $4$ was never read**. The matcher stopped inside the second chunk, after $3$, and returned without touching $4$. This matters when the stream is a live generator: reading past the stop would pull tokens the caller never asked for, and could trigger work — or charges — for output that will be discarded. The test in [test_lab.py](test_lab.py) checks exactly this with a generator that raises if it is read after the stop.

Third, **the output is $[1]$, not $[1, 2]$**. The $2$ is part of the stop sequence, so it is not output. A matcher that emitted the $2$ when it arrived and then "took it back" on seeing the $3$ would have shown the user a token it later retracted — which, in a streamed display, means flicker, and in a logged transcript, means a token that appears and then un-appears. Holding back is what makes the output prefix-stable: once a token is emitted, it stays emitted.

### The no-match run, worked by hand

Now the same machinery with no stop. Take the stream `[[1, 2], [4]]` and the same stop sequence $S = [2, 3]$. Token $1$ is emitted, token $2$ is held in the buffer $[2]$, and then token $4$ arrives. Append $4$: the buffer is $[2, 4]$. Is $[2, 4]$ a prefix of $S$?

No — $S$ starts $[2, 3]$, and the second token differs. So the buffer must be resolved: the $2$ is emitted, because no continuation starting with $2$ can still match, and the $4$ is checked on its own: $[4]$ is not a prefix of $S$ either, so it is emitted too.

The stream ends, the buffer is empty, and the result is $([1, 2, 4], \text{False})$. The `False` says no stop was found, and the whole stream — including the $2$ that was once suspected — is output.

### The overlap run, worked by hand

Now the case that breaks naive matchers. Take the stream `[[2, 2, 3]]` and $S = [2, 3]$. Token $2$ arrives: the buffer is $[2]$, a prefix of $S$, held. A second token $2$ arrives: the buffer is $[2, 2]$. Is $[2, 2]$ a prefix of $S = [2, 3]$?

No. So the buffer is resolved from the front: emit the first $2$, leaving the buffer $[2]$, which is a prefix of $S$ — the second $2$ might still start a stop. Then token $3$ arrives: the buffer becomes $[2, 3]$, which equals $S$, and the matcher stops. The result is $([2], \text{True})$: the first $2$ is output, the second $2$ and the $3$ are the stop.

A matcher that discarded the whole buffer on a mismatch would have thrown away the second $2$ — and with it, the stop. A matcher that searched each chunk for $[2, 3]$ as a contiguous block would have found it here, but it would have missed the cross-chunk case above. Only the buffer handles both.

![Checkpoint on a conveyor belt](../../docs/diagrams/textbook/69-conveyor-gate.svg)
**Figure 69.2.** The gate holds token 2 as a possible stop, lets 1 through, and stops at 3 — token 4 is never read.

### The character run, worked by hand

The same code works on characters, which is how the textbook stop word is usually shown. Take the chunks `[["a", "b", "E"], ["N"], ["D", "t", "a", "i", "l"]]` and the stop sequence $S = [\text{"E"}, \text{"N"}, \text{"D"}]$. The tokens `"a"` and `"b"` are emitted. The token `"E"` is held: it is a prefix of $S$.

The next chunk is `["N"]`: the buffer becomes `["E", "N"]`, still a prefix, still held. The next chunk starts with `"D"`: the buffer becomes `["E", "N", "D"]`, which equals $S$, and the matcher stops. The result is `(["a", "b"], True)`. The tail `"tail"` is never read, and the letters `E`, `N`, `D` never reach the user.

Run it and confirm — and note the granularity again: this works because each chunk holds single characters. If the first chunk had held the single string token `"abE"` instead, the matcher would compare the whole token `"abE"` against `"E"`, find no match, and return the entire stream unstopped.

<a name="chapter-section-4"></a>

## 4. Building the collector

Here is the complete teaching implementation. It is eleven lines long, and you should read every one of them, because there is nothing else hiding behind it — no automaton, no regular expression, no hidden state.

```python
def collect(chunks, stop):
    stop = list(stop)
    if not stop:
        raise ValueError("empty stop")
    buf = []
    out = []
    for chunk in chunks:
        for t in chunk:
            buf.append(t)
            if buf == stop:
                return out, True
            while buf and buf != stop[:len(buf)]:
                out.append(buf.pop(0))
    return out + buf, False
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

`stop = list(stop)` normalizes the stop sequence into a list, so the caller may pass a tuple or any other sequence. `if not stop: raise ValueError("empty stop")` rejects an empty stop sequence. Here an empty stop would match everywhere — or nowhere, depending on the convention — and either convention is a caller error disguised as a parameter. The guard exists so that a meaningless stop fails loudly before any token is read.

`buf = []` and `out = []` create the two accumulators. The buffer holds tokens that might still become the stop; the output holds tokens that are decided. The two lists are disjoint, and together they always hold exactly the tokens read so far: every token goes into the buffer first, and from there either into the output or into the discard pile when the stop completes.

The loops read the stream one token at a time: `for chunk in chunks` pulls chunks in order, and `for t in chunk` walks the tokens inside a chunk. The nesting is the whole point of the design: the matcher does not care where chunk boundaries fall, because it processes tokens, not chunks. A stop that straddles a boundary is found by the same code path as a stop inside a chunk.

For each token, `buf.append(t)` adds it to the buffer, and `if buf == stop: return out, True` checks whether the stop has completed. Here the comparison is list equality: the buffer equals the stop sequence exactly, token for token. When it does, the function returns immediately — the output so far and the flag `True` — without reading any further token from the current chunk or any further chunk. That early `return` is the no-read-after-stop guarantee, and it is the reason the generator test in [test_lab.py](test_lab.py) passes.

If the stop has not completed, the `while` loop resolves the buffer: `while buf and buf != stop[:len(buf)]: out.append(buf.pop(0))`. Here `stop[:len(buf)]` is the prefix of the stop sequence of the same length as the buffer, and the loop runs while the buffer is nonempty and is not such a prefix.

Each iteration pops the front token of the buffer and emits it. The loop stops as soon as the buffer is a prefix of the stop — possibly empty, possibly a single token — which means every remaining buffered token might still become part of a stop. Read the loop as a promise: **when it finishes, the buffer is a prefix of the stop sequence, or it is empty**. That invariant is the subject of Section 6.

Finally, `return out + buf, False` handles the end of the stream. The chunks are exhausted, no stop was found, and the buffer is flushed: whatever partial match was held back is ordinary output, appended after everything already emitted. The `False` says no stop occurred, and the caller can distinguish a clean end of stream from a stopped one.

### Trying it with the five cases

Run the cases from Section 3 through the function and check that the answers match your hand computation:

```python
assert collect([[1, 2], [3, 4]], [2, 3]) == ([1], True)
assert collect([[1, 2], [4]], [2, 3]) == ([1, 2, 4], False)
assert collect([[2, 2, 3]], [2, 3]) == ([2], True)
assert collect([["a", "b", "E"], ["N"], ["D", "t", "a", "i", "l"]], ["E", "N", "D"]) == (["a", "b"], True)
assert collect([["a", "b", "a", "X"]], ["a", "b", "a", "b"]) == (["a", "b", "a", "X"], False)
```

These assertions are the contract, written as checks. If your implementation in [exercise.py](exercise.py) passes them, it agrees with the hand computation. Run them with `python scripts/check.py 69-stop-sequences --exercise`. The test file [test_lab.py](test_lab.py) checks the first three rows, plus the no-read-after-stop case: a generator that yields `[1]` and then raises if read again must return `([], True)` for the stop `[1]`.

### Two more cases worth tracing by hand

First, a partial match at end of stream: `collect([["a", "b", "a", "X"]], ["a", "b", "a", "b"])` returns `(["a", "b", "a", "X"], False)`. Here the buffer grows to `["a", "b", "a"]` — a prefix of the stop — and then the token `"X"` breaks it. The `while` loop pops all four tokens into the output, the stream ends, and the flush appends nothing, because the buffer is empty.

The partial match is emitted as ordinary text. If the input had been `["a", "b", "a", "b", "!"]` instead, the buffer would have completed the stop at the fourth token and returned `([], True)` without ever reading `"!"`. Run both and confirm.

Second, a stop of length one: `collect([[1, 2, 3]], [2])` returns `([1], True)`. Here the buffer never holds more than one token, because a single-token stop either matches immediately or not at all. The general bound from Section 6 says the buffer holds at most $|S| - 1$ tokens, and $|S| - 1 = 0$ here — which is the same fact, stated as a number.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A matcher that only works when the inputs are clean is a demo. The interesting part of the design is the failure modes, because a streaming pipeline meets far more confusing inputs in production than clean ones. There are four failure modes in this chapter, and one silent danger outside the code.

**An empty stop sequence.** An empty `stop` raises `ValueError` before any chunk is read. Here an empty stop has no agreed meaning — it could be read as "stop immediately" or as "never stop" — and either reading would surprise the caller. The guard exists so that the ambiguity fails loudly at the call site instead of silently producing an empty output or an infinite stream.

**Reading after the stop.** The `return` inside the token loop exits before the next token is pulled, so a generator stream is never advanced past the stop. Here the test in [test_lab.py](test_lab.py) makes this checkable: a generator that yields `[1]` and raises `AssertionError("read after stop")` on any further read must still return `([], True)` for the stop `[1]`.

If your implementation collected all chunks into a list first, or read ahead by one chunk, that test would fail — and in production, the extra read could mean a wasted model call or a charge for tokens nobody wanted.

**A partial match at end of stream.** When the stream ends with the buffer holding a proper prefix of the stop, the flush emits it: `out + buf`. Here the buffered tokens are ordinary output — the stop never completed, so there is no stop to report. The failure mode is the opposite choice: discarding the buffer at end of stream, which would silently delete the tail of the output.

The `collect([["a", "b", "a", "X"]], ["a", "b", "a", "b"])` case checks this: the result must be `(["a", "b", "a", "X"], False)`, with all four tokens present.

**An overlapping prefix discarded too eagerly.** When the buffer is not a prefix of the stop, the `while` loop pops from the front one token at a time and rechecks — it does not clear the buffer. Here the `[[2, 2, 3]]` case is the test: after the second $2$ arrives, the buffer $[2, 2]$ is not a prefix of $[2, 3]$, so the first $2$ is emitted and the second $2$ stays buffered, because $[2]$ is a prefix.

A matcher that cleared the whole buffer on a mismatch would emit both $2$ tokens and miss the stop entirely. The front-pop-and-recheck is the smallest correct repair, and it is the reason the overlap case works.

> **Common mistake.** Searching each chunk separately for the stop sequence. A per-chunk search finds stops that lie inside a chunk and misses stops that straddle a boundary — which is exactly the case streaming exists to handle. The buffer exists because chunk boundaries are meaningless to the content. Any implementation that treats a chunk as the unit of matching has already lost the cross-chunk case.

**The silent danger: token granularity.** Nothing in this chapter's code checks whether your tokens are the right unit for the stop you want. If the stop is the word `END` but the stream delivers the single token `"abE"` followed by `"N"`, the matcher compares whole tokens, finds no match, and returns the whole stream unstopped — verified by running the code.

If the stop is a UTF-8 string but the stream delivers bytes split mid-character, the matcher compares bytes, and a stop split across a character boundary is invisible to it. The matcher is correct for the token stream it is given. Whether that token stream is the right representation of the text is a separate decision, and it is made upstream, by the tokenizer and the chunker, not inside the matcher.

<a name="chapter-section-6"></a>

## 6. The hard question: why does the buffer never hold too much?

So far we have used the buffer. Now let us prove its two properties, because the proof is where the buffer stops looking like a hack and starts looking like the only data structure the job needs.

**Property 1 — the invariant.** After processing each token, the buffer is a prefix of the stop sequence, or it is empty. Here a prefix of $S$ means the first $k$ tokens of $S$ for some $k$, and the empty list is the prefix with $k = 0$. The proof is by induction over tokens.

Before any token is read, the buffer is empty, which is a prefix. Suppose the invariant holds before a token arrives. The token is appended, and then the `while` loop runs while the buffer is nonempty and is not a prefix of $S$. Each iteration removes the front token, shortening the buffer by one.

The loop can only stop in two ways: the buffer becomes empty, which is a prefix, or the buffer becomes a prefix of $S$. Either way the invariant holds after the token. The `return` on a completed stop exits before the loop, so it needs no case of its own.

**Property 2 — the bound.** The buffer holds at most $|S| - 1$ tokens, where $|S|$ is the length of the stop sequence. Here $|S| - 1$ is one less than the stop length: for $S = [2, 3]$, at most $1$ token is ever buffered; for a stop of length $4$, at most $3$.

The reason follows from the invariant and the early return: if the buffer ever reached length $|S|$, it would be a prefix of $S$ of full length, which means it would equal $S$ — and the equality check fires before the `while` loop, returning immediately. So the buffer is a *proper* prefix of $S$ at every moment it is observed, and a proper prefix of a sequence of length $|S|$ has at most $|S| - 1$ tokens.

The bound is the reason the matcher is safe to run on an unbounded stream. The memory it needs does not grow with the stream: it is bounded by the stop sequence, which is fixed. A matcher that buffered the whole stream — or even the whole output — would grow without bound. This one holds at most $|S| - 1$ tokens, emits everything else, and forgets it. That is the entire memory story.

There is a second consequence worth stating plainly. The bound is also a latency bound: the output lags the input by at most $|S| - 1$ tokens. A token is emitted as soon as it is known not to be part of a stop, and the only tokens ever delayed are the ones in the buffer — at most $|S| - 1$ of them.

For a stop of length $3$, the user sees everything except possibly the last $2$ tokens, which arrive as soon as the next token resolves them. Streaming stays streaming: the delay is constant, not proportional to the stream.

![The buffer: two tokens wide](../../docs/diagrams/textbook/69-buffer-box.svg)
**Figure 69.3.** The buffer never holds more than |S| − 1 tokens: a narrow gate the whole stream passes through.

One more consequence deserves a line of its own. The invariant is what makes the `while` loop correct, and the `while` loop is what maintains the invariant — the two are the same fact viewed from two sides. If you ever modify the matcher, preserve the invariant first and the code second: any change that lets the buffer hold a non-prefix of $S$ has broken the matcher, even if every test still passes, because the next token will be judged against a buffer that means nothing.

<a name="chapter-section-7"></a>

## 7. From code to the failure function

Up to now the buffer has been repaired by popping from the front and rechecking. It is useful to step back and describe the same computation as a failure function, because the failure function makes the cost structure explicit — and explicit costs can be engineered.

Define the failure function $\pi$ for the stop sequence $S$ as follows: for each position $k$ in $S$, $\pi(k)$ is the length of the longest proper prefix of $S$ that is also a suffix of the first $k$ tokens of $S$. Here a proper prefix is a prefix shorter than the whole sequence, a suffix is an ending segment, and $\pi(k)$ is a number between $0$ and $k - 1$.

For $S = [2, 3]$, the values are $\pi(1) = 0$ and $\pi(2) = 0$: no proper prefix of $[2, 3]$ is also a suffix of $[2]$ or of $[2, 3]$. For the overlapping stop $S = [\text{"a"}, \text{"b"}, \text{"a"}, \text{"b"}]$, the values are $\pi(1) = 0$, $\pi(2) = 0$, $\pi(3) = 1$, and $\pi(4) = 2$: the first three tokens end with `"a"`, which is the prefix of length $1$, and the full sequence ends with `"ab"`, the prefix of length $2$.

The failure function is the table version of the `while` loop. When a mismatch happens after $k$ tokens of the stop have matched, the loop pops tokens from the front until the remaining buffer is a prefix of $S$. The failure function jumps directly to that length: instead of popping one token at a time and rechecking, it looks up $\pi(k)$ and keeps the longest prefix that could still match.

For $S = [2, 3]$, the jump is always to $0$ — a mismatch discards everything — which is why the teaching code's loop is short in practice. For $S = [\text{"a"}, \text{"b"}, \text{"a"}, \text{"b"}]$, the jump matters: after matching `"aba"` and seeing `"X"`, the buffer falls back to length $1$ — the suffix `"a"` — instead of to $0$, preserving the partial match that a front-pop loop would have to rediscover one token at a time.

This is the Knuth-Morris-Pratt algorithm, KMP, in miniature: the buffer plus the failure function is a KMP automaton with one pattern. The teaching implementation uses the loop instead of the table, which is the right teaching choice — the loop is obviously correct, because it checks the definition directly — but the table is the right production implementation, and Section 9 prices the difference.

Multiple stop sequences generalize the same idea to Aho-Corasick, where the failure function becomes failure links between patterns, and the buffer holds the longest suffix matching a prefix of *any* pattern.

The failure function also explains why the overlap case works. In the `[[2, 2, 3]]` trace, the buffer $[2, 2]$ fails against $[2, 3]$, and the loop pops one $2$ and finds that $[2]$ is a prefix. The failure function for $[2, 3]$ says $\pi(2) = 0$ for the full match, but the loop's recheck is subtler: it does not ask "what is the longest prefix that is a suffix of the matched portion" — it asks "what is the longest prefix that is a suffix of the remaining buffer", and the remaining buffer after popping one token is $[2]$, which is a prefix of length $1$.

The two formulations agree on the result and differ in the mechanism: the loop recomputes by trying, the table looks up by construction. When the patterns get longer, the table wins; when they are short, the loop is clearer.

<a name="chapter-section-8"></a>

## 8. The mathematics of earliest match

Everything so far has been about one token. Now step back and prove that the matcher finds the earliest match, because that proof is the guarantee the whole chapter rests on.

Define the concatenated stream $T = (t_1, t_2, \ldots, t_n)$, where $t_i$ is the $i$-th token and $n$ is the total number of tokens. Define the output of the matcher as the tokens emitted before it stops, or all tokens if it never stops. The claim is: **the matcher stops exactly at the first position where the stop sequence completes, and emits exactly the tokens before that position**.

The proof has two halves. First, the matcher never emits a token that belongs to the earliest match. A token is emitted only from the front of the buffer, and the buffer always holds a suffix of the tokens read so far. Suppose the earliest match ends at position $j$, so the tokens $t_{j-|S|+1}$ through $t_j$ are the stop sequence.

Any token before position $j - |S| + 1$ cannot be part of the match, and the buffer's front-pop emits such tokens as soon as the buffer stops being a prefix of $S$ — which happens at the latest when a token arrives that breaks the prefix. Tokens inside the match window are never popped, because while the match is building, the buffer is a prefix of $S$ at every step, so the `while` loop does not run.

The first time the buffer equals $S$, the matcher returns, and nothing inside the window has been emitted.

Second, the matcher never stops anywhere else. It returns only when the buffer equals $S$, and the buffer equals $S$ exactly when the last $|S|$ tokens read are the stop sequence — which is the definition of the stop completing. The first such return is therefore the first completion, which is the earliest match.

And it never misses one: the invariant guarantees the buffer holds the longest suffix of the read tokens that is a prefix of $S$, so if the stop has completed at any point, the buffer holds it — the buffer is not a lossy summary, it is exactly the suffix that matters.

Why does the earliest match matter, rather than any match? Because the output is defined as everything before the stop, and a later match would include the earlier stop's tokens in the output — including the stop text itself. Consider a stream where the stop sequence occurs twice: the first occurrence ends the output, and everything after it, including the second occurrence, is discarded.

A matcher that found the last match instead would leak the first stop sequence into the output. Earliest is not a preference. It is the definition of where the output ends.

The same argument gives the flush its justification. If the matcher reaches the end of the stream without returning, no completion ever occurred, so every token read is before any match — there is no match — and the correct output is all of them. The buffer at that point holds a proper prefix of $S$, which is a suffix of the stream, and appending it to the output completes the whole stream. Nothing is lost, nothing is invented, and the flag `False` reports exactly what happened.

Finally, the count that makes the guarantee checkable. For the stop $S = [2, 3]$ and the stream $[1, 2, 3]$, there are $2^{3-1} = 4$ ways to split the stream into chunks — the boundaries after token $1$ and after token $2$ are each either present or absent — and the matcher returns $([1], \text{True})$ for all four: `[[1, 2, 3]]`, `[[1], [2, 3]]`, `[[1, 2], [3]]`, and `[[1], [2], [3]]`.

All four were verified by running the code. That is the partition-invariance property, and Section 12 asks you to prove it by enumeration rather than by assertion.

<a name="chapter-section-9"></a>

## 9. The cost of rescanning the stream

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what the matcher costs, and when that cost starts to matter.

The teaching implementation's `while` loop pops from the front of a Python list, and `list.pop(0)` costs time proportional to the length of the list, because every remaining element shifts down by one. But the list is the buffer, and the buffer holds at most $|S| - 1$ tokens, so each pop costs at most $|S| - 1$ shifts.

More importantly, each token enters the buffer once and leaves it at most once — it is either emitted by a pop or discarded by a stop or flushed at the end. So the total number of pops across the whole stream is at most $n$, where $n$ is the number of tokens, and the total work of the loop is at most $n \times (|S| - 1)$ shifts in the worst case, and $O(n)$ token visits in the amortized sense: each token is handled a constant number of times, no matter how long the stream is.

The matcher is linear in the stream, with a constant factor that depends on the stop length.

Work it out for numbers you can feel. Take a stream of $n = 1{,}000{,}000$ tokens and a stop sequence of length $|S| = 4$. The buffer never holds more than $3$ tokens, the total pops are at most $1{,}000{,}000$, and the total shift work is at most $1{,}000{,}000 \times 3 = 3{,}000{,}000$ element moves.

That is arithmetic from the bound, not a benchmark — the real number depends on the list implementation and on how often the buffer actually fills — but the scaling is the point: the cost is linear in the stream and the memory is constant in the stream.

Compare that with the naive alternative: after every chunk, search the entire concatenated stream so far for the stop sequence. After $k$ chunks of average size $c$, the stream so far has $k \times c$ tokens, and searching it costs about $k \times c \times |S|$ comparisons. Summed over $k = 1$ to $K$ chunks, the total is about $|S| \times c \times K^2 / 2$ — quadratic in the number of chunks.

For $K = 1{,}000$ chunks of $c = 10$ tokens and $|S| = 4$, that is roughly $4 \times 10 \times 1{,}000^2 / 2 = 20{,}000{,}000$ comparisons, against the buffer's $10{,}000$ token visits. The rescan multiplies the stream by itself; the buffer touches each token once. The lesson is the same as in Lessons 64 and 65: a per-step cost repeated across a stream becomes a structural problem, and the fix is a small piece of state — here, the buffer — that remembers exactly what matters and nothing more.

There is a second cost, and it is paid by the caller rather than the matcher. The matcher returns as soon as the stop completes, which means the caller must be prepared to stop reading — to cancel the generator, close the connection, or abandon the remaining chunks. A caller that keeps reading after the matcher returns has defeated the no-read-after-stop guarantee from the other side: the tokens were not consumed by the matcher, but they were still produced, and producing them may have cost a model call. The guarantee is a contract with two sides, and the caller's side is to stop asking.

![Two piles of coins: quadratic vs linear](../../docs/diagrams/textbook/69-cost-coins.svg)
**Figure 69.4.** Rescanning after every chunk grows quadratically; one buffer pass grows linearly.

Notice the pattern across Sections 8 and 9. Both are the same kind of argument: a small per-token cost, repeated across a stream, becomes a structural problem. The response is also the same in both cases: do not just try harder. Change the structure — a bounded buffer instead of a rescan, a failure table instead of a front-pop loop. That is what streaming engineering is.

<a name="chapter-section-10"></a>

## 10. One stop, many stops, and no stops

Three matchers sit on the same spectrum, and choosing between them is easier once you have seen the buffer working. They differ in one thing: how many patterns they watch for.

**No matcher** watches for nothing. The stream is emitted as it arrives, and stopping is the caller's problem — a token budget, a timeout, a maximum length. It is simple, it is fast, and it is the right choice when the output has a natural end the model already marks, such as its own end-of-sequence token. Its weakness is the one from Section 1: a model that does not stop on its own will keep generating, and the caller discovers the problem only after the compute is spent.

**One stop sequence** watches for a single pattern with a single buffer, which is this chapter. It is the right choice when the end of the output is one fixed string — `END`, a closing tag, a delimiter the prompt defines. Its weakness is the one Section 5 named: it matches tokens, not text, so a stop split across token boundaries or character boundaries is invisible to it, and a second stop sequence needs a second matcher.

**Many stop sequences** watch for a set of patterns with an Aho-Corasick automaton: one buffer, failure links between patterns, and the earliest completion of any pattern wins. It is the right choice when the output can end in several ways — any of several delimiters, or any of several tool-call closings.

Its weakness is complexity: the automaton must be built from the pattern set, the failure links must be correct, and the earliest-match rule must be defined across patterns that can overlap each other. Aho-Corasick is the method you reach for when one pattern is not enough, and not before.

These three compose in practice, not in theory: a single-stop matcher can sit in front of a token budget, and a multi-pattern matcher can sit behind it as a safety net. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Start with no matcher and a token budget when the model usually stops on its own. Add one stop sequence when the end of the output is a fixed string you can name. Add many stops only when the output genuinely ends in several different ways. Never build an automaton for a job one buffer can do.

The common failure is the reverse: building a multi-pattern matcher for a single delimiter, and discovering in production that the failure links have a bug no test caught, while the single-pattern buffer would have been ten lines and obviously correct. The buffer is the last place to add complexity, not the first.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real streams.

> **Misunderstanding 1 — "Search each chunk for the stop sequence."** No. A stop that straddles a chunk boundary appears in no single chunk. The buffer exists because chunk boundaries are meaningless to the content. Per-chunk search finds the easy stops and misses exactly the ones streaming exists to handle.

> **Misunderstanding 2 — "Emit tokens as soon as they arrive."** No. A token that might still become part of the stop must be held back until the next token resolves it. Emitting early means retracting later, and a retracted token in a streamed display is flicker, while in a transcript it is a token that appears and then un-appears. Hold back, then emit once.

> **Misunderstanding 3 — "A partial match at end of stream is a stop."** No. A partial match that never completes is ordinary output, and the flush emits it. Discarding the buffer at end of stream silently deletes the tail of the output. The flag `False` means "no stop", not "output truncated".

> **Misunderstanding 4 — "The buffer can grow with the stream."** No. The buffer holds at most $|S| - 1$ tokens, where $|S|$ is the stop length, and it holds that many only while a partial match is open. The memory of the matcher is bounded by the stop sequence, not by the stream — that is the whole point of the design.

> **Misunderstanding 5 — "Matching text is the same as matching tokens."** No. The matcher compares whole tokens for equality. A stop split across token boundaries — a multi-character token that contains the stop's first letter, or a UTF-8 character split across bytes — is invisible to it. Whether the token stream is the right representation of the text is decided upstream, by the tokenizer and the chunker.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of tracing the buffer by hand before trusting code.

### Q1 · Beginner: trace the cross-chunk stop

**Question.** Trace `collect([[1, 2], [3, 4]], [2, 3])` token by token, and give the result. Here $S = [2, 3]$ is the stop sequence and the output is the tokens emitted before the stop.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Token $1$: the buffer becomes $[1]$, which is not a prefix of $S$, so $1$ is emitted. Token $2$: the buffer becomes $[2]$, which is a prefix of $S$, so $2$ is held. Token $3$: the buffer becomes $[2, 3]$, which equals $S$, so the matcher returns `([1], True)` without reading token $4$. The $2$ and the $3$ are the stop, not output.

**Answer.** `([1], True)`.

**What this teaches.** The buffer is where "not yet decided" lives, and the return happens inside the chunk, not between chunks. If you answered `([1, 2], True)`, you emitted the $2$ before knowing whether the $3$ would follow. If you answered `([1], False)`, you missed that the stop completed across the boundary.

</details>

### Q2 · Calculation: the buffer bound and the lag

**Question.** A stop sequence has length $|S| = 4$. How many tokens can the buffer hold at most, and how many tokens can the output lag the input by? Here $|S|$ is the stop length and the lag is the number of tokens read but not yet emitted.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The buffer is always a proper prefix of $S$ when it is observed, because the equality check returns before a full-length buffer could be kept. A proper prefix of a sequence of length $4$ has at most $3$ tokens, so the buffer holds at most $|S| - 1 = 3$ tokens.

The output lags the input by exactly the number of tokens in the buffer — everything read and not yet emitted is buffered — so the lag is at most $3$ tokens as well. For the running example $S = [2, 3]$ with $|S| = 2$, the buffer holds at most $1$ token, which is the $2$ held for one step in the Section 3 trace.

**Answer.** At most $3$ tokens buffered, and at most $3$ tokens of lag.

**What this teaches.** The bound is a memory bound and a latency bound at once: the matcher needs constant memory and delays the output by a constant. A design whose buffer grew with the stream would fail both, and the failure would show up as memory growth on long streams and as visible delay to the user.

</details>

### Q3 · Coding: implement and test the no-read guarantee

**Question.** Implement `collect(chunks, stop)` and add tests for the cross-chunk stop, the no-match flush, and the guarantee that nothing is read after the stop.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The reference implementation is in [solution.py](solution.py): reject an empty stop, keep a buffer and an output, append each token to the buffer, return `(out, True)` the moment the buffer equals the stop, otherwise pop from the front while the buffer is not a prefix of the stop, and flush the buffer at end of stream with `(out + buf, False)`.

The tests in [test_lab.py](test_lab.py) check the cross-chunk case `([[1, 2], [3, 4]], [2, 3])`, the no-match case `([[1, 2], [4]], [2, 3])`, the overlap case `([[2, 2, 3]], [2, 3])`, and the no-read case. The no-read test is the one to study:

```python
def test_no_read_after(self):
    def chunks():
        yield [1]
        raise AssertionError("read after stop")
    self.assertEqual(collect(chunks(), [1]), ([], True))
```

Trace it: the generator yields the chunk `[1]`, the token $1$ is appended to the buffer, the buffer equals the stop `[1]`, and the function returns `([], True)` immediately. The generator is never resumed, so the `AssertionError` never fires. If your implementation read all chunks into a list first, the generator would be exhausted up front and the test would fail — and in production, the extra read would be a wasted model call.

**What this teaches.** Negative tests — tests that something *must not* happen — are how you prove a laziness guarantee. The generator that raises on a second read is the standard technique for proving that a consumer stopped consuming, and it is the same technique as the never-call test double in Lesson 6.

</details>

### Q4 · Intermediate: every split of one stream

**Question.** For the stream $[1, 2, 3]$ and the stop $S = [2, 3]$, enumerate all ways to split the stream into chunks, and give the result of `collect` for each. Here a split is a choice of chunk boundaries, and the result must not depend on the split.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The stream has two internal boundaries — after token $1$ and after token $2$ — and each is either present or absent, so there are $2^{2} = 4$ splits: `[[1, 2, 3]]`, `[[1], [2, 3]]`, `[[1, 2], [3]]`, and `[[1], [2], [3]]`. In every case the matcher processes the tokens $1$, $2$, $3$ in order: $1$ is emitted, $2$ is buffered, $3$ completes the stop, and the result is `([1], True)`.

All four were verified by running the code — the chunking changes nothing, because the matcher processes tokens, not chunks.

**Answer.** All four splits give `([1], True)`.

**What this teaches.** Partition invariance is the property that makes the matcher a stream matcher rather than a chunk matcher. If any split gave a different answer, the implementation would be depending on delivery artifacts, and a chunk boundary falling in a different place in production would change the output. Enumerating all splits of a short stream is the cheapest complete test of this property.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that the buffer matcher actually works, rather than merely passing its unit tests?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Generate all strings up to a small length over a two-token alphabet, and all stop sequences up to a small length, and for each pair, enumerate every chunk partition of the string. For each partition, run the buffer matcher and compare against a whole-stream oracle: concatenate the stream, find the earliest occurrence of the stop sequence by direct search, and slice the output there.

The two must agree on the output and on the flag for every string, every stop, and every partition. Then add the adversarial cases separately: a stop that is a prefix of another stop, a stop with a repeated prefix such as `["a", "b", "a", "b"]`, an empty stream, a stream that is exactly the stop, and a generator that raises if read after the stop.

If any case disagrees with the oracle, the buffer invariant is broken, and you should say so in the report rather than assuming the textbook is right.

**Limits.** Exhaustive enumeration over short strings establishes mechanism behavior, not production performance. It has one stop sequence, a tiny alphabet, no real tokenizer, no UTF-8 boundaries, and no live generator with latency or cancellation. A real deployment adds all five, and any of them can dominate the behavior of the matcher. State these limits in the report, alongside the results, and do not present toy numbers as evidence about a production streaming system.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

A stream is a sequence of chunks, a stop sequence is a fixed nonempty pattern, and the matcher holds back any suffix that is also a prefix of the stop while emitting everything else at once. The buffer invariant — after each token, the buffer is a prefix of the stop or empty — bounds the buffer at $|S| - 1$ tokens, which is a memory bound and a latency bound at once: for the running example $S = [2, 3]$, at most $1$ token is ever held, and the cross-chunk run `[[1, 2], [3, 4]]` returns `([1], True)` without ever reading the $4$.

The overlap run `[[2, 2, 3]]` returns `([2], True)` because the `while` loop pops from the front and rechecks instead of clearing the buffer, preserving the second $2$ that starts the stop. At end of stream without a stop, the buffer is flushed as ordinary output, so the no-match run `[[1, 2], [4]]` returns `([1, 2, 4], False)` with nothing lost.

And matching is at token granularity: a stop split across token or character boundaries is invisible to the matcher, and whether the token stream is the right representation is decided upstream, not inside the matcher.

**Self-check.** Can you trace `collect([[1, 2], [3, 4]], [2, 3])` token by token without looking at the table, including why the $4$ is never read? Can you state the buffer invariant and derive the bound $|S| - 1$ from it, including why the equality check must come before the `while` loop? Can you explain why a per-chunk search misses a cross-chunk stop, and what goes wrong if the buffer is cleared instead of popped from the front?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 69-stop-sequences --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into online matching across stream boundaries. Lesson 70 turns from stopping the stream to watching it — how to tell a live stream from a stalled one, and what to do when the tokens stop coming.
