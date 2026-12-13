# Shrinking a history without losing what it promised

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** L3 · **Suggested time:** 60–120 min with the exercises · **Prerequisites:** Lessons 06 (agent loop) and 08 (context engineering), especially the quadratic cost of full history

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have a working compactor and a concrete sense of what it keeps and what it drops. Second pass: Sections 5–9, then run the extension in [DEEP_DIVE.md](DEEP_DIVE.md) and change one variable at a time.

The mathematics in Sections 7 and 8 is the reason the code in Section 4 looks the way it does. Read them in that order and the reverse scan will feel earned rather than imposed.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. The instruction that disappeared](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the compactor](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: summary or structured state?](#chapter-section-6)
- [7. From code to compaction algebra](#chapter-section-7)
- [8. The mathematics of repeated compaction](#chapter-section-8)
- [9. The cost of remembering everything, and of forgetting](#chapter-section-9)
- [10. FIFO, free summary, structured state](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. The instruction that disappeared

An order moves from pending to shipped. The user also said not to notify anyone. Which part of the history must survive compaction?

![Three-panel example: Pinned constraint — Do not send a notification — Not an overwritable status / Same-key status — Pending → shipped — Keep the newest unpinned status / Compact history — Constraint + shipped — Fewer records, same promise](../../docs/diagrams/textbook/26-mobile-example.svg)
**Figure 26.1.** Fewer records, same promise.

Imagine an agent helping a user book a flight. Early in the conversation the user says, very clearly: "Never submit anything without my approval." Then the conversation goes on. Ten more messages arrive — small talk, a change of dates, a question about luggage, a joke about the airline food. The history grows long, the context budget runs out, and the runtime compacts the old turns into a short summary so the agent can keep working.

The summary reads: "User is planning a trip. Prepare the submission."

The agent prepares the submission. It does not ask for approval, because the summary never mentions approval. The constraint is gone — not because anyone removed it, not because the user changed her mind, but because a compression step quietly dropped the one sentence that governed what the agent was allowed to do.

This is the failure this chapter is about. Compaction is necessary: histories grow, budgets do not, and Lesson 06 showed that resending full history makes every decision more expensive than the last. But compaction is lossy by definition, and the loss is not random. A summary keeps what is frequent, fluent, and easy to paraphrase.

It drops what is rare, negative, and conditional — exactly the properties of a constraint. "Never submit without approval" is a negation, it appears once, and it conditions everything after it. It is the first thing a free summary loses.

The fix is to stop treating the history as one undifferentiated pile of text. Some events are **pinned**: they are constraints, policies, or decisions that must survive any compression. Some events carry a **key**: they are the latest state of something that changes, and only the latest one matters. The rest are unkeyed observations, kept as they are.

Compaction then becomes a rule, not a guess: keep every pinned event, keep every unkeyed event, keep only the latest event per key, and preserve the original order. That rule is this chapter's mechanism, and it is small enough to write in seven lines.

> **Key idea.** Compress the narrative, never the obligation. A summary may shorten prose, but a constraint must survive compaction as a trusted field, not as a sentence that a summarizer might drop. If you remember one sentence from this chapter, remember that one.

The rest of this chapter is the engineering that makes that sentence true: how the rule is implemented, what it keeps and what it drops, what happens when a summary is mistaken for a policy, how much compression you actually get, and how repeated compaction drifts over time.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any code, there are five words. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and every later section will feel mysterious.

### event

An event is one record in the history: a dictionary with optional fields. In this chapter an event may carry a `key`, a `pinned` flag, and any other data, such as a `note` or a `v` value. The history is a list of events in the order they happened, and that order is part of the meaning.

### key

A key is a label on an event that says "this event is the current state of one named thing", such as `'order-status'` or `'address'`. Events with the same key describe the same thing at different times. Only the latest one is current; the older ones are superseded. An event without a key is not a state update at all — it is an observation, and observations are never superseded.

### pinned

Pinned is a flag on an event that says "this must survive compaction". A pinned event is a constraint, a policy, or a decision that later reasoning depends on. Pinning is set by the system or the user, never inferred by a summarizer, because the summarizer is the component that would drop it.

### compaction

Compaction is a map from a history to a smaller history that preserves what later decisions need. It is lossy unless every detail is retained, and the loss must be chosen deliberately: which events may go, which must stay, and what the compacted result is allowed to be used for.

### evidence

Evidence is a reference to the original event an assertion came from: an event ID, a source, a timestamp. A compacted history that keeps conclusions but drops their evidence lets a later decision trust a claim nobody can check. Keeping evidence IDs is what makes a compacted history auditable.

![Conclusion card order-status v12 tied to event #14, auditable, next to the identical card with its string cut, unauditable](../../docs/diagrams/textbook/26-evidence-string.svg)
**Figure 26.2.** Conclusion card order-status v12 tied to its original event #14: auditable. The identical card with its string cut is unauditable.

Notice what is missing from these definitions. There is no mention of a model, a summarizer, or a token counter. That is deliberate. Compaction is a data idea, not a model idea. You can understand all of it with a list of dictionaries standing in for the history, no model, no API key, no account. That is exactly what this chapter does.

One more distinction, because it prevents a common confusion later: **compaction** and **summarization** are not the same thing. Compaction is the general operation: make the history smaller while preserving what matters. Summarization is one way to do it — rewrite old turns as prose — and it is the riskiest way, because prose can be fluent and wrong at the same time. The rule in this chapter compacts without summarizing anything. It drops superseded events and keeps everything else verbatim. Section 6 explains why that conservatism is the point.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us watch one history go through the compactor. Four events: a pinned policy, two status updates for the same key, and one unkeyed note. Here is the whole run, measured by running the reference code:

```python
events = [{'pinned': True, 'key': 'policy'},
          {'key': 'x', 'v': 1},
          {'key': 'x', 'v': 2},
          {'note': 'raw'}]
compact(events)
# -> [{'pinned': True, 'key': 'policy'},
#     {'key': 'x', 'v': 2},
#     {'note': 'raw'}]
```

Walk through it slowly, because every later section refers back to this trace.

| Position | Event | Decision | Why |
|---|---|---|---|
| 0 | `{'pinned': True, 'key': 'policy'}` | Keep | Pinned events always survive |
| 1 | `{'key': 'x', 'v': 1}` | Drop | Same key as position 2, and older |
| 2 | `{'key': 'x', 'v': 2}` | Keep | Latest event for key `'x'` |
| 3 | `{'note': 'raw'}` | Keep | No key, so never superseded |

Three things in this table deserve attention.

First, **the pinned event survives even though it has a key**. Pinning beats keying: a pinned event is kept regardless of what else shares its key. That is the whole point of pinning. The policy event could have a hundred newer events with the same key and it would still survive, because it is a constraint, not a state update.

Second, **the dropped event is the older one, and only the older one**. The compactor does not drop a key entirely; it drops all but the latest. The current state of `'x'` — version $2$ — is preserved exactly. A later decision that needs the order status gets the right answer, just without the history of how it got there.

Third, **the output preserves the original order**. The kept events appear in the same relative order they had in the input: policy first, then the latest status, then the note. Order is part of the meaning of a history — a correction only makes sense after the thing it corrects — so a compactor that reordered events would corrupt the story even while keeping the right set.

Now the scale version of the same run. A longer history — 19 events, measured — with a pinned policy, twelve status updates for `'order-status'`, three address updates, two unkeyed notes, and a pinned budget:

```python
# 19 events in, 6 events out
# kept: pinned policy, order-status v12, address v3,
#       two unkeyed notes, pinned budget
```

Nineteen events become six. The compression ratio is $\rho = \frac{6}{19} \approx 0.316$, where $\rho$ is the fraction of events kept. Two-thirds of the history was superseded status — twelve status updates collapsed to one, three address updates collapsed to one — and everything that was not superseded survived untouched. Section 7 derives the ratio in general.

<a name="chapter-section-4"></a>

## 4. Building the compactor

Here is the complete compactor. It is seven lines long, and you should read every one of them, because there is nothing else hiding behind it — no model, no summarizer, no hidden state.

```python
def compact(events):
    seen=set(); kept=[]
    for e in reversed(events):
        k=e.get('key')
        if e.get('pinned') or k is None: kept.append(e.copy())
        elif k not in seen: seen.add(k); kept.append(e.copy())
    return list(reversed(kept))
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

`for e in reversed(events)` scans the history backwards, from the newest event to the oldest. The reverse scan is the trick that makes the whole function simple: walking backwards, the first time you meet a key you are looking at its latest event, and every later meeting of the same key is an older event you can drop. A forward scan would need to remember which events to delete later; the reverse scan decides immediately.

`k=e.get('key')` reads the event's key, or `None` if it has none. `None` is the marker for "this event is not a state update". Unkeyed events are observations, and observations are never superseded, so they are always kept.

`if e.get('pinned') or k is None: kept.append(e.copy())` is the keep rule, first branch. A pinned event is kept, and an unkeyed event is kept. Both are kept unconditionally — no check against `seen`, no comparison with anything else. Note `e.copy()`: the compactor copies each kept event instead of keeping a reference to the original.

The test asserts this explicitly — `compact(events)[0] is not events[0]` — because a compactor that returned aliases would let a later mutation of the output corrupt the input history. Copying is hygiene, and the test pins it.

`elif k not in seen: seen.add(k); kept.append(e.copy())` is the keep rule, second branch. A keyed, unpinned event is kept only if its key has not been seen yet in the reverse scan — that is, only if it is the latest event for that key. The first meeting adds the key to `seen`; every later meeting of the same key falls through both branches and is dropped silently.

`return list(reversed(kept))` restores the original order. The `kept` list was built backwards, so it is reversed once at the end. One reversal, not a sort: the relative order of kept events is exactly their order in the input.

### Edge cases, measured

The empty history compacts to the empty history: `compact([]) == []`. No special case is needed; the loop simply never runs.

Two pinned events with the same key are both kept, measured: `[{'pinned': True, 'key': 'k', 'v': 1}, {'key': 'k', 'v': 2}, {'pinned': True, 'key': 'k', 'v': 3}]` compacts to all three events. Pinning is per-event, not per-key. That is a deliberate choice: a pinned event is a constraint that must survive, and two constraints on the same key are two constraints, not one superseding the other.

If you wanted only the latest pinned event per key, you would need a different rule — and you would need to justify why a constraint may be dropped.

Order preservation holds in the general case, measured: `[{'key': 'a', 'v': 1}, {'key': 'b', 'v': 1}, {'key': 'a', 'v': 2}, {'key': 'c', 'v': 1}]` compacts to `[{'key': 'b', 'v': 1}, {'key': 'a', 'v': 2}, {'key': 'c', 'v': 1}]`. The surviving `'a'` event is the newer one, and it stays in its original position relative to `'b'` and `'c'`.

### What this code is not

This is not a summarizer. Nothing here rewrites text, and nothing here invents facts. The output is a subset of the input, verbatim, in order. This is not a token-budget enforcer: the function takes no budget and makes no promise about the output size. A history of a thousand pinned events compacts to a thousand pinned events.

And this is not a relevance ranker: it does not judge which events matter, it applies a rule. The judgement — what to pin, what to key — lives outside the function, in the system that builds the history. That separation is the point: the compactor is dumb and checkable, and the intelligence lives where it can be reviewed.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A compactor that only works when the history is tidy is a demo. The interesting part of the design is the failure modes, because a compaction step meets far more awkward histories in production than clean ones. There are four failure modes in this chapter, and one silent danger outside the code.

**A dropped constraint.** The approval case from Section 1: the constraint "never submit without approval" lived in an ordinary message, was never pinned, and a summary dropped it. The agent then acted without approval. The failure is not that the summary was wrong about the topic — "prepare submission" is a reasonable summary of a trip-planning conversation.

The failure is that a summary is judged by fluency, and fluency does not include obligations. The fix is structural, not editorial: keep approval state as a separate trusted field, outside the summarizable text, and check that field before acting. A summary may shorten narrative only.

**A dropped negation or correction.** "Do not use the old address" compacts to "use the old address" if the negation is lost. "The budget is 500 dollars, not 5,000 dollars" compacts to "the budget is 5,000 dollars" if the correction is lost. Negations and corrections are single words that reverse meaning, and they are exactly the words a lossy compression is most likely to drop, because they are short, infrequent, and invisible to a fluency metric.

Any compactor that cannot prove it preserves negations must be treated as suspect for any history that contains them.

**Pinned explosion.** Pinning is the safety mechanism, and like every safety mechanism it can be overused. If everything is pinned, nothing compacts, and the history grows until it exceeds the budget anyway. A history of a thousand pinned events compacts to a thousand pinned events, and the budget error arrives exactly when the system can least afford it.

Pinning needs a budget of its own: the mandatory state must fit, and if it does not, the correct response is explicit failure or retrieval — never silent dropping. A compactor that silently drops a pinned event to fit a budget has broken the one promise pinning exists to make.

**Alias corruption.** If the compactor returned references to the original events instead of copies, a later mutation of the compacted output would corrupt the stored history. The teaching code copies each kept event with `e.copy()`, and the test asserts the copy is not the original. That is a shallow copy: nested structures inside an event are still shared.

A deeply nested event mutated in place would still leak through. Production code that compacts nested state needs a deep copy, or immutable events, and the choice should be written down rather than assumed.

**The silent danger: treating the summary as the ledger.** A compacted history is a derived view, not the authoritative record. If the original log is discarded and the summary becomes the only record, then every later decision trusts a lossy artifact that may have invented facts. Summaries can invent facts — a fluent sentence about a meeting that never happened, a confident number that was never stated — and a summary that has become the ledger has no original left to check it against.

The rule is absolute: **keep the durable event log, and treat every compaction as a derived view**. If storage forces a choice, keep the log and regenerate the view; never keep the view and discard the log.

> **Common mistake.** Judging a compaction by how fluent the result reads. Fluency is the wrong metric. The right metrics are constraint retention (did every pinned event survive?), evidence preservation (can every conclusion be traced to an event ID?), and drift across rounds (Section 8). A fluent summary that dropped the approval condition is a failure, not a success.

One more detail deserves a second look: the compactor drops superseded events without recording that it did so. The output contains no note saying "eleven older status updates were removed". For a teaching lab that is fine. For production, the compaction itself should be an event in the log — which policy ran, what it dropped, what it kept — so that a later audit can reconstruct what the agent saw when it acted.

A decision made on a compacted history is only as defensible as the record of the compaction.

<a name="chapter-section-6"></a>

## 6. The hard question: summary or structured state?

So far the compactor has dropped superseded events and kept everything else verbatim. Real systems usually go further: they replace old turns with a model-written summary. The question this section answers is: when is that safe, and what must never be summarized?

Consider the exact case from the editorial material. The user says "never submit without approval", then ten unrelated messages arrive. A summary says "prepare submission". Is it safe to execute?

No. The mandatory approval condition has disappeared. The summary is not lying about the topic — the user is indeed preparing a submission — but it has dropped the condition that governed the action. The agent that executes on that summary has violated a constraint it never saw.

Work through the three candidate designs, because the comparison is the lesson.

**FIFO (first in, first out).** Keep the most recent $N$ events, drop the rest. The approval condition survives only if it happens to be recent. Ten unrelated messages push it out, and the agent acts without approval. FIFO is simple, predictable, and wrong for constraints: recency is not importance.

**Free summary.** Replace old turns with model-written prose. The approval condition survives only if the summarizer judges it important. Summarizers judge by salience and fluency, and a one-sentence negation in a long conversation is neither salient nor fluent. The condition is dropped, and the summary reads perfectly. Free summarization is fluent, compact, and untrustworthy for obligations.

**Structured state plus summary.** Keep the constraint as a separate trusted field — `requires_approval: true`, with the source event ID — and let the summary shorten only the narrative. The summary may say "prepare submission" and the agent still cannot submit, because the action path checks the structured field, not the prose. The narrative is lossy; the obligation is lossless.

![Three funnels: FIFO drops the oldest events, a free summary lets the never-submit condition evaporate, structured state carries the constraint as a pinned tag with its source event ID](../../docs/diagrams/textbook/26-three-funnels.svg)
**Figure 26.3.** Three funnels side by side: FIFO drops the oldest events out the bottom, a free summary lets the never-submit condition evaporate, structured state carries the constraint through as a pinned tag with its source event ID.

> **Key idea.** Separate what must be true from what is merely narrative. Constraints, pending effects, and verified facts live in structured fields with source IDs. Prose is for background. An action may read the prose for context, but it must never take permission from it.

This is also why the teaching compactor is deliberately conservative: it drops only superseded keyed events, and it drops them verbatim, without rewriting anything. It is the structured-state design in miniature. The pinned events are the structured fields. The unkeyed events are the narrative. The keyed events are the state. Nothing is paraphrased, so nothing can be invented, and the only loss is the history of how a state reached its current value — which is, by definition, superseded.

A production design adds one more rule: **missing necessary facts require recovery or explicit failure, not optimistic interpretation**. If the compacted history cannot answer whether approval is required, the agent must fetch the original log, ask the user, or refuse — in that order of preference. Optimistic interpretation — "the summary does not mention approval, so presumably none is needed" — is how a dropped constraint becomes an unauthorized action. Absence of evidence in a lossy artifact is not evidence of absence.

<a name="chapter-section-7"></a>

## 7. From code to compaction algebra

Up to now we have talked about the compactor as code. It is useful to step back and describe it as algebra, because the algebra makes the design's promises explicit — and explicit promises can be tested.

The kept set is defined by three disjoint groups. Let $P$ be the number of pinned events, $U$ the number of unkeyed events, and $D$ the number of distinct keys among the non-pinned keyed events. Then the number of kept events is:

$$|\text{kept}| = P + U + D$$

Here $|\text{kept}|$ is the count of events in the output, $P$ is the pinned count, $U$ is the unkeyed count, and $D$ is the distinct-key count. The three groups do not overlap: a pinned event is counted in $P$ even if it has a key, an unkeyed event is counted in $U$, and a keyed unpinned event contributes at most one to $D$ — its key's latest occurrence.

Check it against the measured runs. The fixture has $P = 1$, $U = 1$, $D = 1$ (one distinct key, `'x'`), so $|\text{kept}| = 1 + 1 + 1 = 3$, which matches the measured output of three events. The longer history has $P = 2$, $U = 2$, $D = 2$ (keys `'order-status'` and `'address'`), so $|\text{kept}| = 2 + 2 + 2 = 6$, which matches the measured output of six events.

The compression ratio follows directly. Let $N$ be the number of input events. Then:

$$\rho = \frac{|\text{kept}|}{N} = \frac{P + U + D}{N}$$

Here $\rho$ is the fraction of events kept, $N$ is the input count, and $P$, $U$, $D$ are as above. For the fixture, $\rho = \frac{3}{4} = 0.75$. For the longer history, $\rho = \frac{6}{19} \approx 0.316$. The ratio is small exactly when the history is dominated by repeated updates to a few keys — twelve status updates collapsing to one is where the savings live. A history of all-unkeyed observations has $\rho = 1$: nothing compacts, because nothing is superseded.

The budget form of the same equation is the one that matters in production. If the history costs $T$ tokens and the budget is $B$ tokens, compaction suffices only when:

$$\rho \cdot T \leq B$$

Here $\rho$ is the compression ratio, $T$ is the token cost of the full history, and $B$ is the token budget. If the mandatory state alone — the pinned events plus the unkeyed observations that cannot be dropped — already exceeds $B$, no compaction policy can save the run. That is the infeasibility condition from the deep dive, and the correct response is explicit failure or retrieval, never silent dropping.

Rearranged, the condition says the required ratio is $\rho \leq \frac{B}{T}$: a history of $T = 100{,}000$ tokens against a budget of $B = 20{,}000$ tokens needs $\rho \leq 0.2$, and if the pinned and unkeyed events alone already exceed $20{,}000$ tokens, the task is infeasible as stated.

![Nineteen event boxes squeezed through a funnel into six: two pinned, two blank, two keyed, with a never submit without approval tag on a pinned box](../../docs/diagrams/textbook/26-funnel.svg)
**Figure 26.4.** Nineteen events enter the funnel; six come out — two pinned, two unkeyed, two latest-per-key — and the pinned "never submit without approval" constraint rides through untouched. Counts from the Section 7 longer history (P = 2, U = 2, D = 2).

A state machine with three outcomes captures the fate of each event: `KEEP` (pinned or unkeyed, or latest for its key), `DROP` (superseded by a newer event with the same key), and `NEVER` (the event was never eligible for keeping — there is no such outcome in this design, and that absence is the point: the rule keeps by default and drops only on a positive reason). The invariants are:

| Event | Outcome | Invariant |
|---|---|---|
| Pinned | KEEP | Survives regardless of key or age |
| Unkeyed | KEEP | Never superseded |
| Latest per key | KEEP | Current state preserved exactly |
| Older per key | DROP | Only superseded events are dropped |
| Any kept event | KEEP | Output order equals input order |

Read the invariant column as a list of promises. Each one is a property you can write a test for. "Survives regardless of key or age" is a test: pin an old event, compact, assert it is present. "Only superseded events are dropped" is a test: compact a history, assert every dropped event shares a key with a newer kept event. "Output order equals input order" is a test: compact, assert the kept events are a subsequence of the input. The algebra turns good intentions into checkable facts.

<a name="chapter-section-8"></a>

## 8. The mathematics of repeated compaction

Everything so far has been about one compaction. Now ask what happens when compaction runs again and again across a long task. The answer is a piece of arithmetic that explains why a single safe compaction can still drift into an unsafe state — and why drift must be measured, not assumed away.

Start with one round. Suppose a constraint survives one compaction with probability $q$, where $q$ is the chance that the constraint is preserved — pinned, kept verbatim, or recoverable from the log. If rounds are independent — and hold that assumption in mind, because we will come back to it — the probability that the constraint survives $r$ rounds is:

$$S(r) = q^r$$

Here $S(r)$ is the survival probability after $r$ rounds, $q$ is the per-round survival probability, and $r$ is the number of compaction rounds. Work it out for numbers you can feel. At $q = 0.99$, a constraint that survives 99 times out of 100 per round, $S(10) = 0.99^{10} \approx 0.904$ after ten rounds — one constraint in ten is gone.

At $q = 0.95$, $S(10) = 0.95^{10} \approx 0.599$: after ten rounds, only three in five constraints survive. At $q = 0.90$, $S(10) = 0.90^{10} \approx 0.349$: two in three are gone.

Now the teaching compactor's special case. For a pinned event, $q = 1$ by construction: the rule keeps pinned events unconditionally, so $S(r) = 1^r = 1$ for any number of rounds. That is the entire value of pinning, stated as arithmetic: pinning does not improve the survival probability, it removes the compounding entirely.

For an unpinned constraint summarized freely, $q$ is whatever the summarizer gives you, and it is always less than $1$, so the compounding always applies. The difference between $q = 1$ and $q = 0.99$ looks trivial for one round and is decisive over ten.

Now the assumptions, because they matter as much as the formula. The derivation assumed rounds are independent and $q$ stays constant. Real compaction violates both: a constraint dropped in round one cannot be recovered in round two, so losses are permanent rather than independent, and $q$ falls as the history gets longer, because the summarizer has more text to lose things in.

So $S(r) = q^r$ is not a prediction of a real system's drift. Treat anyone who quotes it as one with suspicion. It is a teaching model, and its value is what it motivates: measure constraint retention across rounds against an oracle, pin what must survive, and never let a summary be the only copy.

The deep dive's experiment — build long histories with negations, corrections, and pending actions, apply several rounds, and score retention — is the honest version of this formula.

The cost model for the compactor itself is exact and small. One pass over $n$ events, one set lookup per keyed event, one reversal at the end: time $O(n)$, where $n$ is the number of events, and space $O(n)$ for the output list. The copy of each kept event is $O(1)$ per event for a shallow copy, where the constant is the size of one event dictionary.

Compaction is cheap. The expensive part is not the compaction — it is the decision about what to pin, which is a design decision, not a computation.

<a name="chapter-section-9"></a>

## 9. The cost of remembering everything, and of forgetting

Lesson 06 showed that resending full history makes the total input tokens grow quadratically in the number of steps. Compaction is the answer to that cost, but it introduces a cost of its own: the cost of what is forgotten. This section prices both sides.

The remembering side is the quadratic from Lesson 06. At step $H$, the history holds $H - 1$ events; the total copying and resending work across the run is roughly $\frac{H(H-1)}{2}$ event-copies, or $O(H^2)$ in the usual notation. Compaction replaces the $H - 1$ events with the kept set, so the per-step cost grows with $|\text{kept}|$ instead of with $H$.

When the history is dominated by repeated updates to a few keys, $|\text{kept}|$ stays small while $H$ grows — the measured history of 19 events compacted to 6, and a history of 190 similar events would compact to roughly the same 6, because only the latest per key survives. That is the win: compaction converts linear growth in the resend cost into near-constant cost, as long as the keys stay few.

The forgetting side is harder to price, because it is priced in errors, not tokens. A dropped constraint can cause an unauthorized action. A dropped correction can cause a wrong address, a wrong amount, a wrong recipient. A dropped piece of evidence can cause a confident claim nobody can verify.

None of these have a token price. The honest way to state the trade-off is as a budget with two terms: the token budget, which compaction serves, and the error budget, which compaction spends. A compaction policy is acceptable only when both budgets hold — and the error budget is measured by experiment, not by inspection.

Build histories with planted constraints, compact them, and count what survives. If the count is not 100% for pinned constraints, the policy is not ready.

Notice the pattern across Sections 8 and 9. Both are the same kind of argument: a small per-round loss, repeated across many rounds, becomes a structural problem. The response is also the same in both cases: do not just try harder. Change the structure — pin what must survive, keep the durable log, measure retention against an oracle, fail explicitly when the mandatory state does not fit. That is what context engineering is.

<a name="chapter-section-10"></a>

## 10. FIFO, free summary, structured state

Compaction is one of three ways to fit a history into a budget, and choosing between them is the first design decision in any long-running agent. Each one trades something away, and the trade is worth naming before you commit to it.

**FIFO (first in, first out)** keeps the most recent $N$ events and drops the rest. Its strength is simplicity and predictability: the rule is one line, the behavior is obvious, and the output size is bounded by construction. Its weakness is that recency is not importance: a constraint stated early is dropped exactly when the conversation gets long, which is exactly when the constraint matters most. Use it only for histories where every event is equally unimportant — chatty background with no obligations.

**Free summary** replaces old turns with model-written prose. Its strength is compression: a hundred turns can become a paragraph, and the paragraph reads fluently. Its weakness is that fluency is not fidelity: summaries drop negations, merge distinct facts, invent plausible details, and lose provenance. The output is smaller and smoother — and untrustworthy for anything that governs action. Use it for narrative background that no decision will depend on, and never for constraints, amounts, addresses, or approvals.

**Structured state plus summary** is this chapter's design. Constraints, pending effects, and verified facts live in structured fields with source event IDs; the summary shortens only the narrative. Its strength is that the loss is chosen: the prose may be lossy, but the obligations are lossless, because they never enter the prose in the first place.

Its weakness is that someone must decide what is structured and what is narrative, and that decision is work — pinning rules, key design, schema maintenance. Use it whenever an action depends on the history, which is to say, whenever the history matters at all.

| Strategy | Bounded size? | Keeps constraints? | Keeps evidence? | Can invent facts? | Best when |
|---|---|---|---|---|---|
| FIFO | Yes | Only if recent | Yes, for kept events | No | No obligations in history |
| Free summary | Yes | Unreliable | No | Yes | Narrative background only |
| Structured + summary | Only if mandatory state fits | Yes, by construction | Yes, via source IDs | No, for structured fields | Actions depend on history |

The comparison at matched token budgets is the honest experiment: build long histories containing negations, corrections, pending actions, and irrelevant turns; compact each history with all three strategies at the same budget; score constraint retention, stale facts, and evidence ID preservation against an oracle; apply several rounds to measure drift.

The teaching compactor is the structured-state strategy with the summary part removed: it keeps structured events verbatim and drops only superseded state. It is the conservative end of the spectrum, and conservatism is the right default. Loosen it only with measurements that prove the loosening is safe.

The common failure is choosing the free summary by default, because it is the easiest to implement and the most impressive to demo. A fluent summary will pass every review that reads it — which is most reviews — and fail in production, where the history contains a negation nobody re-read. If you take one design rule from this section, take this: **the compaction policy is part of the contract, not an implementation detail**. Write it down, test it with planted constraints, and revisit it when the history gets longer.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real money or real trust.

> **Misunderstanding 1 — "A summary is a shorter version of the history."** No. A summary is a new text about the history, written by a component that can drop, merge, and invent. A shorter version of the history is a subset of the history — which is what the teaching compactor produces. The two are different objects with different guarantees, and only one of them preserves evidence.

> **Misunderstanding 2 — "If it reads fluently, it preserved what matters."** No. Fluency measures how smooth the prose is, not how complete it is. "Prepare submission" is fluent and drops the approval condition. The most dangerous summary is the fluent one, because nobody re-checks it.

> **Misunderstanding 3 — "Dropping old events is safe, because they are old."** No. Age is not irrelevance. A constraint stated in the first message governs the fiftieth. An address given early is still the address. Old events are superseded only when a newer event with the same key replaces them — which is exactly the rule this chapter implements, and exactly what FIFO and free summaries do not.

> **Misunderstanding 4 — "Compaction is just a token optimization."** No. Compaction changes what the agent can know, and therefore what it can do. A compaction policy is a safety decision disguised as a cost decision. Treat it with the same rigor as a permission check, because it has the same effect: it decides which facts reach the decision.

> **Misunderstanding 5 — "The compacted history is the record."** No. The durable event log is the record. The compacted history is a derived view, regenerable from the log, and it must never become the only copy. If the log is gone, a compacted history cannot be audited, corrected, or defended. Keep the log.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of tracing a compaction by hand before trusting it.

### Q1 · Beginner: count what survives

**Question.** A history has 3 pinned events, 4 unkeyed events, and 10 keyed unpinned events spread across 2 distinct keys. How many events does `compact` keep, and what is the compression ratio?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Use the kept-count formula $|\text{kept}| = P + U + D$, where $P$ is the pinned count, $U$ is the unkeyed count, and $D$ is the distinct-key count. Here $P = 3$, $U = 4$, $D = 2$. So $|\text{kept}| = 3 + 4 + 2 = 9$. The input has $N = 3 + 4 + 10 = 17$ events, so the ratio is $\rho = \frac{9}{17} \approx 0.529$.

**Answer.** 9 events kept; $\rho = \frac{9}{17} \approx 0.529$.

**What this teaches.** The ten keyed events collapse to two — one per key — and that collapse is where all the savings live. The pinned and unkeyed events are never compressible by this rule. If you need a smaller ratio, you need a different rule, and that rule needs its own safety argument.

</details>

### Q2 · Calculation: survival across rounds

**Question.** A constraint survives each compaction round with probability $q = 0.95$. What is its survival probability after 10 rounds? Why does pinning change the answer completely, and why must you not quote the formula as a production measurement?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Survival after $r$ rounds is $S(r) = q^r$. With $q = 0.95$ and $r = 10$, $S(10) = 0.95^{10} \approx 0.599$ — barely three in five. Pinning changes the answer because a pinned event has $q = 1$ by construction: the rule keeps it unconditionally, so $S(r) = 1^r = 1$ for any number of rounds.

The compounding disappears entirely. The formula assumes independent rounds with constant $q$, but real losses are permanent — a constraint dropped in round one cannot return in round two — and $q$ falls as histories get longer.

**Answer.** $S(10) = 0.95^{10} \approx 0.599$. A pinned constraint has $S(r) = 1$ for all $r$.

**What this teaches.** Do not apply the formula directly to production, for the reasons in Section 8: rounds are not independent, losses are permanent, and $q$ is not constant. The product is a teaching model. Its job is to motivate pinning and measurement — build histories with planted constraints, compact repeatedly, and count what survives — not to predict a real system's drift.

</details>

### Q3 · Coding: implement and test the keep rules

**Question.** Add tests for the pinned-beats-key rule, the copy-not-alias rule, and order preservation.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The trick to testing "this event must survive" is to construct a history where the event would be dropped under every other rule: a pinned event sharing a key with a newer unpinned event. If it survives, pinning beat keying. The copy test uses identity, not equality: `is not` proves the output is a new object, while `==` would pass for an alias too. The order test compares the kept sequence against the input subsequence.

```python
def test_pinned_beats_key():
    events = [{'pinned': True, 'key': 'k', 'v': 1},
              {'key': 'k', 'v': 2}]
    assert compact(events) == events

def test_output_is_copies():
    events = [{'pinned': True, 'key': 'policy'},
              {'key': 'x', 'v': 1},
              {'key': 'x', 'v': 2},
              {'note': 'raw'}]
    out = compact(events)
    assert out[0] is not events[0]
    assert out == [events[0], events[2], events[3]]

def test_order_preserved():
    events = [{'key': 'a', 'v': 1}, {'key': 'b', 'v': 1},
              {'key': 'a', 'v': 2}, {'key': 'c', 'v': 1}]
    assert compact(events) == [events[1], events[2], events[3]]
```

Trace the first test: the pinned event has key `'k'` and an older value, and a newer unpinned event shares the key. Under a key-only rule the pinned event would be dropped. It survives, so pinning beat keying. The second test's `is not` is the load-bearing assertion: without it, an implementation returning aliases would pass. The third test pins the exact kept subsequence, including the fact that the surviving `'a'` event is the newer one in its original relative position.

**What this teaches.** Test the rule, not just the happy path. Each branch of the compactor — pinned, unkeyed, latest-per-key, dropped — deserves a test that fails if that branch is removed. The identity test is the standard technique for proving that an output is a copy rather than an alias.

</details>

### Q4 · Intermediate: evaluate three strategies at one budget

**Question.** Compare FIFO, free summaries, and structured state plus summaries at matched token budgets, and decide which one is safe for a history with constraints.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference design.** Build long histories containing negations ("do not use the old address"), corrections ("the budget is 500 dollars, not 5,000 dollars"), pending actions ("the refund is not yet issued"), and irrelevant turns. Fix a token budget $B$ and compact each history with all three strategies at that budget. Score each result against an oracle that knows the true constraints: constraint retention (fraction of planted constraints still present and correct), stale facts (superseded values still presented as current), and evidence ID preservation (fraction of conclusions traceable to an original event ID).

Apply several rounds of compaction to the same histories and measure drift: retention after round $r$ for $r = 1, 2, 3$.

The expected shape of the result is that structured state retains 100% of planted constraints at every round, because pinned fields survive by construction; FIFO retention falls as the planted constraints age out of the window; and free-summary retention is the least predictable, because it depends on the summarizer's judgement rather than a rule.

Reject any strategy whose mandatory state alone exceeds the budget: if the pinned events and unkeyed observations already cost more than $B$ tokens, the task is infeasible as stated, and the correct response is explicit failure or retrieval, not silent dropping.

**Limits.** A generated history establishes mechanism behavior, not production safety. Real histories have ambiguous corrections, constraints stated implicitly, and summaries written by models whose behavior drifts with version changes. Production requires evaluation against real user corrections and a stated policy for what may be summarized — none of which a generated history can provide. State these limits in the report, alongside the results.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that a compaction policy actually preserves what later decisions need?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze a task suite of long-horizon tasks, each with a known correct outcome and a set of planted constraints: an approval requirement, a negated instruction, a corrected value, a pending effect. Run each task twice: once with the full history, once with the history compacted by the policy under test.

Record, for each task, whether the outcome matches the full-history outcome, which planted constraints survived compaction, and which decisions changed. The policy passes only if no decision changes and every planted constraint survives — a single changed decision is a failure, not a statistic to average away.

For stochastic summarizers, use paired runs with fixed seeds and record model versions, so that the comparison measures the policy rather than the luck of a particular sample. Report constraint retention, decision-change rate, evidence preservation, and drift across rounds. Prefer the conservative rule — drop only superseded keyed events — when it fits the budget. Enable summarization only for narrative, only with measurements proving the constraints survive, and only with the durable log retained for recovery.

**Limits.** A frozen suite establishes mechanism behavior, not live-model quality. A policy that is perfect on generated histories can still fail on real conversations with implicit constraints and ambiguous corrections. Production requires online evaluation against service-level objectives and a recovery path — fetch the original log — when the compacted history cannot answer a question. State these limits in the report, alongside the results.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

Compaction is necessary because histories grow and budgets do not, but it is lossy by definition, and the loss falls hardest on exactly the sentences that govern action: negations, corrections, and one-time constraints. The rule in this chapter keeps every pinned event, every unkeyed event, and only the latest event per key, in original order — measured, 19 events become 6, and 4 events become 3.

The kept count is $|\text{kept}| = P + U + D$, where $P$ is the pinned count, $U$ is the unkeyed count, and $D$ is the distinct-key count, and compaction suffices only when $\rho \cdot T \leq B$, where $\rho$ is the compression ratio, $T$ is the history's token cost, and $B$ is the budget.

A constraint summarized freely survives $r$ rounds with probability $S(r) = q^r$, where $q$ is the per-round survival probability — but a pinned constraint has $q = 1$, so the compounding disappears entirely. A summary is not a ledger: keep the durable event log, treat every compaction as a derived view, and when the compacted history cannot answer whether approval is required, recover or fail explicitly, never guess optimistically.

**Self-check.** Can you compute the kept count and the compression ratio for a history by hand? Can you explain why a fluent summary that drops "never submit without approval" is a failure, not a success? Can you write a test that proves a pinned event survives a newer event with the same key?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 26-compaction --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into repeated-compaction drift and a layered experiment comparing FIFO, free summaries, and structured state at matched budgets. Lesson 27 turns from shrinking histories to surviving crashes — how to record progress durably so a long task can resume instead of restarting.
