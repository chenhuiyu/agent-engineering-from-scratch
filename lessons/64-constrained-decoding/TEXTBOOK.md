# Constrained decoding: only say what can still be finished

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Core · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lessons 01–04, especially LLM foundations (Lesson 04)

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have computed an allowed-next set by hand and in code, and you will know exactly when a generation is already doomed. Second pass: Sections 5–9, then follow the research protocol in [the deep dive](DEEP_DIVE.md) and change one variable at a time.

The mathematics in Sections 6 and 8 is the reason the code in Section 4 looks the way it does. Read them in that order and the mask will feel earned rather than arbitrary.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A question that needs a guardrail](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the allowed-next function](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: why mask before sampling, not repair after?](#chapter-section-6)
- [7. From code to a trie](#chapter-section-7)
- [8. The mathematics of counting completions](#chapter-section-8)
- [9. The cost of scanning every sequence](#chapter-section-9)
- [10. Masking, repair, and free generation](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A question that needs a guardrail

The only valid answers are CAT FOOD and CAT LITTER. Should the decoder allow CALL after producing CAT?

![Three-panel example: Keep an extendable prefix — CAT — FOOD and LITTER can complete it / Mask invalid successors — CAT CALL — No allowed answer starts this way / Stop at a valid endpoint — CAT FOOD — A complete answer may end](../../docs/diagrams/textbook/64-mobile-example.svg)
**Figure 64.1.** A complete answer may end.

Imagine you ask a chatbot to call a tool, and it must answer with JSON: `{"action": "lookup", "order": "A100"}`. The model writes `{"action": "lookup", "order": "A100"` — and then keeps going. It adds a chatty sentence. It forgets the closing brace. Your parser chokes, the tool never runs, and the user gets an error for a task the model basically understood.

You could fix it after the fact. Write a repair step: if the output is not valid JSON, ask the model to try again, or patch the string by hand. That works sometimes. But every repair is a second chance for the model to make a new mistake, and every retry costs another full generation.

Worse, some outputs cannot be repaired at all: once the model has written a token that no valid output can contain, no amount of patching later can undo it. The bad token is already in the string.

Constrained decoding fixes the problem before it happens instead of after. At each step, before the model samples its next token, the runtime looks at what has been written so far and asks: which tokens can still lead to a valid output? Tokens that cannot are masked out — their probability is set to zero — and the remaining probabilities are rescaled so they still add up to one. The model then samples only from tokens that keep a valid completion possible.

> **Key idea.** Do not repair invalid output. Prevent it. At every step, allow only tokens that can still be extended into a valid sequence, and rescale the probabilities over exactly those tokens. If you remember one sentence from this chapter, remember that one.

This chapter studies the simplest version of that idea: a finite language, a small fixed set of allowed token sequences. It is the toy version, but every part of the real version is already visible in it — the allowed set, the end-of-sequence sentinel, the renormalization, and the dead end where no token can save the generation.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any formula, there are five ideas. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and the mask will look like a trick.

### language

A language, written $L$, is a set of token sequences. Here $L$ is the set of all outputs we accept, each element of $L$ is one complete valid output, and a token sequence is a list of token IDs such as $[1, 2]$. In this chapter $L$ is finite: it has a fixed, enumerable list of members. A JSON grammar is not finite, but a fixed menu of tool calls is.

### prefix

A prefix is the beginning of a sequence: the tokens generated so far. Here a prefix of length $k$ is written $p = (p_1, p_2, \ldots, p_k)$, where each $p_i$ is one token ID and $k$ is the number of tokens written so far. A sequence $s$ in $L$ extends the prefix $p$ when the first $k$ tokens of $s$ equal $p$, written $s[:k] = p$.

### allowed set

The allowed set, written $A(p)$, is the set of tokens that can come next after prefix $p$ while keeping some valid completion possible. In symbols, $A(p)$ contains token $t$ exactly when some sequence $s$ in $L$ extends $p$ and has $t$ as its next token, or when $p$ itself is already a complete sequence in $L$ and $t$ is the end-of-sequence token. Here $t$ is a candidate next token, $s$ is a valid sequence, and $L$ is the language.

### end-of-sequence token

The end-of-sequence token, written $\text{EOS}$, is a special token that means "the output is finished". In this chapter it is the integer $-1$ by default. Here $-1$ is a sentinel value, a token ID that never appears inside a real sequence, and its only job is to mark a complete output. A sequence $s$ in $L$ is finished exactly when the allowed set after $s$ is $\{\text{EOS}\}$.

### mask and renormalization

A mask sets the probability of every disallowed token to zero. Renormalization then divides the surviving probabilities by their total, so they sum to one again. In symbols, if $p(t)$ is the model's original probability for token $t$ and $Z = \sum_{t \in A(p)} p(t)$ is the total probability of the allowed tokens, then the constrained probability is $p'(t) = p(t) / Z$ for $t$ in $A(p)$ and $p'(t) = 0$ otherwise.

Here $p(t)$ is the unconstrained probability, $Z$ is the normalizer, and $p'(t)$ is the probability the sampler actually uses.

Notice what is missing from these definitions. There is no parser, no grammar, no JSON schema, no tokenizer. That is deliberate. This chapter isolates one component — the allowed-next computation for a finite language — and studies it until it is boring. A real grammar adds a parser state machine around it, and Section 10 says exactly where that machine plugs in.

One more distinction, because it prevents a common confusion later: the allowed set is about **syntax**, not about **meaning**. A token can be allowed — it keeps a valid completion possible — and still produce a wrong answer. `{"action": "lookup", "order": "B999"}` is perfectly valid JSON for a nonexistent order. Constrained decoding guarantees shape. It says nothing about truth, and nothing about permission.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us compute allowed sets by hand for one small language. Take $L = \{[1, 2], [1, 3], [1]\}$, three sequences over token IDs $1$, $2$, and $3$, with $\text{EOS} = -1$. Here $L$ is the language, $[1, 2]$ and $[1, 3]$ are two-token sequences, $[1]$ is a one-token sequence, and $-1$ is the end-of-sequence sentinel. Work through each prefix slowly, because every later section refers back to this table.

**Prefix $[]$, the empty prefix.** No tokens have been written yet. Which sequences extend the empty prefix? All three, because every sequence starts with nothing before it. The next token of $[1, 2]$ is $1$, of $[1, 3]$ is $1$, and of $[1]$ is $1$. So $A([]) = \{1\}$. Only one token can start a valid output.

**Prefix $[1]$.** Which sequences extend $[1]$? All three: $[1, 2]$ starts with $1$, $[1, 3]$ starts with $1$, and $[1]$ is exactly $[1]$. For $[1, 2]$ the next token is $2$; for $[1, 3]$ it is $3$; for $[1]$ there is no next token, because the sequence is already complete, so the only legal continuation is $\text{EOS} = -1$.

So $A([1]) = \{2, 3, -1\}$. This is the interesting case: the same prefix is both a complete output and the start of two longer ones, so stopping is allowed and so is continuing.

**Prefix $[1, 2]$.** Which sequences extend $[1, 2]$? Only $[1, 2]$ itself, and it is already complete. So $A([1, 2]) = \{-1\}$. The only legal move is to stop.

**Prefix $[4]$.** Which sequences extend $[4]$? None. No sequence in $L$ starts with $4$. So $A([4]) = \emptyset$, the empty set. This is the dead end: the generation is already invalid, and no token can rescue it. Section 5 returns to what a runtime should do here.

**Prefix $[]$ with $L = \{[]\}$.** The language contains exactly one sequence, the empty sequence. The empty prefix is already a complete sequence, so $A([]) = \{-1\}$. The correct output is to stop immediately.

| Prefix $p$ | Sequences in $L$ extending $p$ | Allowed set $A(p)$ |
|---|---|---|
| $[]$ | $[1, 2]$, $[1, 3]$, $[1]$ | $\{1\}$ |
| $[1]$ | $[1, 2]$, $[1, 3]$, $[1]$ | $\{2, 3, -1\}$ |
| $[1, 2]$ | $[1, 2]$ | $\{-1\}$ |
| $[4]$ | none | $\emptyset$ |
| $[]$ with $L = \{[]\}$ | $[]$ | $\{-1\}$ |

Three things in this table deserve attention.

First, **the allowed set is a set, not a list**. Duplicates collapse: in the prefix- $[]$ row, all three sequences contribute the token $1$, but $1$ appears once. The code in Section 4 returns a Python `set` for exactly this reason.

Second, **$\text{EOS}$ appears only when the prefix is itself complete**. The token $-1$ is in $A([1])$ because $[1]$ is in $L$, and in $A([1, 2])$ because $[1, 2]$ is in $L$. It is not in $A([])$, because $[]$ is not in $L$. A runtime that allowed $\text{EOS}$ everywhere would let the model stop in the middle of an unfinished output.

Third, **the empty set is a legitimate answer, not an error in the function**. $A([4]) = \emptyset$ is the function correctly reporting that the prefix is already outside the language. What the runtime does with that report — stop, backtrack, or fail loudly — is a separate decision, and Section 5 takes it up.

### Renormalization, worked by hand

Now put probabilities on the tokens. Suppose after prefix $[1]$ the model assigns $p(1) = 0.6$, $p(2) = 0.3$, $p(3) = 0.1$ to the three tokens in the vocabulary, where $p(t)$ is the model's probability for token $t$. The allowed set is $A([1]) = \{2, 3, -1\}$, and $\text{EOS}$ is not in this three-token vocabulary, so for the renormalization we consider the allowed tokens $2$ and $3$ with probabilities $0.3$ and $0.1$. (A full treatment would give $\text{EOS}$ a probability too; here the teaching example isolates the two ordinary tokens, and the arithmetic is the same.)

The normalizer is the total allowed mass: $Z = 0.3 + 0.1 = 0.4$. Here $Z = 0.4$ means 40% of the model's probability sits on tokens that can still lead to a valid output, and 60% sits on token $1$, which cannot. The constrained probabilities are $p'(2) = 0.3 / 0.4 = 0.75$ and $p'(3) = 0.1 / 0.4 = 0.25$. Token $1$ gets $p'(1) = 0$. Check the sum: $0.75 + 0.25 = 1$. The distribution is a distribution again.

![Renormalization: 0.6, 0.3, 0.1 become 0.75, 0.25](../../docs/diagrams/textbook/64-renormalize.svg)
**Figure 64.2.** Banning token 1 (probability 0.6) leaves 0.3 and 0.1; dividing by the allowed mass 0.4 gives 0.75 and 0.25, which sum to 1 again.

Notice what renormalization does and does not do. It preserves the *relative* odds of the allowed tokens: $0.3 / 0.1 = 3$, and $0.75 / 0.25 = 3$. Token $2$ was three times as likely as token $3$ before masking, and it is still three times as likely after. What changes is the absolute scale: both probabilities grow, because the disallowed mass is redistributed proportionally. Masking without renormalization would leave a distribution that sums to $0.4$, which no sampler can use.

The mask also changes the uncertainty. The entropy of the unconstrained distribution is $H = -(0.6 \ln 0.6 + 0.3 \ln 0.3 + 0.1 \ln 0.1) \approx 0.8979$ nats, where $H$ is the Shannon entropy in nats and $\ln$ is the natural logarithm. The entropy after masking is $H' = -(0.75 \ln 0.75 + 0.25 \ln 0.25) \approx 0.5623$ nats.

The drop is $0.8979 - 0.5623 = 0.3356$ nats. In bits, the entropy falls from about $1.2955$ to about $0.8113$. The constraint removes uncertainty by removing options — which is the point, but also a warning: a constraint that removes the *right* answer removes it silently. Section 5 comes back to this.

<a name="chapter-section-4"></a>

## 4. Building the allowed-next function

Here is the complete teaching implementation. It is ten lines long, and you should read every one of them, because there is nothing else hiding behind it — no parser, no trie, no hidden state.

```python
def allowed_next(sequences, prefix, eos=-1):
    prefix = tuple(prefix)
    if eos in prefix:
        raise ValueError("prefix includes EOS")
    out = set()
    for seq in sequences:
        seq = tuple(seq)
        if eos in seq:
            raise ValueError("sequence includes EOS")
        if seq[:len(prefix)] == prefix:
            out.add(seq[len(prefix)] if len(seq) > len(prefix) else eos)
    return out
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

`prefix = tuple(prefix)` normalizes the prefix into a tuple. A tuple is hashable and slices cleanly, and the conversion means the caller may pass a list, as the tests do. The same conversion is applied to each sequence inside the loop, so the function accepts lists of lists and compares them uniformly.

`if eos in prefix: raise ValueError("prefix includes EOS")` rejects a prefix that already contains the end marker. Here $\text{EOS} = -1$ is the default sentinel, and a prefix containing it means the generation already ended — asking what comes next is a caller error, not a question with an answer. The check comes first, before any sequence is examined, so a bad prefix fails fast.

`out = set()` creates the answer as an empty set. A set is the right container because the allowed tokens are a collection with no order and no duplicates: three sequences agreeing on the next token $1$ contribute $1$ once.

The loop examines every sequence in the language. `seq = tuple(seq)` normalizes it, and `if eos in seq: raise ValueError("sequence includes EOS")` rejects any sequence that contains the sentinel inside it. A sequence in $L$ is a complete valid output; the sentinel belongs after it, never inside it. Note the asymmetry with the prefix check: the prefix is checked once, up front, while each sequence is checked as it is visited.

Both raise the same `ValueError`, and both exist so that a corrupted language fails loudly instead of silently producing a wrong allowed set.

The test `if seq[:len(prefix)] == prefix` is the heart of the function. It slices the first $k$ tokens of the sequence, where $k$ is the length of the prefix, and asks whether they equal the prefix. If the sequence is shorter than the prefix, the slice is the whole sequence, which cannot equal a longer prefix — so short sequences fail the test naturally, with no special case.

If the slice matches, the sequence extends the prefix, and the next token is `seq[len(prefix)] if len(seq) > len(prefix) else eos`: the token at position $k$ when the sequence is longer, and the sentinel $\text{EOS}$ when the sequence ends exactly at the prefix.

Finally `return out` hands back the set. An empty set is a valid return value: it means the prefix matches nothing, the dead end from Section 3.

### Trying it with the five cases

Run the five rows of the Section 3 table through the function and check that the answers match your hand computation:

```python
s = [[1, 2], [1, 3], [1]]
assert allowed_next(s, [1]) == {2, 3, -1}
assert allowed_next(s, [1, 2]) == {-1}
assert allowed_next(s, [4]) == set()
assert allowed_next(s, []) == {1}
assert allowed_next([[]], []) == {-1}
```

These assertions are the contract, written as checks. If your implementation in [exercise.py](exercise.py) passes them, it agrees with the hand computation. Run them with `python scripts/check.py 64-constrained-decoding --exercise`. The test file [test_lab.py](test_lab.py) checks the first three rows plus the invalid-input case: `allowed_next([[1, -1]], [])` must raise `ValueError`, because the sequence contains the sentinel $-1$.

### Two more cases worth tracing by hand

First, a prefix that is itself a sequence and also a prefix of a longer sequence: `allowed_next([[1, 2], [1, 2, 3]], [1, 2])` returns `{3, -1}`. Here $[1, 2]$ is complete, so $-1$ is allowed, and $[1, 2, 3]$ extends it, so $3$ is allowed. Both branches of the conditional in the last line fire, for different sequences, in the same call. Run it and confirm.

Second, two sequences that agree all the way: `allowed_next([[1, 2, 3], [1, 2, 4]], [1, 2])` returns `{3, 4}`. The allowed set has two members, and neither is $\text{EOS}$, because neither sequence ends at $[1, 2]$. This is the branching point where the model still has a real choice, and the mask preserves exactly that choice.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A mask that only works when the inputs are clean is a demo. The interesting part of the design is the failure modes, because a generation loop meets far more confusing inputs in production than clean ones. There are four failure modes in this chapter, and one silent danger outside the code.

**EOS inside the language.** A sequence containing $-1$ raises `ValueError` before any allowed set is returned. Here $-1$ is the sentinel, and a sequence containing it is not a valid output but a corrupted entry: it claims to be finished in the middle. The test in [test_lab.py](test_lab.py) checks exactly this: `allowed_next([[1, -1]], [])` must raise. The guard exists so that a bad language fails loudly at the mask, instead of quietly letting the model emit a token that the downstream parser reads as "finished" halfway through an object.

**EOS inside the prefix.** A prefix containing $-1$ raises `ValueError` for the same reason from the other side: the generation already ended, and asking for the next token is a caller error. If the loop ignored this and kept generating after $\text{EOS}$, it would produce text after the declared end of the output — text the caller believes does not exist.

**The dead end.** A prefix with no extension returns the empty set, and the empty set is where the runtime's design is tested. Three responses are possible, and they are not equivalent. Stopping with an explicit error is honest: the generation cannot be completed, and the caller should know. Backtracking — rewinding to an earlier prefix and sampling a different token — can rescue the run, but only if the runtime kept the earlier states.

Silently unmasking, that is, letting the model sample any token when the mask is empty, is the worst option: it produces an invalid output while pretending the constraint is still in force. The teaching function returns the empty set and lets the caller decide. A production runtime must decide in advance, and the decision belongs in writing.

**A prefix longer than every sequence.** `allowed_next([[1, 2]], [1, 2, 3])` returns `set()`. Here the prefix $[1, 2, 3]$ is longer than the only sequence, so no sequence extends it. The slice comparison handles this without a special case: `seq[:3]` is $[1, 2]$, which does not equal $[1, 2, 3]$. This is the same dead end as the $[4]$ case, reached by overshooting instead of by branching wrongly. Both are the empty set, and both need the same runtime decision.

> **Common mistake.** Treating a syntactically valid output as a correct one. Constrained decoding guarantees that the output belongs to the language $L$. It does not guarantee that the output is true, that it refers to a real order, or that the caller is authorized to perform it. A generated valid JSON object can still have wrong values, and a valid tool call can still be an unauthorized one. Validity is a property of shape. Correctness and authorization are separate checks, and they happen after the mask, not inside it.

**The silent danger: the language is wrong.** Nothing in this chapter's code checks whether $L$ is the language you actually wanted. If the language omits a valid tool, the model can never call it — the mask will zero out every token that leads to it, in every generation, silently.

If the language includes a dangerous tool, the mask will happily allow it. The mask enforces the language exactly, including its mistakes. That is why the language definition is the highest-leverage artifact in a constrained decoding system, and why it deserves tests of its own: enumerate the outputs you must allow, enumerate the outputs you must forbid, and check both lists against the mask.


<a name="chapter-section-6"></a>

## 6. The hard question: why mask before sampling, not repair after?

So far we have used the mask. Now let us prove what it buys, because the proof is where masking stops looking like a convenience and starts looking like the only correct option.

Consider the alternative: let the model generate freely, then repair the output. If the output is invalid, try again, or patch it. This works when the error is late and local — a missing closing brace at the end. It fails when the error is early, because an early wrong token poisons everything after it.

Suppose the language is $L = \{[1, 2], [1, 3]\}$ and the model samples $4$ as its first token. The prefix is $[4]$. No sequence in $L$ starts with $4$. The allowed set is empty, and it will stay empty forever: every longer prefix starting with $4$ also matches nothing.

The generation was doomed at step one, and the remaining steps only spent compute confirming it. Repair cannot help, because there is no valid output that starts with $4$ — the repair would have to rewrite the first token, which is the same as having masked it in the first place.

The mask's guarantee is exactly this: **if the prefix is extendable, the next token keeps it extendable**. More precisely, start from the empty prefix, which is extendable whenever $L$ is nonempty. At each step, sample only from $A(p)$. Then the new prefix $p + [t]$ is extendable by construction, because $t$ came from a sequence that extends $p$.

By induction over the steps, every prefix the loop ever produces is extendable, and the loop can only end by sampling $\text{EOS}$ at a complete sequence. A masked generation never produces an invalid output. A free generation followed by repair can only promise to try.

There is a second, probabilistic payoff. Sampling token by token from the renormalized distribution $p'(t) = p(t) / Z$ is the same as sampling a complete sequence from the original distribution conditioned on membership in $L$. Here $p(t)$ is the model's next-token probability, $Z$ is the allowed mass, and $p'(t)$ is the masked probability.

The reason is the chain rule: the probability of a full sequence $s = (s_1, \ldots, s_n)$ under the masked sampler is the product over steps of $p(s_i \mid s_{<i}) / Z_i$, where $Z_i$ is the allowed mass at step $i$ and $s_{<i}$ is the prefix before step $i$. The numerator product is the unconstrained probability $p(s)$, and the denominator product is exactly the total unconstrained probability of all sequences in $L$ — because every sequence in $L$ contributes its own chain of normalizers, and every sequence outside $L$ is excluded at the first step where it diverges.

So the masked sampler draws $s$ with probability $p(s) / p(L)$, which is the conditional distribution $p(s \mid s \in L)$. Masking is not an approximation of conditioning. For a finite language, it is conditioning, computed one step at a time.

![The mask is a guardrail, not a flowchart](../../docs/diagrams/textbook/64-guardrail.svg)
**Figure 64.3.** The mask is a guardrail: the left path is a dead end after one step, while the fenced path keeps every step extendable all the way to the finish flag.

That equivalence is the reason the mask must be applied **before** sampling, not after. If you sample first and mask second, you have already committed to a token that may be outside the language, and the conditional distribution is gone — you are left with rejection, retry, and repair. If you mask first, the sampler never sees the disallowed tokens at all, and the output distribution is exactly the conditioned one. The order of two operations — mask, then sample — is the whole technique.

One more consequence deserves a line of its own. The normalizer $Z$ at each step is a diagnostic. $Z = 1$ means the model already put all its mass on allowed tokens: the constraint changed nothing. $Z = 0.4$, as in Section 3, means 60% of the mass was disallowed: the model wanted to go somewhere invalid, and the mask redirected it. $Z = 0$ means the dead end: the prefix is already outside the language.

Logging $Z$ per step tells you whether the constraint is idle, active, or too late — and a run where $Z$ is small at every step is a run where the language and the model disagree about what a good output looks like.

<a name="chapter-section-7"></a>

## 7. From code to a trie

Up to now the code has scanned every sequence in the language at every step. It is useful to step back and describe the same computation as a tree, because the tree makes the cost structure explicit — and explicit costs can be engineered.

Picture the language $L = \{[1, 2], [1, 3], [1]\}$ as a tree. The root is the empty prefix. It has one child, token $1$. That node has three children in the sense of the allowed set: token $2$, token $3$, and the terminal marker $\text{EOS}$. The node for $[1, 2]$ has one child, $\text{EOS}$; the node for $[1, 3]$ likewise.

This tree is called a **trie**, from "retrieval": a tree where each edge is a token and each path from the root is a prefix of some sequence in $L$. Here the root is the empty prefix, an edge labelled $t$ is the choice of token $t$, and a node is accepting when the path to it is itself a sequence in $L$.

In a trie, the allowed set $A(p)$ is the set of edge labels out of the node for $p$, plus $\text{EOS}$ when the node is accepting. The computation is a walk, not a scan: follow the edges of $p$ from the root, and read off the children. The function `allowed_next` computes the same set by scanning, which is the right teaching implementation — it is obviously correct, because it checks the definition directly — but the trie is the right production implementation, and Section 9 prices the difference.

A trie also makes the dead end visible. A prefix with no node in the trie is a prefix with no extension: the walk falls off the tree. A prefix whose node has no children and is not accepting is a different failure: the language is malformed, because a non-accepting node with no children means a sequence that can never be finished.

Both cases are worth a test when you build a trie from a language, because both are silent in the scanning implementation — the scan just returns the empty set for both.

The trie generalizes beyond finite languages. A JSON grammar is not a finite set of sequences, but it is a finite set of parser states, and the same idea applies: the state after a prefix determines the allowed next tokens, and the allowed set is read off the state rather than computed by scanning.

The state machine is bigger, and a token can span several grammar characters, which is the token-boundary problem from the deep dive — but the interface is the same: a prefix goes in, an allowed set comes out, and the sampler sees only that set.

<a name="chapter-section-8"></a>

## 8. The mathematics of counting completions

Everything so far has been about one prefix. Now step back and count, because counting is how you know whether a constraint is tight, loose, or vacuous.

Define the completion count $C(p)$ as the number of sequences in $L$ that extend prefix $p$. Here $C(p)$ is a count, $p$ is the prefix, and $L$ is the language. For the running example $L = \{[1, 2], [1, 3], [1]\}$: $C([]) = 3$, because all three sequences extend the empty prefix; $C([1]) = 3$, because all three extend $[1]$; $C([1, 2]) = 1$, because only $[1, 2]$ extends $[1, 2]$; $C([4]) = 0$, the dead end.

The allowed set and the completion count are related but different: $A(p)$ says which tokens can come next, while $C(p)$ says how many completions remain. A prefix can have a large allowed set and a small completion count, or a small allowed set and a large completion count.

The completion count obeys a simple recursion. For a prefix $p$ and a token $t$ in $A(p)$, the completions through $t$ are exactly the completions of $p + [t]$, so $C(p) = \sum_{t \in A(p)} C(p + [t])$, where the sum runs over the allowed next tokens and $C(p + [t])$ counts the completions after choosing $t$.

Here $p + [t]$ is the prefix $p$ extended by token $t$. The recursion bottoms out at a complete sequence $s$ in $L$: $C(s) = 1$, because the sequence itself is its only completion, and the step to $\text{EOS}$ is what the sampler takes. Check it on the example: $C([1]) = C([1, 2]) + C([1, 3]) + 1$, where the final $1$ is the completion that stops immediately at $[1]$. That is $1 + 1 + 1 = 3$, matching the direct count.

Why count? Because the count is the only honest measure of how much freedom the constraint leaves. A language with $C([]) = 3$ offers three outputs. A language with $C([]) = 1$ offers one: the generation is fully determined, and the model is a very expensive way to look it up.

A language with $C([]) = 0$ is empty, and every generation from it is a dead end from step zero — the empty-prefix allowed set is $\emptyset$, and the first $Z$ is $0$. When you design a language, compute $C([])$ first. If it is not the number you intended, the language is wrong, and no amount of model quality will fix it.

The count also prices the naive scan. Each call to `allowed_next` compares the prefix against every sequence, touching $\sum_{s \in L} |s|$ tokens in the worst case, where $|s|$ is the length of sequence $s$. For the toy language that is $2 + 2 + 1 = 5$ token comparisons per step.

For a language of $10{,}000$ sequences of average length $20$, that is $10{,}000 \times 20 = 200{,}000$ token comparisons per step — arithmetic, not a measurement, and it assumes every sequence is checked in full. A trie walk touches at most $|p|$ edges to reach the node plus the number of children to read off, which is at most the branching factor, not the size of the language.

The scan is linear in the language; the trie is linear in the prefix. Section 9 turns this into a cost table.

Finally, the normalizer $Z$ has a counting cousin. At step $i$, $Z_i$ is the probability mass the model assigns to allowed tokens. If the model were uniform over the vocabulary, $Z_i$ would be $|A(p)| / |V|$, where $|A(p)|$ is the size of the allowed set and $|V|$ is the vocabulary size.

A real model is not uniform, so $Z_i$ measures the agreement between the model and the constraint: high $Z_i$ means the model already wanted to stay inside the language; low $Z_i$ means the mask is doing heavy work. Neither is good or bad by itself. A persistently low $Z_i$ is a signal to check whether the language matches what the model was trained to produce — or whether the model needs the constraint at all.

<a name="chapter-section-9"></a>

## 9. The cost of scanning every sequence

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what the mask costs, and when that cost starts to matter.

The scanning implementation does, per step, one slice comparison per sequence. For the toy language, that is 3 comparisons per step and at most 5 token comparisons in total, because the sequences have lengths $2$, $2$, and $1$. For a language of $N$ sequences of average length $\bar{L}$, the cost per step is about $N \times \bar{L}$ token comparisons in the worst case, where $N$ is the number of sequences and $\bar{L}$ is their average length.

The total cost of a generation of $H$ steps is about $H \times N \times \bar{L}$. The $H$ is the horizon, the $N$ is the language size, and the product is what you pay for the obviously-correct implementation.

Work it out for numbers you can feel. Take $N = 10{,}000$ sequences, $\bar{L} = 20$ tokens, and a generation of $H = 20$ steps. The naive scan costs $20 \times 10{,}000 \times 20 = 4{,}000{,}000$ token comparisons per generation. That is arithmetic from the formula, not a benchmark — the real number depends on early exits in the comparison, on caching, and on the language — but the order of magnitude is the point: the scan multiplies the language size by the horizon, and both grow in practice.

A trie changes the scaling. Building the trie costs one pass over the language, about $N \times \bar{L}$ token insertions, paid once. Each step then costs a walk of at most $|p|$ edges, where $|p|$ is the prefix length, plus reading off the children. For the same numbers, a step costs at most $20$ edge traversals instead of $200{,}000$ comparisons.

The build cost is the same order as one naive step, and every step after that is cheaper by a factor of roughly $N$. The lesson is not "always build a trie". The lesson is that the mask's cost lives in the lookup, and the lookup is where the engineering goes when the language grows.

There is a second cost, and it is paid by the model rather than the mask. Renormalization needs the probabilities of the allowed tokens, which the model already computed — the logits for the full vocabulary are there either way. But in a batched serving system, the mask must be computed per sequence in the batch, because each sequence has a different prefix and therefore a different allowed set.

A batch of $B$ sequences needs $B$ masks per step. The masks are small — a set of token IDs — but they must be applied to the logits before sampling, which means a gather-and-scatter over the vocabulary for each sequence. For a vocabulary of $100{,}000$ tokens and a batch of $32$, that is $3{,}200{,}000$ logit entries touched per step if done densely, and the reason production systems store masks sparsely, as a list of allowed IDs rather than a full-vocabulary boolean array.

Sparse is not an optimization here. It is the difference between a mask that costs more than the model and a mask that costs almost nothing.

![Scan cost vs trie cost](../../docs/diagrams/textbook/64-scan-vs-trie.svg)
**Figure 64.4.** Scan cost is a tall pile that grows with language size and steps; trie cost stays low after a single build payment. The numbers are the worked example in the text (N = 10,000, L̄ = 20, H = 20), not a benchmark.

Notice the pattern across Sections 8 and 9. Both are the same kind of argument: a small per-step cost, repeated across a horizon and a language, becomes a structural problem. The response is also the same in both cases: do not just try harder. Change the structure — a trie instead of a scan, a sparse mask instead of a dense one. That is what constrained decoding engineering is.

<a name="chapter-section-10"></a>

## 10. Masking, repair, and free generation

Three approaches sit on the same spectrum, and choosing between them is easier once you have seen the mask working. They differ in one thing: when validity is enforced.

**Free generation** enforces nothing. The model samples from its raw distribution, and whatever comes out is what you get. It is simple, it is fast, and it is the right choice when the output is prose and a malformed sentence costs nothing. Its weakness is the one from Section 1: when the output must parse, a single bad token can waste the whole generation, and the failure is discovered only after the compute is spent.

**Repair after generation** enforces validity after the fact. Generate freely, check the output, and if it is invalid, patch it or retry. It is the right choice when most outputs are already valid and the repairs are small — a missing brace, a trailing comma. Its weakness is the one Section 6 proved: an early wrong token cannot be repaired without rewriting, and a retry costs a full second generation.

Repair is a bet that errors are late and local. When that bet is wrong, repair is the most expensive option of the three.

**Constrained decoding** enforces validity during generation, one token at a time. It is the right choice when the output must belong to a known language and the cost of an invalid output is high — a tool call, a database write, a structured record. Its weakness is the one Section 5 named: the mask enforces the language exactly, including its mistakes, and a language that omits a valid output removes it silently.

The mask is also only as good as the allowed-set computation: a grammar the runtime cannot evaluate per step cannot be masked per step.

These three compose in practice, not in theory: a masked generation can still be validated after the fact, and a repair step can sit behind a mask as a safety net for the cases the mask cannot express. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Start with free generation when the output is prose. Add repair when errors are rare, late, and local. Add masking when the output must parse and an invalid output is expensive. Never use masking to fix a language you have not tested — test the language first, then enforce it.

The common failure is the reverse: masking a language that was never enumerated, and discovering in production that the one tool call users actually need is the one the mask forbids. The mask did its job. The language was wrong.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real generations.

> **Misunderstanding 1 — "Constrained decoding makes the output correct."** No. It makes the output a member of the language. A valid JSON object can hold a wrong order number, a wrong amount, or a call to a tool the user never authorized. Shape is not truth, and shape is not permission.

> **Misunderstanding 2 — "Masking changes what the model wants to say."** No. Masking removes what the model cannot say and rescales the rest proportionally. The relative odds among allowed tokens are unchanged: $0.75 / 0.25 = 3$ is the same ratio as $0.3 / 0.1 = 3$. The mask redirects; it does not rewrite preferences.

> **Misunderstanding 3 — "An empty allowed set is a bug in the function."** No. The empty set is the function correctly reporting a dead end. The bug, if there is one, is in the prefix that got there, or in the language that has no extension for it. Returning $\emptyset$ is the honest answer; silently unmasking would be the bug.

> **Misunderstanding 4 — "EOS can appear anywhere the model wants to stop."** No. $\text{EOS}$ is allowed exactly when the prefix is itself a complete sequence in $L$. Letting the model stop mid-object would produce a truncated output that the parser reads as complete — the worst kind of invalid output, because it looks finished.

> **Misunderstanding 5 — "Repair after generation is just as good as masking."** No. Section 6 proved the difference: masking samples from the conditional distribution $p(s \mid s \in L)$, while repair retries from the unconditional one. An early wrong token dooms a free generation in a way no repair can undo without rewriting, and a rewrite is masking with extra steps and extra cost.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of computing the allowed set by hand before trusting code.

### Q1 · Beginner: compute allowed sets

**Question.** Let $L = \{[1, 2], [1, 3], [1]\}$ with $\text{EOS} = -1$. Compute $A([])$, $A([1])$, $A([1, 2])$, and $A([4])$. Here $A(p)$ is the allowed set after prefix $p$.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** For $p = []$, every sequence extends the empty prefix and starts with $1$, so $A([]) = \{1\}$. For $p = [1]$, all three sequences extend it: $[1, 2]$ gives $2$, $[1, 3]$ gives $3$, and $[1]$ is complete so it gives $-1$, so $A([1]) = \{2, 3, -1\}$. For $p = [1, 2]$, only $[1, 2]$ extends it and it is complete, so $A([1, 2]) = \{-1\}$. For $p = [4]$, no sequence extends it, so $A([4]) = \emptyset$.

**Answer.** $\{1\}$, $\{2, 3, -1\}$, $\{-1\}$, $\emptyset$.

**What this teaches.** The allowed set is a set: duplicates collapse, $\text{EOS}$ appears only at complete prefixes, and the empty set is a real answer. If you missed $-1$ in $A([1])$, you forgot that a prefix can be both complete and extendable. If you put $-1$ in $A([])$, you allowed stopping before anything was written.

</details>

### Q2 · Calculation: renormalize and measure the entropy drop

**Question.** After prefix $[1]$, the model assigns $p(1) = 0.6$, $p(2) = 0.3$, $p(3) = 0.1$. The allowed tokens are $2$ and $3$. Compute the constrained distribution and the entropy before and after masking, in nats. Here $p(t)$ is the unconstrained probability and $Z$ is the allowed mass.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The normalizer is $Z = 0.3 + 0.1 = 0.4$. The constrained probabilities are $p'(2) = 0.3 / 0.4 = 0.75$ and $p'(3) = 0.1 / 0.4 = 0.25$, and $p'(1) = 0$. Check the sum: $0.75 + 0.25 = 1$. The unconstrained entropy is $H = -(0.6 \ln 0.6 + 0.3 \ln 0.3 + 0.1 \ln 0.1) \approx 0.8979$ nats. The constrained entropy is $H' = -(0.75 \ln 0.75 + 0.25 \ln 0.25) \approx 0.5623$ nats. The drop is $0.8979 - 0.5623 = 0.3356$ nats.

**Answer.** $p' = (0, 0.75, 0.25)$; entropy falls from about $0.8979$ nats to about $0.5623$ nats, a drop of $0.3356$ nats.

**What this teaches.** Renormalization preserves relative odds — $0.75 / 0.25 = 3 = 0.3 / 0.1$ — and the entropy drop measures how much uncertainty the constraint removed. A large drop with a small $Z$ means the model strongly wanted a disallowed token, which is worth investigating rather than celebrating.

</details>

### Q3 · Coding: implement and test the guard clauses

**Question.** Implement `allowed_next(sequences, prefix, eos=-1)` and add tests for a complete prefix, a dead end, and both guard clauses.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The reference implementation is in [solution.py](solution.py): normalize the prefix, reject $\text{EOS}$ in the prefix, scan the sequences rejecting $\text{EOS}$ inside any of them, collect the next token or $\text{EOS}$ for each matching sequence, and return the set. The tests in [test_lab.py](test_lab.py) check $A([1]) = \{2, 3, -1\}$, $A([1, 2]) = \{-1\}$, $A([4]) = \emptyset$, $A([]) = \{-1\}$ for $L = \{[]\}$, and the invalid sequence `[[1, -1]]`. Add a test of your own for the prefix guard:

```python
def test_prefix_with_eos(self):
    with self.assertRaises(ValueError):
        allowed_next([[1, 2]], [1, -1])
```

Trace it: the prefix $[1, -1]$ contains the sentinel $-1$, so the function raises `ValueError("prefix includes EOS")` before looking at any sequence. Without the guard, the slice comparison would simply find no match and return the empty set — a dead end reported for a prefix that was already finished, which would hide the caller error.

**What this teaches.** The guard clauses are part of the contract, not decoration. A test that only checks correct values cannot catch an implementation that silently accepts a finished prefix or a corrupted language. Negative tests — tests that something *must* fail — are how you prove the guards work.

</details>

### Q4 · Intermediate: scan cost against trie cost

**Question.** A language has $N = 10{,}000$ sequences of average length $\bar{L} = 20$ tokens, and a generation runs $H = 20$ steps. How many token comparisons does the naive scan cost per generation, and how many edge traversals does a trie step cost at most? Here $N$ is the language size, $\bar{L}$ is the average sequence length, and $H$ is the horizon.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The naive scan costs about $N \times \bar{L}$ token comparisons per step, because it compares the prefix against every sequence. Per generation that is $H \times N \times \bar{L} = 20 \times 10{,}000 \times 20 = 4{,}000{,}000$ token comparisons. A trie step walks at most $|p|$ edges, where $|p|$ is the prefix length, which is at most $20$ here, plus reading off the children. Building the trie costs one pass over the language, about $N \times \bar{L} = 200{,}000$ insertions, paid once.

**Answer.** About $4{,}000{,}000$ comparisons for the scan per generation; at most about $20$ edge traversals per trie step, after a one-time build of about $200{,}000$ insertions.

**What this teaches.** The scan multiplies language size by horizon; the trie multiplies prefix length by one. These are arithmetic estimates from the formulas, not benchmarks — early exits and caching change the constants, not the scaling. The engineering decision is where the lookup lives, and it matters exactly when the language grows.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that constrained decoding actually helps, rather than merely changing the numbers?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze a small language of tool-call sequences and a fixed set of prompts that ask for them. Run two procedures that differ only in validity enforcement: one with masking before sampling, one with free generation plus a repair step that retries once on invalid output. Use the same model, the same prompts, the same sampling settings, and the same seed.

For each run, record the fraction of outputs that parse, the fraction that are semantically correct — the right tool with the right arguments, judged independently of parsing — the mean number of generations per prompt, and the mean allowed mass $Z$ per step. The masked run should show a higher parse rate at a lower generation count; if the semantic-correctness rate does not also rise, the mask is enforcing shape while the model still gets the content wrong, and you should say so in the report rather than claiming a win on parse rate alone.

**Limits.** A toy language establishes mechanism behavior, not production performance. It has a handful of sequences, no grammar state machine, no token-boundary problem, and no real model — the prompts and the model are both stand-ins. A real deployment adds grammar parsing per step, multi-character tokens, batched masking costs, and a language that real users can break. State these limits in the report, alongside the results, and do not present toy numbers as evidence about a production system.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

A language is a set of token sequences, and the allowed set after a prefix is the set of tokens that keep some valid completion possible, with $\text{EOS}$ allowed exactly when the prefix is itself complete. Masking zeroes the disallowed tokens and renormalizes the rest by $Z$, the allowed mass, preserving relative odds — in the worked example $p = (0.6, 0.3, 0.1)$ over allowed tokens $2$ and $3$ becomes $p' = (0, 0.75, 0.25)$, and the entropy falls from about $0.8979$ nats to about $0.5623$ nats.

Sampling from the renormalized distribution at each step is exactly sampling from the original distribution conditioned on membership in the language, which is why the mask must be applied before sampling and not after. The empty allowed set is a dead end, not a bug, and a runtime must decide in advance whether to fail loudly, backtrack, or — never silently — unmask.

Counting completions tells you how much freedom a language leaves, and the scan costs about $H \times N \times \bar{L}$ token comparisons per generation while a trie step costs at most the prefix length. And the mask guarantees shape, not truth: a valid output can still be wrong, and a valid tool call can still be unauthorized.

**Self-check.** Can you compute $A([1])$ for $L = \{[1, 2], [1, 3], [1]\}$ without looking at the table, including why $-1$ is in it? Can you derive $p'(2) = 0.75$ from $p(2) = 0.3$ and $Z = 0.4$, and explain why the ratio $p'(2) / p'(3)$ equals $p(2) / p(3)$? Can you explain why an empty allowed set must be handled by the runtime, and what goes wrong if it silently unmasks?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 64-constrained-decoding --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into prefix validity, grammars, and semantic checks. Lesson 65 turns from choosing tokens to choosing the tokens themselves — how byte-pair encoding learns the vocabulary the mask will later constrain.
