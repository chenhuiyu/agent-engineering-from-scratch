# Grounding: every claim needs its evidence

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** L3 · **Suggested time:** 60–120 minutes · **Prerequisites:** Lessons 06 and 09, especially the agent loop and retrieval

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have a working claim checker and a concrete sense of what "grounded" actually guarantees. Second pass: Sections 5–9, then build the six-claim fixture from Section 8 and change one claim at a time. The mathematics in Sections 6 and 8 is the reason the engineering in Sections 4 and 5 exists. Read them in that order and the formulas will feel earned rather than imposed.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. An answer that cites the wrong document](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the checker](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: is existence the same as support?](#chapter-section-6)
- [7. From code to logic](#chapter-section-7)
- [8. The mathematics of detection](#chapter-section-8)
- [9. The cost of checking everything](#chapter-section-9)
- [10. Existence, exact match, and entailment](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. An answer that cites the wrong document

The source says returns are allowed at the customer's expense. The answer adds free shipping. What should a claim-level check keep?

![Three-panel example: Source text — Returns allowed at buyer cost — The source makes two distinct claims / First claim — Returns allowed → supported — The text actually says this / Second claim — Free shipping → contradicted — A citation is not proof of support](../../docs/diagrams/textbook/37-mobile-example.svg)
**Figure 37.1.** A citation is not proof of support.

Imagine you run a support agent for an online shop. A customer asks: "What is the return window?" The agent answers: "The return window is 30 days, and shipping is free." It cites the returns policy. The first half is right. The second half is wrong — the policy says shipping is not free — but the answer looks fully sourced, because there is a citation sitting at the end of the sentence.

The customer orders, assumes shipping is free, and is charged at checkout. The complaint that follows is not "the model hallucinated." It is worse: "your agent lied with a citation." A bare hallucination is a mistake. A hallucination with a citation is a mistake wearing a badge of authority.

This is the chapter's problem in one scene. **A citation is a pointer, not a proof.** The question is never "does the answer have a citation?" It is "does the cited text actually support this exact claim?" — asked separately for every claim in the answer, because one supported claim cannot vouch for its neighbor.

> **Key idea.** Grounding is a per-claim check, not a per-answer check. Split the answer into atomic factual claims, check each one against the evidence it cites, and abstain on the ones that fail. An answer that is half grounded is not half right; it is one supported claim and one unsupported claim, and the reader deserves to know which is which.

That is the whole idea. The rest of this chapter is the engineering that makes the check exact: how to split claims, how to test support, how to handle the cases exact matching cannot see, and how to tell a genuinely grounded answer from one that merely looks cited.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any formula, any code, or any metric, there are five words. Learn them properly and the rest of the chapter is variations on a theme. Rush past them and every later section will feel mysterious.

### claim

A claim is one atomic factual statement from an answer: a single checkable fact, such as "the return window is 30 days." An answer with two facts contains two claims, and each one needs its own check.

### evidence

Evidence is the source text a claim points to: a document, identified by an id, with its text. Evidence is data, not a verdict. It supports a claim only when the text actually contains what the claim says.

### span

A span is the exact quoted passage inside the evidence: the substring the claim rests on. The lab checks spans by exact substring match, which is strict, checkable, and deliberately narrow.

### support

A claim is supported when its span appears in the cited evidence, the quote is non-empty, and the evidence id is one the system is allowed to use. Support is a property of a claim and a span together, never of a claim alone.

### abstention

Abstention is refusing to answer — or refusing to state a claim — when the evidence does not support it. It is not a failure mode. It is the correct output for an unsupported claim, and a system that cannot abstain will eventually state something false with confidence.

Notice what is missing from these definitions. There is no mention of a particular retrieval system, a particular model, or a particular entailment model. That is deliberate. Grounding is a verification problem, not a generation problem. You can understand all of it with two short documents and a one-line function, no API key, no account, no index. That is exactly what this chapter does.

One more distinction, because it prevents a common confusion later: **retrieval relevance** is about whether a document is on topic, while **grounding** is about whether the document's text supports the claim. A document can be perfectly relevant and still not support the claim — the returns policy is relevant to shipping, but it says shipping is not free, which contradicts the claim that it is free.

Relevance is a ranking. Grounding is a verdict. Section 6 returns to this, because confusing the two is the most expensive mistake in the chapter.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us watch a single verification go through the lab's function. Two documents are the evidence. Each maps an id to its text.

| Evidence id | Text |
|---|---|
| `a` | `Policy: 30 days` |
| `b` | `Policy: 10 days` |

Read the table slowly, because every later section refers back to these two rows.

The claim is `('a', '30 days')`: document `a`, quote `30 days`. The checker asks three questions. Is `a` in the evidence? Yes. Is the quote a non-empty string? Yes — `'30 days'` has content after stripping whitespace. Does the quote appear in document `a`'s text? Yes: `'30 days' in 'Policy: 30 days'` is true. All three pass, so the claim is supported, and the function returns `True`.

Now the unhappy versions, one at a time, because each one isolates a different guard.

The claim `('a', '10 days')` cites document `a` for a quote that lives only in document `b`. The id exists, the quote is non-empty, but `'10 days' in 'Policy: 30 days'` is false. The function returns `False`. This is the Section 1 failure in miniature: a real quote, a real document, the wrong pairing — and the checker rejects it rather than guessing a replacement.

The claim `('missing', '30 days')` cites a document that does not exist in the evidence. The quote is real, but the id is not authorized. The function returns `False`. An unknown evidence id is not a missing document to be fetched on the fly; it is a claim that cannot be checked, and an unchecked claim is an unsupported claim.

The empty claim list `[]` returns `False`. There is nothing to check, so there is nothing to support — an empty answer is not a grounded answer, it is no answer at all. And the claim `('a', ' ')` — a quote of one blank space — returns `False` as well, because the quote is empty after stripping. A blank is not a span.

Here is the whole run as real code, with the real outputs:

```python
docs = {'a': 'Policy: 30 days', 'b': 'Policy: 10 days'}
verify([('a', '30 days')], docs)    # True
verify([('a', '10 days')], docs)    # False
verify([('missing', '30 days')], docs)  # False
verify([], docs)                     # False
verify([('a', ' ')], docs)          # False
```

Three things in this run deserve attention.

First, **verification is conjunctive**. All three guards must pass: the id must exist, the quote must be non-empty, and the quote must appear in that document's text. Any one failing makes the whole claim fail. That strictness is the point: a chain of three checks, where one weak link breaks the chain, is exactly what "grounded" should mean.

Second, **a list of claims fails if any claim fails**. The function checks `all(...)` over the list, so one unsupported claim in a five-claim answer makes the whole answer fail. That is the per-claim principle from Section 1, expressed as code: the supported claims do not rescue the unsupported one. If you want partial credit, count the supported claims separately — Section 8 shows how — but do not let the count pretend the answer is grounded.

Third, **the checker never repairs**. When `('a', '10 days')` fails, the function does not try document `b`, where the quote actually lives. It returns `False` and stops. Repairing silently would hide a routing error — the claim cited the wrong document, and that error deserves to be visible. A checker that guesses is a checker that cannot be trusted, because its `True` might mean "supported" or it might mean "supported after I fixed it for you."

![One answer sentence split into two claim cards: "30 days" with a blue checkmark pointing to Doc A, and "free shipping" with a red X pointing at empty space, with a speech bubble saying "abstain here"](../../docs/diagrams/textbook/37-claim-cards.svg)

**Figure 37.2.** One answer, two claims: "30 days" is supported by Doc A, while "free shipping" points at nothing — abstain there. One unsupported claim fails the whole answer.

Now consider the subtler version of the same run. Suppose the claim is `('a', '30 day')` — a substring of the real quote, missing the final `s`. The checker returns `True`, because `'30 day' in 'Policy: 30 days'` is true. A substring match cannot tell a complete quote from a truncated one. That is a real limitation of the lab, and Section 5 is entirely about these edges.

<a name="chapter-section-4"></a>

## 4. Building the checker

Here is the complete function. It is one line long, and you should read every part of it, because there is nothing else hiding behind it — no framework, no hidden state, no magic.

```python
def verify(claims, evidence):
    return bool(claims) and all(i in evidence and isinstance(q, str) and bool(q.strip()) and q in evidence[i] for i, q in claims)
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart piece by piece.

`bool(claims)` is the first guard, and it stands outside the `all(...)` for a reason. An empty list would make `all(...)` return `True` — the empty universal statement is vacuously true — so the function checks non-emptiness separately. Without this guard, an empty answer would verify as grounded, which is exactly backwards: an answer with no claims has nothing supporting it. Read `bool(claims)` as the function's way of saying "there must be something to check."

`all(... for i, q in claims)` is the per-claim loop. It unpacks each claim into its evidence id `i` and its quote `q`, checks all four conditions for that claim, and requires every claim to pass. The `all` is the code form of the per-claim principle: one failure anywhere fails the whole answer.

Inside the loop, the four conditions are checked in a deliberate order. First, `i in evidence`: the cited document must exist in the evidence map. This is the authorization check — it answers "are we allowed to use this document?" before anything else. Second, `isinstance(q, str)`: the quote must actually be a string.

A number, a list, or `None` is rejected here, before any string operation can fail on it. Third, `bool(q.strip())`: the quote must be non-empty after stripping whitespace, which rejects `''` and `' '` and `'\n'`. Fourth, `q in evidence[i]`: the quote must appear as a substring of the cited document's text.

This is the support check itself, and it comes last because it only makes sense once the id is known to exist and the quote is known to be a real string.

The order matters for a second reason: short-circuiting. Python's `and` stops at the first `False`, so a missing id never reaches the substring check — which would raise a `KeyError` on `evidence[i]` if it ran. The order is not style. It is the reason the function never crashes on a bad claim. A claim with a missing id returns `False`; it does not raise.

### Trying it with the test cases

The test suite in [test_lab.py](test_lab.py) checks four cases, and each one pins down a different part of the contract. Run them with `python scripts/check.py 37-grounding`.

```python
docs = {'a': 'Policy: 30 days', 'b': 'Policy: 10 days'}
assert verify([('a', '30 days')], docs)
assert not verify([('a', '10 days')], docs)
assert not verify([('missing', '30 days')], docs)
assert not verify([], docs) and not verify([('a', ' ')], docs)
```

Trace the second assertion by hand before you run it. The id `a` exists, the quote `'10 days'` is a non-empty string, but `'10 days' in 'Policy: 30 days'` is `False`, so the `all(...)` is `False`. The fourth assertion bundles two guards: the empty list fails on `bool(claims)`, and the blank quote fails on `bool(q.strip())`. Both are real runs of the reference code, not predictions — and the full suite passes, as you can confirm by running the check command above.

### What this code is not

This is not an entailment checker. It does not understand meaning, and it cannot tell you whether a document's text logically implies a claim — only whether the claim's exact words appear in the text. A paraphrase will fail even when it is true, and a substring will pass even when it is truncated or taken out of context. Section 5 explains why that narrowness is both the function's strength and its limit.

And this is not a retrieval system. It takes the evidence as given. Where the evidence comes from — which documents were retrieved, which versions, which spans — is a separate problem, and the checker's guarantees only hold if the evidence map is complete and authorized. A checker run against the wrong documents is a confident-looking wrong answer, and Section 5 is entirely about these failures.

That spareness is the point. When you later build a real grounding system, it will do many things at once: split answers into claims, retrieve candidate spans, judge entailment, track versions, log abstentions. Each of those features will be easier to understand because you have already seen the one line underneath. Exact substring matching is the part of grounding that can be made exact. The rest is judgment, and judgment needs a rubric.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A checker that only works when the quotes are exact is a demo. The interesting part of the design is what happens at the edges, because in production the quotes are almost never exact — they are paraphrased, truncated, translated, or subtly wrong in ways a substring cannot see.

**The substring that is too short.** `'30 day' in 'Policy: 30 days'` is `True`, so the claim `('a', '30 day')` verifies. The quote is a prefix of the real span, and the checker cannot tell. The same hole admits worse cases: a single word like `'30'` verifies against any document containing the number 30, whatever the sentence around it says.

Short quotes are weak evidence, and the checker has no minimum-length rule. The defense is a policy, not a code change: require quotes to be complete spans, and treat single-word or fragment matches as suspicious.

**The paraphrase that is true but fails.** A claim that says "returns are accepted for a month" is true given "Policy: 30 days," but the exact words do not appear, so the checker returns `False`. The function cannot see meaning, only characters. In production this is a false rejection, and a system that rejects every paraphrase will abstain so often that users stop trusting it — or, worse, its operators start bypassing it.

The fix belongs to a later layer: an entailment judge that reads meaning, with the exact-match checker kept as the cheap first pass.

**The negation that flips the meaning.** The policy says "Shipping is not free." A claim that quotes `'free'` from that sentence would verify — the substring is present — while claiming the opposite of what the sentence says. Substring matching has no notion of negation, scope, or polarity. A quote taken from a negated sentence is the most dangerous passing case in this chapter, because the checker says `True` and the claim is false.

**The stale version.** The evidence map holds one version of each document. If the policy changed from 30 days to 14 days and the evidence still says 30, the checker will happily verify the old claim. Grounding is only as fresh as its evidence, and a versioned evidence store — with the version recorded next to the span — is the difference between a checker and a museum.

The deep dive's counterexample makes the same point with conflicting versions: when two versions disagree, recency alone does not decide which one is authoritative.

**The case that does not match.** `'policy: 30 days' in 'Policy: 30 days'` is `False`, because Python's `in` is case-sensitive. A claim that differs only in capitalization fails, even though any human reader would accept it. This is the mirror image of the paraphrase problem: the checker is strict about characters and blind to meaning, so it fails on trivial differences and passes on dangerous ones.

Normalization — lowercasing, whitespace collapsing — belongs in the layer around the checker, not inside it, so that the checker's contract stays exactly what the tests pin down.

> **Common mistake.** Treating a passing citation check as proof the answer is true. The check proves the quote appears in the cited document. It does not prove the document is correct, current, authoritative, or relevant to the question. Truth needs the evidence to be right; grounding only needs the citation to be faithful.

One more detail deserves a second look: the checker returns a single boolean for the whole answer. That is a deliberate contract. The caller that wants partial credit must check each claim separately and count. If the function returned a count, the caller could mistake "4 of 5 claims supported" for "the answer is grounded" — and an answer with one unsupported claim is not grounded, it is four supported claims and one lie. The boolean is the smallest honest output.

<a name="chapter-section-6"></a>

## 6. The hard question: is existence the same as support?

So far the checker has told us whether a quote appears in a document. That is the hard question, because the obvious answer is wrong, and the wrong answer is the one that gets shipped: if the citation exists, the claim is supported.

The wrong answer is the citation-existence baseline. It passes a claim whenever the cited document id exists in the evidence map, without ever looking at the quote. It is cheap, it is easy to explain, and it is wrong in exactly the direction that matters: it passes unsupported claims.

Consider the Section 1 answer again: "The return window is 30 days, and shipping is free," citing the returns policy. The policy says "Return window is 30 days. Shipping is not free." The citation exists. The first claim is supported. The second claim is not — the evidence contradicts it — but the existence baseline passes both, because it never reads the text.

A metric that counts citations would report this answer as fully grounded. It is half grounded, and the ungrounded half is the one that costs the customer money.

The deep dive's counterexample makes the same point with a different pair: the source says latency decreased and no accuracy was measured. The answer claims latency and accuracy both improved, citing the same source. The first claim is supported. The second is insufficient — the source says nothing about accuracy — and a citation-existence metric would wrongly pass both. Existence is a property of the pointer. Support is a property of the pointer and the text together.

So the checker must ask three questions, not one. Does the evidence exist? Does the quote appear in it? And does the quote, in context, actually say what the claim says? The lab's function answers the first two exactly and the third not at all — it checks characters, not meaning. That is an honest limitation, and Section 8 measures exactly how much it buys and what it leaves on the table.

> **Key idea.** A citation is a pointer; grounding requires that the accessible source text actually supports the claim. Retrieval relevance alone cannot establish entailment. If your metric counts citations, it is measuring the pointers, not the support — and a system optimized for that metric will produce well-cited unsupported answers.

Multi-hop claims make the gap worse. A conclusion that needs two premises — "the return window is 30 days, so a purchase from 20 days ago can still be returned" — needs both premise links plus a valid inference. The lab checks one claim against one document. A multi-hop claim checked against one document is a claim checked halfway: each premise can be supported while the inference is invalid, and no single substring check will catch it.

Split multi-hop conclusions into their premises and the inference step, and check each one. An inference is itself a claim, and it needs its own evidence — usually the two premises together, not either one alone.

<a name="chapter-section-7"></a>

## 7. From code to logic

Up to now the checker has been a function. It is useful to step back and describe it as a small logic, because the logic makes the design's promises explicit — and explicit promises can be tested.

Every claim falls into exactly one of three verdicts. **Supported**: the span appears in the cited evidence, the quote is non-empty, and the evidence id is authorized. **Contradicted**: the evidence says the opposite — the policy says shipping is not free, and the claim says it is free. **Insufficient**: the evidence says nothing about the claim at all — the source never measured accuracy, and the claim is about accuracy.

The lab's function collapses the last two into `False`, and that collapse is worth noticing: `False` means "not supported," and it does not say whether the evidence disagrees or is silent. A production checker should keep the three verdicts separate, because the response differs. A contradicted claim should be corrected. An insufficient claim should be abstained on. Treating them the same loses information the user needs.

| Verdict | What it means | Lab result | Correct response |
|---|---|---|---|
| Supported | Span appears in cited evidence | `True` | State the claim with its citation |
| Contradicted | Evidence says the opposite | `False` | Correct the claim, do not state it |
| Insufficient | Evidence is silent on the claim | `False` | Abstain or mark as uncertain |

Read the response column as a list of promises. Each one is a property you can write a test for. "State the claim with its citation" is a test: a supported claim appears in the answer with its span. "Correct the claim" is a test: a contradicted claim never appears as stated. "Abstain" is a test: an insufficient claim produces no statement, or a statement marked uncertain. The verdict table turns good intentions into checkable facts.

A verdict $V(c, e)$ describes the outcome for claim $c$ against evidence $e$. Here $V$ is the verdict function, $c$ is the claim, $e$ is the evidence, and the value is one of supported, contradicted, or insufficient. That notation draws the boundary between the two halves of the system precisely.

The checker lives in verdicts: it classifies claims against evidence. The answer lives in statements: it decides what to say given the verdicts. When something goes wrong, that boundary tells you where to look. If a claim was misclassified, fix the checker. If a contradicted claim was stated anyway, fix the answer layer.

![Three doors labeled SUPPORTED, CONTRADICTED, and INSUFFICIENT: behind the first the claim "30 days" with a blue checkmark, behind the second the same claim with a red X, behind the third an empty room with a question mark and an "abstain" sign](../../docs/diagrams/textbook/37-three-doors.svg)

**Figure 37.3.** The same claim behind three doors: supported is stated with its citation, contradicted is corrected, not stated, and insufficient means abstain.

Production needs a few more distinctions than this chapter's checker. A claim can be **partially supported**: the evidence supports the number but not the unit, or the date but not the condition. A claim can be supported by one version and contradicted by another, which needs an authority rule, not a recency rule.

And a claim can be **correct but unsupported**: the world agrees with it, but the cited evidence does not say so. A correct-but-unsupported claim is still an unsupported claim — grounding is about the evidence, not about the world — and the correct response is to find better evidence or abstain, not to state it because it happens to be true.

The verdict exists so that the code has somewhere to put its uncertainty instead of hiding it.

> **Common mistake.** Treating a supported claim as a true claim. Support means the cited text says it. The text itself can be wrong, stale, or misquoted out of context. Grounding checks the citation against the evidence. Truth checks the evidence against the world. They are different jobs, and only the first one is this chapter's.

<a name="chapter-section-8"></a>

## 8. The mathematics of detection

Everything so far has been about one claim, one document, one verdict. Now step back and ask how good the checker is across many claims, because a single `True` or `False` does not tell you whether the checker is useful — and the answer is a piece of arithmetic that explains why the citation-existence baseline is so tempting and so wrong.

Build a fixture of six claims against two documents. The documents are the teaching evidence: `policy` says "Return window is 30 days. Shipping is not free." and `pricing` says `Annual plan costs $120 per year.` The claims, with their true verdicts, are:

| # | Claim | Truth |
|---|---|---|
| 1 | (`policy`, `30 days`) | Supported |
| 2 | (`policy`, `free shipping`) | Unsupported |
| 3 | (`policy`, `10 days`) | Unsupported |
| 4 | (`pricing`, `$120 per year`) | Supported |
| 5 | (`pricing`, `$120 per month`) | Unsupported |
| 6 | (`missing`, `30 days`) | Unsupported |

Two claims are truly supported, four are truly unsupported. Now run two checkers over the fixture and count the outcomes. Every number below is a real run of the reference code, not a prediction.

First, the citation-existence baseline: pass a claim whenever its document id exists in the evidence map. Claims 1 through 5 cite ids that exist, so all five pass; claim 6 cites `missing`, so it fails. Against the truth, that gives 2 true positives, 3 false positives, 0 false negatives, and 1 true negative.

Its precision — the fraction of passed claims that are truly supported — is $2 / (2 + 3) = 0.4$. Its recall — the fraction of truly supported claims it passes — is $2 / (2 + 0) = 1.0$. The baseline never misses a supported claim, because it passes almost everything.

It also passes three unsupported claims, which is the failure that matters: a precision of $0.4$ means that most of what it approves is unsupported.

Second, the lab's `verify`, run claim by claim. It passes claims 1 and 4 and rejects the other four. Against the truth, that gives 2 true positives, 0 false positives, 0 false negatives, and 4 true negatives. Its precision is $2 / (2 + 0) = 1.0$. Its recall is $2 / (2 + 0) = 1.0$.

On this fixture, the exact-match checker is perfect — and that perfection deserves suspicion, because the fixture was designed so that the unsupported claims fail on characters: wrong numbers, missing documents, absent words. A fixture with paraphrases would show the checker's recall falling, because true claims stated in different words would fail the substring test. Section 5 already warned you about that direction.

Now define the two numbers a grounding report should always carry. Let $S$ be the number of supported claims and $N$ be the number of checked claims. Then the coverage is:

$$G = \frac{S}{N}$$

Here $G$ is the grounding coverage, $S$ is the number of supported claims, and $N$ is the number of claims checked. On the fixture, $G = 2 / 6 \approx 0.333$: one third of the claims are supported. Coverage answers "how much of this answer is grounded?" — and it is a different question from "is this answer grounded?", which the lab's boolean answers with `False` for the whole list, since `verify` over all six claims returns `False`. Both numbers belong in the report: the boolean for the gate, the coverage for the diagnosis.

And precision and recall deserve their own formulas, because they are the numbers that separate the two checkers. Let $TP$ be true positives, $FP$ false positives, and $FN$ false negatives. Then:

$$P = \frac{TP}{TP + FP}, \qquad R = \frac{TP}{TP + FN}$$

Here $P$ is precision, the fraction of passed claims that are truly supported; $R$ is recall, the fraction of truly supported claims that are passed; $TP$ is the count of supported claims the checker passed; $FP$ is the count of unsupported claims it passed; and $FN$ is the count of supported claims it rejected.

The baseline scores $P = 0.4$ and $R = 1.0$. The lab checker scores $P = 1.0$ and $R = 1.0$ on this fixture. The gap in precision — $0.6$ — is the whole argument for checking the quote instead of counting the citation.

Work one more number by hand, because it shows what the fixture cannot. Suppose a seventh claim is added: (`policy`, `returns are accepted for a month`), which is true in meaning but shares no exact words with the evidence. The truth is supported; `verify` returns `False`. That is one more false negative, so recall falls to $R = 2 / (2 + 1) \approx 0.667$, while precision stays at $1.0$.

The checker is still safe — it never approves an unsupported claim — but it is now incomplete. That asymmetry is the design: the lab's checker is built to be precise first and complete second, because a false positive is a stated falsehood and a false negative is an abstention.

An abstention can be fixed by finding better evidence. A stated falsehood has already reached the user.

Now the assumptions, because they matter as much as the formulas. The fixture's truth labels were assigned by the chapter, not measured by human annotators — a production evaluation needs labeled data with agreement measured between annotators. The fixture is tiny: six claims, two supported, and one claim either way moves precision and recall by large steps.

And the fixture's unsupported claims all fail on characters, which flatters the exact-match checker. Treat the numbers as a demonstration of the method — how to count, what to report, and which direction the baseline fails — not as a measurement of a real system. Its value is what it motivates: report precision and recall separately, never a single accuracy number, because a single number hides whether the checker is passing lies or rejecting truths.

<a name="chapter-section-9"></a>

## 9. The cost of checking everything

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what the checker itself costs, and what that cost means for an answer with many claims.

Look again at the code. For each claim, the function does a dictionary lookup for the id, a type check, a strip, and one substring search: `q in evidence[i]`. The substring search is the expensive step. In the worst case it scans the whole document for each position of the quote, so its cost grows with the product of the quote length and the document length.

Call the quote length $|q|$ and the document length $|d|$. Then one claim costs $O(|q| \cdot |d|)$ in the worst case, where $O(|q| \cdot |d|)$ means the work grows with the product of the two lengths. For an answer with $N$ claims against documents of length $|d|$, the total is $O(N \cdot |q| \cdot |d|)$.

Work it out for numbers you can feel. A quote of 20 characters against a document of 2,000 characters costs at most $20 \cdot 2000 = 40{,}000$ character comparisons in the worst case. Ten claims against the same document cost at most $400{,}000$. Those are small numbers — and in practice Python's substring search is far faster than the worst case, because it skips ahead on mismatches.

The checker is cheap for the short documents a support agent cites, and it stays cheap, because evidence spans are short and answers have few claims.

But the quadratic shape has a sharper edge when the documents are long. A quote checked against a whole book — a document of $1{,}000{,}000$ characters — costs up to $20 \cdot 1{,}000{,}000 = 20{,}000{,}000$ comparisons per claim in the worst case. The fix is the same as for the frontier in Lesson 36: prune first, check second.

Retrieve the candidate span first, then check the quote against the span — a few hundred characters — instead of the whole document. A checker that scans whole documents is a checker that pays for retrieval's job.

The same shape appears in a second place, and it is worth naming. An answer with $N$ claims needs $N$ checks, and each check is independent — so the checks parallelize trivially. But the verdicts do not compose trivially: one unsupported claim fails the whole answer, so the answer's verdict is only known when the last check finishes. The latency of grounding an answer is the latency of its slowest claim check, not the average. Keep the evidence short, keep the spans local, and the gate stays fast.

![A tiny document labeled "span, 200 chars" with a magnifying glass and a blue checkmark, and a huge book labeled "whole book, 1,000,000 chars" with a tired stick figure pushing it uphill; an arrow points from the book to the span](../../docs/diagrams/textbook/37-span-check.svg)

**Figure 37.4.** Check the quote against the 200-character span, not the 1,000,000-character book: the same quote, 5,000× less work. Retrieve the span first, then check.

Notice the pattern across Sections 6, 8, and 9. All three are the same kind of argument: a small per-unit cost or error, repeated across many claims, becomes a structural problem. The response is also the same in all three cases: do not just try harder. Change the structure — check the quote instead of counting the citation, report precision and recall separately, check spans instead of whole documents. That is what agent engineering is.

<a name="chapter-section-10"></a>

## 10. Existence, exact match, and entailment

Three mechanisms from Section 2 deserve a fuller treatment now that you have seen the checker and the fixture working, because choosing between them is the first architectural decision in any grounding project, and it is easy to get wrong.

A **citation-existence check** passes a claim whenever the cited document id exists. It is simple, it needs no text access, and its precision on the Section 8 fixture is $0.4$ — it passes three unsupported claims out of five. Its weakness is the one from Section 6: it measures the pointer, not the support. Use it only as a liveness check — "did the system cite something that exists?" — and never as a grounding verdict.

An **exact-match check** — the lab's `verify` — passes a claim when its exact quote appears in the cited document. It is cheap, deterministic, and testable, and its precision and recall on the fixture are both $1.0$. Its weakness is the one from Section 5: it fails true paraphrases and passes dangerous substrings, negations, and truncations. Use it as the first pass: fast, strict, and honest about what it cannot see.

An **entailment judge** reads the claim and the evidence and decides whether the text supports the claim, including paraphrases, negations, and multi-hop inferences. It is the only one of the three that answers the real question. Its weakness is that it is itself a model, with its own errors, its own cost, and its own need for calibration — a judge that is wrong 10% of the time is a gate that lets one unsupported claim in ten through.

Use it as the second pass, on the claims the exact-match checker could not decide, and measure its precision and recall on labeled data the same way Section 8 measured the first two.

These three compose. An existence check filters out citations to nowhere. An exact-match check settles the easy claims. An entailment judge handles the rest. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Start with exact matching and measure its precision and recall. Add an entailment judge only for the claims exact matching cannot decide. Never let a citation count stand in for a support verdict.

The common failure is the reverse: reaching for an entailment judge to solve a problem that exact matching handles cleanly, or — worse — reporting a citation count as if it were a grounding score. Each additional mechanism adds cost, latency, and failure surfaces. A support answer does not need a committee. If you find yourself designing a judge for claims whose exact quotes are already in the evidence, stop and run the cheap check first.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real trust.

> **Misunderstanding 1 — "It has a citation, so it is grounded."** No. A citation is a pointer. Grounding requires the cited text to support the claim, and the citation-existence baseline from Section 8 passes unsupported claims with precision $0.4$. Count support, not citations.

> **Misunderstanding 2 — "Exact match proves the claim is true."** No. Exact match proves the quote appears in the document. The document can be wrong, stale, or quoted out of context — and a substring can pass while meaning the opposite, as the negation case in Section 5 shows. Grounding checks the citation against the evidence. Truth checks the evidence against the world.

> **Misunderstanding 3 — "A supported claim means a grounded answer."** No. An answer is grounded only when every claim in it is supported. One unsupported claim in a five-claim answer fails the whole answer, and the supported four do not rescue it. Report coverage alongside the verdict, and do not let the count pretend the answer passed.

> **Misunderstanding 4 — "Abstention is a failure."** No. Abstention is the correct output for an unsupported claim. A system that cannot abstain will eventually state something false with confidence, and a confident falsehood with a citation costs more trust than a refusal. Measure abstention coverage as a feature, not a defect.

> **Misunderstanding 5 — "Grounding is a retrieval problem."** No. Retrieval finds documents that might support a claim. Grounding decides whether they do. A perfectly relevant document can contradict the claim, and a perfectly grounded answer can cite a document no retriever would rank first. Keep the two jobs separate, and measure each one on its own terms.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of checking a claim against its evidence before trusting it.

### Q1 · Beginner: trace the guards

**Question.** Evidence is `{'a': 'Policy: 30 days', 'b': 'Policy: 10 days'}`. Evaluate `verify` for the claims `[('a', '30 days')]`, `[('a', '10 days')]`, `[('missing', '30 days')]`, `[]`, and `[('a', ' ')]`. Which guard fails in each failing case?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The first claim passes all four conditions: `a` exists, `'30 days'` is a string, it is non-empty after stripping, and it appears in document `a`. The second fails only on the substring check: `'10 days'` is not in `'Policy: 30 days'`. The third fails on the id check: `missing` is not in the evidence, and short-circuiting means the substring check never runs.

The empty list fails on `bool(claims)` before any claim is examined. The blank quote fails on `bool(q.strip())`: the string exists and is a string, but it is empty after stripping.

**Answer.** `True`, `False` (substring), `False` (id), `False` (empty list), `False` (blank quote).

**What this teaches.** The guards are ordered deliberately, and each failing case isolates exactly one of them. If you reorder the conditions — for example, putting the substring check before the id check — the missing-id case would raise a `KeyError` instead of returning `False`. Order is part of the contract.

</details>

### Q2 · Calculation: precision and recall

**Question.** On the Section 8 fixture, the citation-existence baseline scores precision $0.4$ and recall $1.0$, while `verify` scores $1.0$ and $1.0$. Show the counts behind both, and explain what the baseline's $0.4$ means in plain language.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The fixture has 2 truly supported claims and 4 truly unsupported ones. The baseline passes claims 1–5 (all cite existing ids) and rejects claim 6. So $TP = 2$, $FP = 3$, $FN = 0$, $TN = 1$. Precision is $P = 2 / (2 + 3) = 0.4$; recall is $R = 2 / (2 + 0) = 1.0$.

The lab checker passes claims 1 and 4 and rejects the rest, so $TP = 2$, $FP = 0$, $FN = 0$, $TN = 4$. Precision is $P = 2 / (2 + 0) = 1.0$; recall is $R = 2 / (2 + 0) = 1.0$.

**Answer.** Baseline: $TP = 2$, $FP = 3$, $FN = 0$, $TN = 1$, $P = 0.4$, $R = 1.0$. Lab checker: $TP = 2$, $FP = 0$, $FN = 0$, $TN = 4$, $P = 1.0$, $R = 1.0$.

**What this teaches.** In plain language, the baseline's $0.4$ means that of every five claims it approves, only two are actually supported — the other three are unsupported claims it waved through. A recall of $1.0$ sounds good until you see it was bought by passing almost everything. Report precision and recall together, or the numbers will lie to you.

</details>

### Q3 · Coding: implement and test the checker

**Question.** Add tests for a quote that is a substring of the real span, a non-string quote, and a claim whose evidence id exists but whose quote lives in a different document.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The substring case documents a known limitation: `('a', '30 day')` returns `True`, because `'30 day' in 'Policy: 30 days'`. Write the test as a documented limitation, not as a passing expectation you are proud of — the test records what the checker cannot see. The non-string case pins down the type guard: a quote of `30` (an integer) must return `False`, not raise a `TypeError`.

The wrong-document case is the Section 3 test: `('a', '10 days')` must return `False` even though the quote exists somewhere in the evidence.

```python
docs = {'a': 'Policy: 30 days', 'b': 'Policy: 10 days'}
assert verify([('a', '30 day')], docs) is True  # known limitation: prefix matches
assert verify([('a', 30)], docs) is False       # non-string quote rejected
assert verify([('a', '10 days')], docs) is False  # quote lives in b, not a
```

Trace the second assertion: `isinstance(30, str)` is `False`, so the `and` short-circuits and the claim fails without ever reaching the substring check — which would have raised a `TypeError` on `30 in 'Policy: 30 days'` in Python 3. These three assertions are real runs of the reference code, not predictions.

**What this teaches.** Tests document limitations as well as behavior. The substring test does not say the checker is right; it says the checker is honest about where it is weak. And the type-guard test proves the ordering of the conditions, not just their presence.

</details>

### Q4 · Intermediate: from exact match to entailment

**Question.** Design the next layer: an entailment judge for the claims exact matching cannot decide, without letting it quietly approve unsupported claims.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference design.** Start from the runnable minimal answer in [solution.py](solution.py): the exact-match checker as the first pass. Route every claim through it first. Claims it passes are done. Claims it rejects go to a second pass — an entailment judge that reads the claim and the cited span and returns one of the three verdicts from Section 7: supported, contradicted, or insufficient.

Build a labeled fixture with negation, numerical units, partial support, and multi-hop chains, following the deep dive's design: direct support, missing evidence, conflicting versions, and correct-but-unsupported guesses. Compare the citation-existence baseline and the two-pass checker on it, and report precision and recall for unsupported-claim detection, plus abstention coverage — the fraction of unsupported claims that produce an abstention rather than a statement.

Require source versions and exact spans in the judge's input, and resolve version conflicts by authoritative version, not recency alone. Calibrate the judge on human annotations, and measure its errors in both directions: a judge that is too strict abstains on true claims, and a judge that is too lenient states false ones. Report both error rates, and let the task owner decide the trade-off. The exact-match first pass stays in place as the cheap, deterministic gate — the judge only sees what the cheap check could not decide.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that the new grounding system improves on the citation-existence baseline?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze a claim–span fixture that covers direct support, missing evidence, negation, conflicting versions, partial support, multi-hop chains, and correct-but-unsupported guesses. For each claim, record the expected verdict, the authorized evidence ids and versions, and the exact spans. Run the citation-existence baseline, the exact-match checker, and the two-pass system against the same fixture, the same evidence, and the same budgets.

Report precision and recall of unsupported-claim detection, grounding coverage $G = S / N$, abstention coverage, and the false-positive rate — the fraction of unsupported claims that were stated as if supported.

For stochastic judges, use paired claims and record model versions and seeds, so that the comparison measures the judge rather than the luck of a particular sample. Prefer exact matching when it is sufficient. Enable an entailment judge only for the claims exact matching cannot decide. Require versioned evidence and exact spans before any verdict is trusted.

**Limits.** A frozen fixture establishes mechanism behavior, not live-model quality. A judge that is perfect on labeled fixtures can still fail on live answers with ambiguous phrasing, stale evidence, or version conflicts no annotator foresaw. Production requires online evaluation against service-level objectives, continuous re-measurement of precision and recall on fresh annotations, and a rollback to abstention when the judge's error rate crosses its budget. State these limits in the report, alongside the results.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

Grounding is a per-claim check, not a per-answer check: split the answer into atomic claims, check each one against the evidence it cites, and abstain on the ones that fail. A citation is a pointer, not a proof — the citation-existence baseline passes unsupported claims with precision $0.4$ on the chapter's fixture, while the exact-match checker scores $1.0$ on both precision and recall.

The checker is one line with four guards in a deliberate order: the id must exist, the quote must be a string, it must be non-empty after stripping, and it must appear in the cited document — and the order is what keeps a bad claim from crashing the function.

Exact matching is precise but blind: it passes truncated substrings and negated quotes, and it fails true paraphrases, so it is the first pass, not the whole system. Report precision and recall separately, and coverage $G = S / N$ alongside the boolean verdict, because a single number hides whether the checker is passing lies or rejecting truths.

And abstention is not a failure — it is the correct output for an unsupported claim, and a system that cannot abstain will eventually state something false with a citation.

**Self-check.** Can you explain support, contradiction, and insufficiency without naming a retrieval system? Can you derive precision $P = TP / (TP + FP)$ and recall $R = TP / (TP + FN)$ from the fixture's counts, and say why the baseline's $0.4$ is the number that matters? Can you write a new assertion, add it to the tests, and show it failing on an implementation that checks the substring before the id?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 37-grounding --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into claim-level evidence and abstention. Lesson 38 turns from checking what a model says to controlling how much work it is allowed to take on — the point where grounding stops being the whole story and backpressure begins.
