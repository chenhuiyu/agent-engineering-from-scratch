# Approval binding: one yes, for one action, once, before expiry

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** L4 · **Suggested time:** 60–120 min with the exercises · **Prerequisites:** Lessons 16 and 28, especially security boundaries (Lesson 16) and the transactional outbox (Lesson 28)

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have a checker that accepts exactly one action, once, before expiry, and a concrete sense of what a stolen or replayed approval can and cannot do. Second pass: Sections 5–9, then build the extension from the deep dive and change one binding at a time.

The mathematics in Sections 6 and 8 is the reason the engineering in Sections 4 and 5 exists. Read them in that order and the nonce set will feel earned rather than imposed.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A yes that meant something else](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the checker](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: how do you know the approval is the one the human saw?](#chapter-section-6)
- [7. From code to a state machine](#chapter-section-7)
- [8. The mathematics of guessing and waiting](#chapter-section-8)
- [9. The cost of remembering every approval](#chapter-section-9)
- [10. Approval, permission, authentication, audit](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A yes that meant something else

Approval expires at 10:00 and works once. Compare a replay at 09:59 with holding the original approval unused until exactly 10:00.

![Three-panel example: First use before expiry — 09:59 → accepted — Assume actor and arguments match / Repeat before expiry — 09:59 → rejected — The nonce was already consumed / Alternate timeline — 10:00 first use → rejected — At the deadline, it is already expired](../../docs/diagrams/textbook/29-mobile-example.svg)
**Figure 29.1.** At the deadline, it is already expired.

Imagine you run a small online shop. A customer asks your agent to change the delivery address of order A to 12 Orchard Road. The new address is a real change to a real order, so the agent asks a human for approval. The human reads the request, checks it, and says yes. The agent changes the address of order A to 12 Orchard Road. Everyone is happy.

Now imagine the same yes, reused. The agent — or a compromised prompt, or a bug in the code — takes the approval for order A and applies it to order B instead. Or keeps the order but changes the address to a different one. Or waits until next week, after the customer changed her mind, and executes it then. Or executes it twice. In every case, the human said yes once, to one thing, and something else happened. The approval was real. The binding was missing.

That is the failure this chapter is about. An approval is not a boolean. A boolean says "someone said yes." A binding says who said yes, to which actor, for which action, with which arguments, until when, and how many times. Without the binding, the yes is a blank check, and a blank check is the most dangerous object in an agent system, because it looks like authorization while authorizing nothing in particular.

> **Key idea.** An approval is a scoped grant, not a general permission. Bind it to the actor, the action, the canonical arguments, an expiry, and a single-use nonce — and enforce the binding outside the model, in code that cannot be talked out of it. If you remember one sentence from this chapter, remember that one.

That is the whole idea. The rest of this chapter is the engineering that makes it hold: how the check is written, how a replay is caught, how the expiry boundary works, and where the guarantees stop.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any protocol, any token format, or any code, there are five words. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and every later section will feel mysterious.

### approval

An approval is a recorded decision by an authorized human to permit one specific action. It is data — a record with fields — not a feeling, not a chat message, and not a property of the model.

### binding

A binding is the set of fields that fix what an approval authorizes: the actor, the action, the arguments, the expiry, and the nonce. Change any one of them and the approval no longer applies.

### nonce

A nonce is a unique value used once. Here it is a string that identifies one approval, and it is consumed — recorded as used — the first time the approval is accepted, so that a second presentation of the same approval is rejected.

### expiry

An expiry is a trusted timestamp after which an approval is void. The check is strict: the approval is valid only while `now < expires`, and at `now == expires` it is already dead.

### replay

A replay is the presentation of a previously accepted approval a second time, in the hope that it will be accepted again. A replay is not a copy of the approval; it is the same approval, used twice.

Notice what is missing from these definitions. There is no mention of a particular authentication system, a particular token format, or a particular user interface. That is deliberate. Approval binding is a checking idea, not a product idea. You can understand all of it with a dictionary, a set, and a Python function, no server, no cryptography, no account. That is exactly what this chapter does.

One more distinction, because it prevents a common confusion later: the approval record is trusted data, and the check runs on the server side. This lab assumes the record itself is authentic — that the human really approved it — and asks only whether the presented action matches it. Establishing that the record is authentic, through signatures or trusted storage, is a separate concern, and Section 6 says exactly where it belongs.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us watch a single approval go through the whole path. A human approves actor `a` changing order `1`, with nonce `n` and expiry `10`. The current time is `1`. Five presentations are attempted, in order, and here is the whole run, measured by running the reference code:

![Five tickets checked by a bouncer at a velvet rope](../../docs/diagrams/textbook/29-bouncer.svg)
**Figure 29.2.** Five tickets at the rope: only the exact match walks in. Each of the other four is wrong in exactly one detail — name, order, date, already used — and a failed check never consumes the nonce.

Walk through it slowly, because every later section refers back to this trace.

The first presentation is for actor `b` instead of `a`. The record says `a`, the presentation says `b`, and the checker returns `False`. The nonce is not consumed: the `used` set is still empty. A failed check must never consume the nonce, because consuming it would destroy a valid approval that has not been used yet.

The second presentation is for the right actor and the right action, but the wrong arguments: `{'id': 2}` instead of `{'id': 1}`. The checker returns `False`, and the `used` set is still empty. Arguments are part of the binding. An approval for order 1 is not an approval for order 2, even when everything else matches.

The third presentation is exactly right — actor `a`, action `change`, arguments `{'id': 1}` — but the time is `10`, which is exactly the expiry. The checker returns `False`, and the `used` set is still empty. The boundary is strict: valid while `now < expires`, dead at `now == expires`. A human who approved something "for the next ten seconds" did not approve it at the tenth second.

The fourth presentation is exactly right and in time: actor `a`, action `change`, arguments `{'id': 1}`, at time `1`. The checker returns `True`, and the nonce `n` is added to the `used` set. This is the only presentation that executes the action. One approval, one acceptance.

The fifth presentation repeats the fourth one exactly — same actor, same action, same arguments, same time. The checker returns `False`, because the nonce `n` is already in the `used` set. The replay is caught, and the action does not execute a second time.

| Presentation | Actor | Arguments | Time | Result | Nonce consumed |
|---|---|---|---|---|---|
| 1 | `b` | `{'id': 1}` | 1 | `False` | No |
| 2 | `a` | `{'id': 2}` | 1 | `False` | No |
| 3 | `a` | `{'id': 1}` | 10 | `False` | No |
| 4 | `a` | `{'id': 1}` | 1 | `True` | Yes |
| 5 | `a` | `{'id': 1}` | 1 | `False` | Already used |

Three things in this table deserve attention.

First, **a failed check never consumes the nonce**. Presentations 1, 2, and 3 all returned `False` and all left the `used` set empty. That ordering matters: the nonce is added only after every check has passed, on the single path that returns `True`. If a failed check consumed the nonce, an attacker could destroy a valid approval simply by presenting it wrong once — a denial-of-service attack that costs the attacker nothing and the victim her approval.

Second, **the expiry check uses the presented time, not the time the approval was created**. The record carries `expires = 10`, and the checker compares the caller-supplied `now` against it. That means the checker trusts `now`, and Section 5 returns to what that trust costs. In the lab, `now` is a number passed in by the caller; in production it must come from a trusted clock, not from the model, not from the client, and not from the approval itself.

Third, notice what does not happen. The checker never asks the model whether the approval is valid. It never reads the human's chat message, never parses a sentence like "yes, go ahead," and never trusts a flag on the action. **Acceptance is decided from the record's fields, by exact comparison, in code.** The model can propose the action, and the human can approve it, but only the checker can accept it. That separation is what makes the binding enforceable rather than decorative.

Now consider the unhappy version of the same run. Suppose the fourth presentation arrives at time `9.999` instead of `1`. Measured: the checker returns `True`, because `9.999 < 10`. One millisecond before expiry is still valid, and one millisecond after is not. There is no grace period, no rounding, no "close enough." A boundary that bends is not a boundary.

<a name="chapter-section-4"></a>

## 4. Building the checker

Here is the complete checker. It is nine lines long, and you should read every one of them, because there is nothing else hiding behind it — no framework, no hidden state, no magic.

```python
import math
def accept(record,actor,action,args,now,used):
    if not isinstance(record,dict) or not actor or not action or not isinstance(args,dict): return False
    nonce=record.get('nonce'); expires=record.get('expires')
    if not isinstance(nonce,str) or not nonce or nonce in used or not isinstance(expires,(int,float)) or not math.isfinite(expires) or not math.isfinite(now) or now>=expires: return False
    if (record.get('actor'),record.get('action'),record.get('args'))!=(actor,action,args): return False
    used.add(nonce); return True
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

The first check guards the inputs: `if not isinstance(record,dict) or not actor or not action or not isinstance(args,dict): return False`. A record that is not a dictionary — `None`, a string, a list — is rejected immediately. An empty actor or an empty action is rejected. Arguments that are not a dictionary are rejected. Each of these is a shape check, and the shape is checked before anything else happens, because a checker that crashes on a malformed record is a checker that can be bypassed by crashing it.

The second line extracts the two fields that decide validity: `nonce=record.get('nonce'); expires=record.get('expires')`. Note the use of `.get`: a missing field yields `None` rather than an exception, and `None` fails the checks that follow. A record without a nonce is not an approval with a wildcard nonce; it is an invalid record.

The third line is the validity gate, and it packs six conditions into one `if`. Read them slowly, because each one closes a different hole. `not isinstance(nonce,str) or not nonce` rejects a nonce that is not a non-empty string: a missing nonce, an empty string, a number. `nonce in used` rejects a replay — the nonce was already consumed. `not isinstance(expires,(int,float))` rejects an expiry that is not a number. `not math.isfinite(expires)` rejects infinity and NaN: an expiry of infinity would never expire, and an expiry of NaN would make every comparison false in confusing ways. `not math.isfinite(now)` rejects a non-finite presented time for the same reason. `now>=expires` rejects the expired case, including the exact boundary. **All six conditions return `False` without consuming the nonce.** The gate is pure: it decides, and it changes nothing.

The fourth line is the binding check: `if (record.get('actor'),record.get('action'),record.get('args'))!=(actor,action,args): return False`. The record's actor, action, and arguments must equal the presented ones exactly, as a tuple. Tuple comparison in Python compares element by element, and dictionary comparison ignores key order — measured: presenting `{'x': 2, 'id': 1}` against a record holding `{'id': 1, 'x': 2}` returns `True`.

That is correct for this lab, because the two dictionaries mean the same arguments. But note what it does not do: it does not canonicalize `1.00` to `1`, or a string `"1"` to the number `1`. Those are different values, and the checker rejects them. Section 6 returns to canonicalization, because the boundary between "same meaning" and "different value" is where real systems get hurt.

Only after both checks pass does the function change anything: `used.add(nonce); return True`. The nonce is added to the `used` set, and the function returns `True`. The order is the contract: consume on the single path that accepts, and on no other path. This is the exact-match-then-consume pattern, and it is the whole safety story in two statements.

### Trying it with the lab trace

The test file [test_lab.py](test_lab.py) encodes the contract as five assertions. Trace them by hand before you run them:

```python
r={'actor':'a','action':'change','args':{'id':1},'nonce':'n','expires':10}; used=set()
assert not accept(r,'b','change',{'id':1},1,used)
assert not accept(r,'a','change',{'id':2},1,used)
assert not accept(r,'a','change',{'id':1},10,used)
assert accept(r,'a','change',{'id':1},1,used)
assert not accept(r,'a','change',{'id':1},1,used)
```

The first assertion is the wrong actor. The second is the wrong arguments. The third is the exact expiry boundary. The fourth is the single valid acceptance, which consumes the nonce. The fifth is the replay of the fourth, rejected because the nonce is used. Run them with `python scripts/check.py 29-approval`.

The edge cases are worth measuring too, because they show what the gate actually does. Measured by running the reference: `expires` of infinity returns `False`; `expires` of NaN returns `False`; a `now` of NaN returns `False`; an empty nonce returns `False`; a record of `None` returns `False`; arguments given as a list instead of a dictionary return `False`.

Each of these is a shape the checker refuses to reason about, and refusing is the correct response — a checker that guesses what a malformed approval meant is a checker that approves things nobody authorized.

Two measured edges deserve a second look, because they reveal assumptions rather than bugs. A `now` of `-5` returns `True` against an expiry of `10`, because `-5 < 10`. The lab trusts the caller-supplied time, and a negative time is simply early, not invalid. And an `expires` of `True` — a boolean, which Python treats as the integer `1` — returns `True` at `now = 0`, because `True` passes the `isinstance(expires, (int, float))` check and `0 < True` is `0 < 1`.

Both are consequences of trusting the inputs, and both are reasons the production version must validate its record at creation time, not only at check time. The lab is honest about what it does not do.

### What this code is not

This is not authentication. Nothing here proves who the human is, or that the record was really approved by them. This is not a durable authorization store: the `used` set lives in memory, and a restart forgets every consumed nonce. And this is not concurrency-safe: two simultaneous presentations of the same nonce can both pass the `nonce in used` check before either one adds it, and both would return `True`.

That spareness is the point. When you later use a real approval system, it will do many things at once: authenticate the approver, sign the record, store consumed nonces in a database with a uniqueness constraint, and handle concurrent redemption atomically. Each of those features will be easier to understand because you have already seen the nine lines underneath. Systems add guarantees. They do not change the check: exact match, in time, unused — then consume.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A checker that only works when everything goes right is a demo. The interesting part of the design is the failure exits, because an approval system meets far more replays and substitutions in production than clean approvals. There are six failure points, and each one has a different honest response.

**Replay.** The same approval is presented a second time. The nonce is already in the `used` set, so the checker returns `False`. This is the normal case, not an error: the system is designed to see replays, and the nonce set is designed to absorb them. The cost is one rejected presentation, not one double execution.

**Substitution.** The actor, the action, or the arguments differ from the record. The binding check returns `False`, and the nonce is not consumed. The failed substitution must never consume the nonce, because consuming it would let an attacker destroy a valid approval by presenting it wrong once. The `used` set is written on exactly one path, and substitution is not that path.

**Expiry boundary.** The presentation arrives at `now == expires`, or later. The gate returns `False`. The boundary is strict, with no grace period. A grace period would be a second, undocumented expiry, and every caller would eventually learn to rely on it — at which point the documented expiry would be a lie.

**Non-finite times.** The expiry is infinity, or NaN, or the presented time is NaN. The gate returns `False`. An infinite expiry is an approval that never dies, which is a blank check with no deadline. A NaN expiry makes every comparison false, which is worse than a wrong answer, because it is an answer that depends on the order of the checks. Refusing non-finite values is the only honest response.

**Malformed record.** The record is not a dictionary, the nonce is empty, or the arguments are not a dictionary. The checker returns `False`. A checker that crashes on a malformed record can be bypassed by crashing it — or, more prosaically, it takes down the whole request path for a typo. Returning `False` keeps the failure local and the denial explicit.

**Time-of-check to time-of-use.** This is the failure the lab does not fix, and it is the most important one to name. The checker tests `nonce in used` and then adds the nonce, as two separate steps. Two presentations of the same nonce, arriving at the same moment, can both pass the test before either one adds it — and both return `True`.

The action executes twice. The fix is atomic consumption: a database transaction with a uniqueness constraint on the nonce, so that exactly one of the two presentations wins. **Test this by running two threads against a copy of the code, and watch both return `True`.** Then fix it with a unique constraint and watch one of them fail.

> **Common mistake.** Treating the model's words as the approval. A model that says "the user approved this" is reporting a claim, not presenting a record. The checker accepts a record with fields — actor, action, arguments, expiry, nonce — and nothing else. If the approval lives only in chat text, there is nothing to check, and the correct response is to ask for a real approval, not to parse the sentence harder. Text about approval is not approval.

One more detail deserves a second look: the checker trusts `now`. The lab passes the time in as a number, and nothing in the code verifies where it came from. In production, `now` must come from a trusted clock — the server's clock, not the client's, not the model's, and not a timestamp inside the approval record itself, which the presenter controls. A presenter who controls the clock can make any expiry look unexpired. The trust boundary is the clock, and it belongs on the server side of the check.

<a name="chapter-section-6"></a>

## 6. The hard question: how do you know the approval is the one the human saw?

So far the checker has compared the presented action against the record, field by field, and that comparison is exact. Now ask the harder question: exact in what sense? Two presentations can differ in representation while meaning the same thing — or mean the same thing while differing in a way that matters. The boundary between those two cases is canonicalization, and it is where real approval systems get hurt.

Write the acceptance condition as one formula. Let $M$ be the match predicate — the record's actor, action, and arguments equal the presented ones — let $T$ be the time predicate, $now < expires$, and let $U$ be the unused predicate, $nonce \notin used$. Here $M$ is the binding match, $T$ is the time check, and $U$ is the freshness check. Then acceptance is the conjunction of all three:

$$\text{accept} \iff M \land T \land U$$

where $\land$ reads as "and" and $\iff$ reads as "if and only if". The formula says what the code says, but it says it in a form you can reason about: acceptance requires all three predicates, and each predicate can be studied, tested, and broken independently. A failure in any one of them is a denial, and a denial never consumes the nonce — the formula has no side effects, and the code's only side effect lives on the acceptance path.

Now the representation question. Python dictionary comparison ignores key order: `{'id': 1, 'x': 2}` equals `{'x': 2, 'id': 1}`, and the checker accepts both. That is correct, because key order carries no meaning in a dictionary. But consider a JSON representation: `{"amount": 1.00}` and `{"amount": 1}`. As JSON text they differ.

As numbers they may or may not be equal — in Python, `1.00 == 1` is `True`, but in a system with typed money, 1.00 dollars and 1 cent are different amounts, and a checker that canonicalizes one to the other has just approved a hundredfold change. The deep dive's counterexample is exactly this: an approval for 100 cents cannot approve 100 dollars, and sorting JSON keys preserves object semantics while converting `1.00` to `1` can change a contract.

![Two slips reading 100 cents and 100 dollars with a red X between them](../../docs/diagrams/textbook/29-cents-dollars.svg)
**Figure 29.3.** 100 cents is not 100 dollars. Canonicalization must only merge representations the contract documents as equivalent; the unit is part of the amount, and normalizing it away approves a hundredfold change.

The rule is: canonicalize only documented equivalent representations. Key order in a dictionary is documented as irrelevant, so ignoring it is safe. Number formatting is not documented as irrelevant unless the contract says so, so normalizing it is unsafe. When in doubt, do not canonicalize — reject, and ask for a new approval. A rejected approval costs a human a few seconds. A wrongly canonicalized approval costs whatever the action costs.

There is a second question hiding inside the first: how do you know the record is authentic? The lab assumes the record is trusted data, and the checker only verifies that the presentation matches it. But a record is just a dictionary, and anyone who can write a dictionary can forge one.

Authenticity needs a separate mechanism: a signature over the canonical record, verified against the approver's key, or storage in a trusted server-side table that the presenter cannot write to. A hash provides binding, not authentication — it proves the record has not changed since it was hashed, but it does not prove who created it. **A checker without authentication verifies the shape of the approval, not its source.** Both are needed, and they are different mechanisms.

> **Key idea.** Acceptance is a conjunction: match, in time, unused. Each conjunct is independently testable, independently breakable, and independently fixable — and canonicalization decides what "match" means, so it deserves the same care as the check itself.

<a name="chapter-section-7"></a>

## 7. From code to a state machine

Up to now we have talked about the checker as code. It is useful to step back and describe it as a state machine, because the state machine makes the design's promises explicit — and explicit promises can be tested.

The approval has four states: REQUESTED, APPROVED, CONSUMED, and EXPIRED. REQUESTED means the agent asked and the human has not decided. APPROVED means the record exists and the nonce is unused. CONSUMED means the nonce is in the `used` set. EXPIRED means the current time has passed the expiry, whether or not the nonce was ever used. A denial is not a state; it is a transition that does not happen — the request stays APPROVED, and the nonce stays unused.

| Event | Transition | Invariant |
|---|---|---|
| Human approves | REQUESTED → APPROVED | Record binds actor, action, args, expiry, nonce |
| Exact match, in time, unused | APPROVED → CONSUMED | Consume nonce only on acceptance |
| Wrong actor, action, or args | APPROVED → APPROVED | Deny; do not consume the nonce |
| Replay of consumed nonce | CONSUMED → CONSUMED | Deny; execute nothing twice |
| Time passes expiry | APPROVED → EXPIRED | Deny after expiry; no grace period |
| Malformed record or non-finite time | — → — | Deny; crash nothing; consume nothing |
| Two simultaneous presentations | APPROVED → CONSUMED (once) | Atomic consume; exactly one wins |

Read the invariant column as a list of promises. Each one is a property you can write a test for. "Consume nonce only on acceptance" is a test: present a wrong actor, then present the right one, and check that the right one still succeeds — the lab's first assertion followed by its fourth does exactly this. "Deny; execute nothing twice" is a test: present the approval twice and check that the second returns `False` — the lab's fifth assertion. "Atomic consume; exactly one wins" is a test, but not one the lab can pass: it needs a database with a uniqueness constraint, and the lab's in-memory set cannot provide it. That gap is the point of the extension in the deep dive.

A policy $\pi$ is not needed here, because nothing in this chapter proposes actions probabilistically. The human decides, the record binds, and the checker enforces. That determinism is a feature. The approval pattern moves the uncertainty out of the decision — there is no model choosing what is authorized — and into the human's judgment, where it belongs, while the enforcement stays mechanical and checkable.

Production needs a few more states than this chapter's checker. An approval can be REVOKED by the human before it is used, and the checker must deny a revoked approval even if it is otherwise valid. An approval can be WAITING on a second approver, for actions that need two humans.

And a consumed approval needs a RECEIPT state: the execution either succeeded, in which case the receipt is the proof, or failed ambiguously, in which case reconciliation — not a blind retry — decides what happened. Section 5's time-of-check failure is the reason the receipt matters: without it, a retried execution after an ambiguous failure is a second execution wearing a retry's clothes.

> **Common mistake.** Treating a final answer as evidence about the world. Producing the text "the address is changed" does not change the address. The text is a claim; the approval record and the execution receipt are the facts. If a user asked for a change, verify the final state and the authorization trace independently of whatever the model said. This is the same mistake as Lesson 06's silent danger, stated at the level of the whole system: text about actions is not actions.

<a name="chapter-section-8"></a>

## 8. The mathematics of guessing and waiting

Everything so far has been about one approval and one replay. Now step back and ask two quantitative questions: how hard is it to guess a nonce, and how long is an approval actually alive? The answers are a piece of arithmetic that explains why nonces are random and expiries are short.

Start with guessing. Suppose the nonce is a random 128-bit value, so there are $2^{128}$ possible nonces. Here $2^{128}$ is the size of the nonce space, roughly $3.4 \times 10^{38}$ values. An attacker guesses nonces one at a time, and each guess has probability $\frac{1}{2^{128}}$ of being right. The expected number of guesses to find a given nonce is $2^{127}$, half the space, and the probability of success after $G$ guesses is $\frac{G}{2^{128}}$, where $G$ is the number of guesses.

Work it out for numbers you can feel. Take an attacker who can try $10^9$ guesses per second — a billion a second, far faster than any approval endpoint would allow. The expected time to guess one specific 128-bit nonce is $\frac{2^{128}}{10^9}$ seconds, which is $\frac{3.4 \times 10^{38}}{10^9} = 3.4 \times 10^{29}$ seconds.

A year has about $3.15 \times 10^7$ seconds, so that is $\frac{3.4 \times 10^{29}}{3.15 \times 10^7} \approx 1.1 \times 10^{22}$ years — about ten billion trillion years. The universe is about $1.4 \times 10^{10}$ years old, so the attacker would need roughly a trillion universe lifetimes. That is why a random 128-bit nonce is not guessed: the space is too large, and the arithmetic is the proof.

Now the other side of the same coin. The nonce space is large only if the nonce is random. A nonce built from a timestamp, a counter, or a short random string has a far smaller space, and the same division gives a far smaller time. A 32-bit nonce has $2^{32} \approx 4.3 \times 10^9$ values, and at $10^9$ guesses per second it falls in about $4.3$ seconds.

The lesson is not "nonces are safe"; it is "random nonces of sufficient length are safe," and the length is doing the work.

![A huge jar labeled 2^128 with one amber grain, and a tiny thimble labeled 2^32](../../docs/diagrams/textbook/29-jar-scale.svg)
**Figure 29.4.** One amber grain in a jar of $2^{128}$ takes about $1.1 \times 10^{22}$ years — ten billion trillion years — to find blindfolded at a billion guesses a second; the same grain in a $2^{32}$ thimble takes about four seconds. Randomness and length do the work.

Next, the lifetime of an approval. Let $W$ be the validity window, $W = expires - issued$, where $issued$ is the time the approval was created and $expires$ is its expiry. Here $W$ is the window length in seconds. An approval with $issued = 0$ and $expires = 10$ has $W = 10 - 0 = 10$ seconds of life.

The window is the attack surface in time: a stolen approval is useful only inside it, and a replay is possible only inside it. Shortening $W$ shrinks the surface linearly — halving the window halves the time an attacker has — while the human cost grows only slowly, because a human who approves promptly does not notice a window of ten seconds versus ten minutes.

That asymmetry is why short expiries are cheap security: the defender pays little, and the attacker loses much.

Now the assumptions, because they matter as much as the formulas. The guessing arithmetic assumed the nonce is uniformly random, the attacker guesses blindly, and the endpoint allows a billion guesses a second with no rate limiting. Real endpoints rate-limit, which makes guessing even harder, and real nonces are sometimes not random, which makes it far easier.

So $1.1 \times 10^{22}$ years is a bound for a well-built system, not a prediction for a careless one. Its value is what it motivates: generate nonces from a cryptographic random source, never from a timestamp or a counter, and rate-limit the endpoint anyway, because defense in depth beats a single large number.

<a name="chapter-section-9"></a>

## 9. The cost of remembering every approval

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what the checker remembers, and what remembering costs.

Look again at the code. Every accepted approval adds one nonce to the `used` set, and nothing ever removes one. After $A$ accepted approvals, the set holds $A$ entries, where $A$ is the total number of approvals ever accepted. The storage is linear in $A$, which sounds harmless — until you multiply it out.

A rough back-of-envelope estimate, not a measurement: a nonce string of a few dozen characters is a few dozen bytes, plus set overhead. At one million accepted approvals, that is tens of megabytes — trivial. At one hundred million, it is a few gigabytes — noticeable, but still manageable. The growth is linear, so it never explodes; it just never stops. The question is not whether the set fits today, but whether it fits in a year, and what you will do when it does not.

The usual answer is the same as the outbox's: a retention window. A nonce need only be remembered until its approval's expiry has passed, because after expiry the time check denies the replay anyway. So the set needs to hold only the nonces of approvals accepted within the last $W$ seconds, where $W$ is the longest validity window in the system.

If the longest window is ten minutes, the set holds ten minutes of accepted nonces, and everything older can be forgotten safely. **The retention window follows from the expiry, and the expiry is doing double duty: it bounds both the attack surface and the storage.**

There is a second cost, subtler than storage: the replay check itself. `nonce in used` is a set lookup, fast even for large sets. But if the `used` set lives in memory, a restart forgets it — and every nonce consumed before the restart becomes reusable. That is not a performance problem; it is a correctness problem, and it is the reason production stores consumed nonces in a database, with a uniqueness constraint doing the atomic consume from Section 5. The in-memory set is a teaching device. The database constraint is the mechanism.

The same lesson from Lesson 06 appears here in a gentler form. The history retained is linear in $A$, and the work per check is constant — one set lookup, one comparison, one insert — as long as the set exists. The checker scales because each presentation touches only its own nonce. That is the property to preserve when you extend it: never let a check scan the whole approval history.

<a name="chapter-section-10"></a>

## 10. Approval, permission, authentication, audit

Four mechanisms guard nearby things, and choosing between them is the first architectural decision in any system that lets an agent act. Each one is the right tool for a different question, and each one is wrong for the others.

An **approval** answers "may this specific action happen, once, now?" It binds one actor, one action, one set of arguments, one expiry, and one nonce. It is the right tool when a human must authorize a particular effect. Its weakness is the one from Section 5: it says nothing about who the human is, and it must be enforced atomically to survive concurrency.

A **permission** answers "may this actor do this kind of thing, in general?" It is a standing grant — a role, a scope, a policy — that covers many actions over a long time. It is the right tool when the same actor legitimately repeats the same kind of action. Its weakness is breadth: a permission that covers too much is a blank check, and the approval exists precisely to narrow it for the sensitive cases.

An **authentication** answers "who is making this request?" It establishes identity — a signature, a login, a trusted token — and it says nothing about what the identified party may do. It is the right tool when the question is identity. Its weakness is that identity is not authorization: an authenticated attacker is still an attacker, and an authenticated model is still a model.

An **audit log** answers "what happened, and who authorized it?" It records decisions and executions after the fact, so that a disputed action can be reconstructed. It is the right tool when the question is accountability. Its weakness is timing: a log cannot prevent an action, only record it. Prevention belongs to the checker; the log belongs to the review.

These four compose. Authentication establishes who is asking, permission narrows what they may ask for, approval authorizes the specific effect, and the audit log records all three decisions. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Authenticate the actor, scope the permission, approve the specific action, and log all three. Never let one mechanism do another's job: a permission is not an approval, an approval is not an authentication, and a log is not a lock.

The common failure is the reverse: using a standing permission where a specific approval was needed, and discovering after the fact that the agent did something similar to — but not the same as — what the human had in mind. Each additional mechanism adds cost, latency, and failure surfaces.

A routine read does not need a human approval. If you find yourself asking a human to approve every action, stop and ask whether a permission would do — and if you find yourself granting a permission for a money movement, stop and ask whether an approval should gate it.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real money.

> **Misunderstanding 1 — "An approval is a yes."** No. An approval is a yes bound to one actor, one action, one set of arguments, one expiry, and one nonce. A bare yes authorizes nothing in particular, and a system that treats it as authorization has built a blank check with a friendly name.

> **Misunderstanding 2 — "A failed check consumes the approval."** No. A failed check consumes nothing. The nonce is added only on the acceptance path. A system that burns an approval on a wrong presentation hands every attacker a free denial-of-service: present it wrong once, and the real approval is gone.

> **Misunderstanding 3 — "Expiry is approximate."** No. Expiry is strict: valid while `now < expires`, dead at `now == expires`. A grace period is a second, undocumented expiry, and every caller will eventually rely on it. Measure it yourself: `accept` at `now = 9.999` returns `True`, and at `now = 10` returns `False`, against an expiry of `10`.

> **Misunderstanding 4 — "The model's report of approval is approval."** No. A model saying "the user approved this" is a claim, not a record. The checker accepts a record with fields, and nothing else. If the approval lives only in chat text, there is nothing to check — ask for a real approval instead of parsing the sentence harder.

> **Misunderstanding 5 — "A hash makes an approval authentic."** No. A hash proves the record has not changed since it was hashed. It does not prove who created it. Authenticity needs a signature or trusted storage; binding needs a hash or an exact comparison. They are different mechanisms, and one does not substitute for the other.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of tracing a check by hand before trusting it.

### Q1 · Beginner: trace five presentations

**Question.** A record approves actor `a`, action `change`, arguments `{'id': 1}`, nonce `n`, expiry `10`. Trace five presentations in order: wrong actor at time 1, wrong arguments at time 1, exact match at time 10, exact match at time 1, exact match at time 1 again. What does each return, and what is in the `used` set at the end?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Presentation 1: the actor is `b`, the record says `a`, so the binding check fails and the result is `False`; the `used` set stays empty. Presentation 2: the arguments are `{'id': 2}`, the record says `{'id': 1}`, so the binding check fails and the result is `False`; the set stays empty.

Presentation 3: everything matches, but the time is `10` and the expiry is `10`, so `now >= expires` and the gate returns `False`; the set stays empty. Presentation 4: everything matches and `1 < 10`, so the checker returns `True` and adds `n` to the set. Presentation 5: everything matches, but `n` is already in the set, so the replay check returns `False`.

**Answer.** `False`, `False`, `False`, `True`, `False`; the `used` set ends as `{'n'}`.

**What this teaches.** A failed check never consumes the nonce, and the order of the five presentations matters: if presentation 4 had come before presentation 3, the expiry case would have been a replay instead of an expiry denial, and the lesson of the boundary would be hidden. Trace order is part of the test design.

</details>

### Q2 · Calculation: guessing a nonce

**Question.** A nonce is a random 128-bit value. An attacker can try $10^9$ guesses per second. How long, in years, is the expected time to guess one specific nonce? What if the nonce were only 32 bits?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** There are $2^{128} \approx 3.4 \times 10^{38}$ possible nonces, so the expected time is $\frac{2^{128}}{10^9} = 3.4 \times 10^{29}$ seconds. A year has about $3.15 \times 10^7$ seconds, so that is $\frac{3.4 \times 10^{29}}{3.15 \times 10^7} \approx 1.1 \times 10^{22}$ years. For a 32-bit nonce there are $2^{32} \approx 4.3 \times 10^9$ values, and at $10^9$ guesses per second the expected time is $\frac{4.3 \times 10^9}{10^9} \approx 4.3$ seconds.

**Answer.** About $1.1 \times 10^{22}$ years for 128 bits; about 4.3 seconds for 32 bits.

**What this teaches.** Do not apply the 128-bit number directly to production, for the reasons in Section 8: it assumes uniform randomness and blind guessing, and a nonce built from a timestamp or a counter has a far smaller space. The length is doing the work, and the generation method decides whether the length is real.

</details>

### Q3 · Coding: implement and test the failure exits

**Question.** Add tests for the expiry boundary, a non-finite expiry, and a nonce that must survive a failed presentation.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The trick to testing "a failed check must not consume" is to present a wrong action first and then the right one, and assert that the right one still succeeds. The lab's own assertions already do this for the wrong actor; extend the pattern to the expiry boundary and to non-finite values, measured against the reference:

```python
import math
from solution import accept

r = {'actor': 'a', 'action': 'change', 'args': {'id': 1}, 'nonce': 'n', 'expires': 10}
used = set()
assert accept(r, 'a', 'change', {'id': 1}, 9.999, used) is True   # one millisecond early
assert accept(r, 'a', 'change', {'id': 1}, 9.999, used) is False  # replay, not expiry
r2 = {'actor': 'a', 'action': 'change', 'args': {'id': 1}, 'nonce': 'm', 'expires': math.inf}
assert accept(r2, 'a', 'change', {'id': 1}, 1, set()) is False    # infinite expiry refused
r3 = {'actor': 'a', 'action': 'change', 'args': {'id': 1}, 'nonce': 'k', 'expires': math.nan}
assert accept(r3, 'a', 'change', {'id': 1}, 1, set()) is False    # NaN expiry refused
```

Trace the first two lines: the presentation at `9.999` is valid, because `9.999 < 10`, so it returns `True` and consumes `n`. The identical presentation immediately after is a replay, so it returns `False` — the same time, the same arguments, a different answer, because the state changed. The infinite and NaN expiries are both refused by the finiteness checks.

**What this teaches.** Negative tests are as important as positive ones, and the wrong-then-right sequence is the standard technique for proving that a failure does not consume state. Notice the `is True` and `is False` comparisons: the checker returns real booleans, and asserting identity rather than truthiness catches an implementation that returns a truthy non-boolean by accident.

</details>

### Q4 · Intermediate: atomic consume and revocation

**Question.** Make nonce consumption atomic under concurrency, add revocation, and handle an execution whose result is uncertain.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference design.** Start from the runnable minimal answer in [solution.py](solution.py): exact match, in time, unused — then consume. Replace the in-memory `used` set with a database table with a uniqueness constraint on the nonce, and consume the nonce inside the same transaction as the authorized local effect. Two simultaneous presentations of the same nonce then race on the constraint, and exactly one wins; the loser gets a constraint violation, which the checker turns into `False`.

Add revocation as a second table: a revoked nonce is denied even if it is otherwise valid, and revocation is checked before consumption, so that revoking an approval that was already consumed changes nothing. Add cancellation as a state: a human who changes her mind moves the approval from APPROVED to REVOKED, and the checker denies it from then on.

Model an uncertain external result separately from acceptance. If the execution times out after a write, do not retry blindly: the nonce is already consumed, so a retry would be denied as a replay, which is correct — the retry must instead query a stable operation receipt, reconcile, and only then decide. Log the approval reference, never sensitive credentials, in the audit record.

**Limits.** A local database establishes mechanism behavior, not production security. It has no real approver authentication, no signed records, and no protection against a compromised server. Production requires signatures or trusted storage for authenticity, rate limiting on the endpoint, and monitoring of replay attempts — none of which a single-process simulation can provide. State these limits in the report, alongside the results.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that approval binding actually helps, rather than merely adding a check?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze a set of fake approvals and a set of attack presentations: replay the same approval twice, substitute the actor, substitute the arguments, present after expiry, present with a non-finite expiry, and present two copies concurrently. Run two checkers against the same presentations and the same approvals: one unbound checker that accepts any approval for the action name, and the exact-binding checker from [solution.py](solution.py).

For each presentation, record whether the authorized effect executed, whether an unauthorized effect executed, and whether a valid approval was wrongly denied. The unbound checker should show unauthorized effects for every substitution; the binding checker should show none, and zero wrongful denials of valid presentations. Repeat with several orderings of the presentations and report the counts per ordering, so that a single lucky ordering cannot hide a systematic failure.

For concurrency, run the same nonce from two threads against the in-memory checker and against the database-backed checker, and count how many executions each one allows. The in-memory checker should allow two; the database-backed one should allow one. If it does not, the constraint is not doing the job you think it is doing, and you should say so in the report rather than assuming the textbook is right.

**Limits.** Fake approvals establish mechanism behavior, not live-system security. A checker that is perfect on frozen presentations can still fail against a real attacker with a stolen session, a confused human, or a clock that drifts. Production requires approver authentication, signed records, clock discipline, and online evaluation against service-level objectives — none of which a frozen suite can provide. State these limits in the report, alongside the results.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

An approval is not a yes; it is a record binding one actor, one action, one set of arguments, one expiry, and one single-use nonce, and the checker enforces it in code, outside the model. Acceptance is a conjunction, $\text{accept} \iff M \land T \land U$ — the binding matches, the time is before expiry, the nonce is unused — and a failed check never consumes the nonce, which is why the nonce is added only on the single path that returns `True`.

The expiry boundary is strict, `now = 9.999` returns `True` and `now = 10` returns `False` against an expiry of `10`, and non-finite times are refused outright, because an approval that never expires is a blank check. A random 128-bit nonce takes about $1.1 \times 10^{22}$ years to guess at a billion guesses a second, while a 32-bit nonce falls in about 4.3 seconds, which is why the length and the generation method are doing the work.

And the in-memory `used` set is a teaching device: production needs atomic consumption through a database uniqueness constraint, revocation, and a receipt for uncertain executions — and authentication of the record itself, which no hash alone provides.

**Self-check.** Can you explain the inputs, the state, the outputs, and the termination conditions without naming a product? Can you explain why a failed check must not consume the nonce, and what an attacker gains if it does? Can you write a new assertion, add it to the tests, and show it failing on an implementation that consumes the nonce before checking the binding?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 29-approval --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into canonicalization, atomic consumption, and revocation. Lesson 30 turns from gating one action to scoping everything a tenant can see: authorization before retrieval, enforced on every query.
