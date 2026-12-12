# Memory that remembers it was changed

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** L3 · **Suggested time:** 60–120 min with the exercises · **Prerequisites:** Lessons 06 (agent loop) and 13 (harness engineering), especially durable state

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have a working versioned store and a concrete sense of what a silent overwrite costs. Second pass: Sections 5–9, then run the extension in [DEEP_DIVE.md](DEEP_DIVE.md) and change one variable at a time. The mathematics in Sections 7 and 8 is the reason the code in Section 4 looks the way it does. Read them in that order and the version check will feel earned rather than imposed.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. Two assistants, one preference, zero warnings](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the versioned store](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: arrival order is not causal order](#chapter-section-6)
- [7. From code to version algebra](#chapter-section-7)
- [8. The mathematics of contention](#chapter-section-8)
- [9. The cost of remembering every version](#chapter-section-9)
- [10. Compare-and-set, last-writer-wins, merge, reject](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. Two assistants, one preference, zero warnings

Two editors read preference version 4 and change the same setting. Can the later write overwrite the first one?

![Three-panel example: Read the same version — Editors A and B see v4 — Each keeps the expected version. / A submits first — Expected v4; current v4 → v5 — Write only when versions match. / B submits later — Expected v4; current v5 → conflict — Reload before deciding how to merge.](../../docs/diagrams/textbook/25-mobile-example.svg)
**Figure 25.1.** Reload before deciding how to merge.

Imagine you run a personal assistant that remembers things about you. In one conversation you tell it you prefer replies in English. In another conversation, on a different device, you tell it you prefer Chinese. Two copies of the assistant are now holding two different facts about the same preference, and sooner or later both will try to save what they learned.

Here is what happens without any protection. Assistant A reads the stored preference: English, version 2. Assistant B reads the same stored preference: English, version 2. Assistant A writes Chinese. Assistant B, a moment later, writes English again — because B never saw A's write. The store now says English, version 3, and nobody knows that a Chinese preference was ever recorded. No error was raised. No log line says anything went wrong. The user's choice simply vanished.

This is a **lost update**, and it is the quietest failure in agent engineering. A crash is loud. A lost update is silent. The system keeps running, keeps answering, and keeps being wrong about a fact the user stated clearly. The user will notice eventually — "I told you I prefer Chinese, why are you answering in English?" — and by then the evidence of what happened is gone, because the store only keeps the latest value.

The fix is smaller than the problem sounds. Before writing, the writer states which version it read. The store accepts the write only if that version is still current. If someone else wrote first, the version has moved on, and the stale writer is told, explicitly, that its information is out of date. That check has a name: **optimistic concurrency control**, and the version number is the whole mechanism. There is no lock, no queue, no coordinator. There is a number, a comparison, and a refusal.

> **Key idea.** A version number turns a silent overwrite into an explicit conflict. The writer says "I read version 2, here is my change"; the store either accepts it as version 3 or rejects it because version 2 is no longer current. If you remember one sentence from this chapter, remember that one.

The rest of this chapter is the engineering that makes that sentence true: how the version is stored, what counts as provenance, what happens when events arrive out of order, what deletion really means, and how much the whole scheme costs.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any code, there are five words. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and every later section will feel mysterious.

### fact

A fact is one stored claim about one user and one key: a value, such as `"zh"` for the key `"lang"`. A fact is identified by the pair $(\text{user}, \text{key})$, where $\text{user}$ is whose fact it is and $\text{key}$ is which attribute it names. Two users can hold the same key independently, and one user can hold many keys.

### version

A version is a non-negative integer attached to a fact, written $v$, that counts how many accepted writes have happened for that $(\text{user}, \text{key})$ pair. A missing fact has version $v = 0$, where $0$ means "never written". Each accepted write adds exactly one, so after $n$ accepted writes the version is $v = n$.

### provenance

Provenance is the record of where a fact came from: which turn, which tool, which document produced it. In this chapter it is a single required string, the `source` argument. A write without provenance is rejected, because a fact you cannot trace is a fact you cannot trust, correct, or delete on request.

### conflict

A conflict is a write whose expected version does not match the stored version. If the writer expected $v = 2$ but the store holds $v = 3$, the writer's information is stale by one accepted write, and the store refuses the write with a `ValueError`. A conflict is not an error in the writer. It is information: the world moved while the writer was thinking.

### tombstone

A tombstone is a durable marker that says "this fact was deleted at version $v$". It is a record, not an absence. Deleting by physically removing the row leaves nothing behind to stop a delayed older write from resurrecting the fact. A tombstone stays, so that a stale write arriving after the deletion can be recognized as stale and rejected.

![A v1 tombstone in the store: the late v2 write bounces off, the fresh v4 write passes](../../docs/diagrams/textbook/25-tombstone.svg)

**Figure 25.2.** A v1 tombstone stands in the store on a sorting line: the late v2 write bounces off it, while the fresh v4 write passes.

Notice what is missing from these definitions. There is no mention of a database, a lock, a transaction, or a distributed system. That is deliberate. Versioning is a data idea, not an infrastructure idea. You can understand all of it with a Python dictionary standing in for the store, no server, no account, no network. That is exactly what this chapter does.

One more distinction, because it prevents a common confusion later: a **version** counts accepted writes; a **timestamp** records when something happened according to some clock. Wall-clock arrival order can differ from causal order — a delayed event can arrive after a newer one — so a timestamp cannot tell you which write is newer in the sense that matters. Versions can. Section 6 makes this precise.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us watch a single fact go through the store. A user tells the assistant, in turn 1, that she prefers English. In turn 2 she changes her mind to Chinese. Meanwhile a stale copy of the assistant, which read the fact after turn 1, tries to write English again. Here is the whole run, measured by running the reference code:

```python
s = {}
update(s, 'a', 'lang', 0, 'en', 'turn1')   # -> 1
update(s, 'a', 'lang', 1, 'zh', 'turn2')   # -> 2
update(s, 'a', 'lang', 1, 'en', 'stale')   # -> ValueError: conflict
update(s, 'a', 'lang', 2, 'en', 'turn3')   # -> 3
```

Walk through it slowly, because every later section refers back to this trace.

| Step | Stored before | Call | Result | Stored after |
|---|---|---|---|---|
| 1 | missing, $v = 0$ | `update(..., 0, 'en', 'turn1')` | returns $1$ | $v = 1$, `'en'`, `'turn1'` |
| 2 | $v = 1$ | `update(..., 1, 'zh', 'turn2')` | returns $2$ | $v = 2$, `'zh'`, `'turn2'` |
| 3 | $v = 2$ | `update(..., 1, 'en', 'stale')` | `ValueError: conflict` | unchanged, $v = 2$ |
| 4 | $v = 2$ | `update(..., 2, 'en', 'turn3')` | returns $3$ | $v = 3$, `'en'`, `'turn3'` |

Three things in this table deserve attention.

First, **a missing fact has version 0, and 0 is a real version, not an error**. The first write expects $0$ and succeeds. That is what makes the store usable from an empty state: there is no special "create" path, only the uniform rule "expected must equal current". If the first write expected $1$, it would fail, because nothing has ever been written.

Second, **the stale write in step 3 changes nothing**. The store still holds $v = 2$ with value `'zh'` after the rejected write. A rejected write is a pure refusal: no version bump, no value change, no provenance recorded. That atomicity — all or nothing — is what makes the version a trustworthy witness. If a rejected write bumped the version, the version would stop counting accepted writes, and every later comparison would be wrong.

Third, **the conflict in step 3 is recoverable, and step 4 shows how**. The stale writer rereads the current version ($v = 2$), decides again on the basis of fresh information, and writes with the correct expectation. The pattern is always the same: read, compute, write with expectation, and on conflict, reread and try again. The store never merges for you. Merging is the caller's job, because only the caller knows whether two changes to the same fact can both be kept.

Now consider the unhappy version of the same run. Suppose the writer passes an empty source string, or an empty user, or an empty key. The store rejects the write with `ValueError: provenance` before it even looks at the version. That order matters: provenance is checked first, because a write that cannot be traced must not be recorded even if its version is correct. Section 5 returns to why.

<a name="chapter-section-4"></a>

## 4. Building the versioned store

Here is the complete store. It is seven lines long, and you should read every one of them, because there is nothing else hiding behind it — no database, no lock, no hidden state.

```python
def update(store,user,key,expected,value,source):
    if not user or not key or not source: raise ValueError('provenance')
    current=store.get((user,key),{'version':0})['version']
    if expected!=current: raise ValueError('conflict')
    store[(user,key)]={'version':current+1,'value':value,'source':source}
    return current+1
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

`if not user or not key or not source: raise ValueError('provenance')` is the provenance gate. An empty user, an empty key, or an empty source is not a fact worth storing, because it cannot be attributed, addressed, or audited. The check uses truthiness, so `''` and `None` are both rejected. Notice the order: this line runs before any version is read. A write with no provenance is refused even when its version would have matched.

`current=store.get((user,key),{'version':0})['version']` reads the current version, defaulting to $0$ for a missing fact. The key into the store is the tuple `(user, key)`, which is exactly the identity from the definition of a fact. Two users with the same key are different facts: measured, writing `('a', 'lang')` and `('b', 'lang')` both start at version $1$ independently. The default `{'version':0}` is what makes version $0$ real rather than special-cased.

`if expected!=current: raise ValueError('conflict')` is the entire concurrency mechanism. One comparison. If the writer's expectation matches reality, the write proceeds. If not, the write is refused and nothing changes. There is no retry here, no merge, no waiting. The store reports the conflict and lets the caller decide what to do about it.

`store[(user,key)]={'version':current+1,'value':value,'source':source}` performs the write, and it replaces the whole record. The old value is gone from the current view. That is a deliberate teaching choice: this store keeps only the latest version, not the history. Section 9 discusses what keeping the history costs and when it is worth paying.

`return current+1` hands the new version back to the caller, so the caller can use it as the expectation for its next write. The return value is the contract: the caller never guesses the next version, it is told.

### Trying it with a longer chain

Ten sequential writes, each expecting the version the previous one returned, land exactly where the arithmetic says they should. Measured:

```python
s2 = {}
for i in range(1, 11):
    update(s2, 'u', 'pref', i - 1, f'v{i}', f't{i}')
assert s2[('u', 'pref')]['version'] == 10
assert len(s2) == 1
```

After ten accepted writes the version is $10$, and the store still holds exactly one key. The version counts writes, not facts. That is the property that makes versions comparable across time: version $7$ is always later than version $6$ for the same $(\text{user}, \text{key})$, no matter when either write arrived.

### What this code is not

This is not a database transaction. Nothing here is atomic across two keys: two facts cannot be updated together, and a crash halfway through a multi-fact change leaves a partial result. This is not a distributed system: two processes sharing one Python dictionary is not two processes at all, and the check-then-write here is two steps, not one atomic operation.

In production the same logic must live inside a single conditional write — a SQL `UPDATE ... WHERE version = ?` that affects zero rows on conflict — or a lock must protect it. And this is not a history store: old values are discarded, so a question about what the fact used to be cannot be answered from this store alone.

That spareness is the point. When you later use a real versioned store, it will do many things at once: persist to disk, index by user, expire old versions, enforce retention policy. Each of those features will be easier to understand because you have already seen the seven lines underneath. Databases add durability. They do not change the version check.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A store that only works when writers are polite is a demo. The interesting part of the design is the failure exits, because a memory system meets far more stale writers and missing provenance in production than clean runs. There are three exits in the code, and one silent danger outside it.

**Stale expected version.** A writer read version $2$, but the store now holds version $3$. The write is refused with `ValueError('conflict')`. This is the normal case, not an exception: any writer that read before another writer committed will hit it. The correct response is reread-and-retry, not retry-with-the-same-expectation, which would fail forever. A retry loop that does not reread is a busy loop that burns calls and learns nothing.

**Missing provenance.** An empty user, key, or source is refused with `ValueError('provenance')` before the version is even checked. This matters most for deletion requests and audits: a fact without a source cannot be explained to the user, cannot be corrected at its origin, and cannot be proven to have been collected with consent. A store that accepts sourceless facts will eventually hold facts nobody can defend.

**A version that skips.** A writer that expects $5$ when the store holds $2$ is also a conflict, and the store rejects it the same way. There is no "jump ahead" in this scheme: versions advance by exactly one per accepted write, and any expectation other than the current version is wrong. That strictness is a feature. If the store accepted an expectation of $5$, the version would stop counting writes, and two writers could both believe they held version $5$ while holding different values.

**The silent danger: check-then-write is not atomic.** In this teaching code, reading the current version and writing the new record are two separate Python operations. If two threads ran this function on the same dictionary at the same time, both could read version $2$, both could pass the check, and both could write — the second overwriting the first, exactly the lost update the mechanism exists to prevent.

The seven lines are correct only because a single-threaded caller runs them without interleaving. In production, the comparison and the write must be one indivisible operation. The standard form is a conditional update in the database:

```sql
UPDATE facts SET version = version + 1, value = ?, source = ?
WHERE user = ? AND key = ? AND version = ?;
```

If that statement affects zero rows, the version moved, and the write lost. The database performs the check and the write together, so no interleaving can slip between them. The lesson is general: **a version check is only as strong as the atomicity that backs it**. A check in application code over a shared store is a suggestion. A check inside a single database statement is a guarantee.

> **Common mistake.** Catching the conflict and retrying with the same expected version. The retry will fail identically, because the stored version has not changed. Every retry must start with a fresh read. If your retry loop does not contain a read, it is not a retry loop — it is a spin loop.

One more detail deserves a second look: the store replaces the whole record on each write. That means the previous value, and its source, disappear from the current view. If a later audit asks "what did the user prefer last month, and who recorded it?", this store cannot answer. The current view is not a history. Section 9 prices the history, and the deep dive discusses tombstones and retention as the way to keep the answers without keeping everything forever.

<a name="chapter-section-6"></a>

## 6. The hard question: arrival order is not causal order

So far every write has arrived in the order it was made. Real systems are not so kind. Events get delayed, retried, and reordered. A write made first can arrive last. The question this section answers is: when a late event arrives, should it become the current value?

Consider the exact case from the editorial material. The fact goes through three versions: $v = 1$ holds `'en'`, then a delete is recorded at $v = 3$, and then a delayed write carrying $v = 2$ with value `'zh'` finally arrives. Should `'zh'` become current?

No. Compare revisions: $2 < 3$, so the delayed write is stale. The delete at version $3$ is newer, and newer wins. The delayed event must be discarded, not applied. The rule is simple to state and easy to get wrong in practice: **compare versions, not arrival times**. The event that arrived last is not the event that happened last.

Work it through as a table. Each row is an event, in arrival order:

| Arrival | Event | Revision | Current after |
|---|---|---|---|
| 1 | write `'en'` | $v = 1$ | $v = 1$, `'en'` |
| 2 | delete | $v = 3$ | $v = 3$, deleted |
| 3 | delayed write `'zh'` | $v = 2$ | unchanged, $v = 3$, deleted |

The delayed write carries a smaller revision than the current state, so it is stale by definition. Applying it would resurrect a fact the user deleted. That resurrection has a name in the literature — a **zombie record** — and it is the reason deletion must leave a tombstone behind.

Now the counter-case, because the distinction matters. Suppose instead that a fresh, valid write arrives after the delete, carrying the next revision, $v = 4$. That write is not stale replay; it is a new decision by the user to set the fact again. It must be accepted, and the tombstone must give way to it.

The rule is not "deletion is permanent". The rule is "only a revision newer than the tombstone may replace it". A tombstone is a versioned fact like any other, with a value that means "deleted".

> **Key idea.** A version is a causal clock, not a wall clock. Arrival order tells you when the store heard about a write; the version tells you when the write happened relative to other writes. When the two disagree, trust the version.

This is also why the chapter warns against trusting model-generated timestamps. A model can write any timestamp it likes, including one in the future or one copied from an unrelated event. A version, by contrast, is assigned by the store on acceptance, in a sequence the store controls. Timestamps are claims. Versions are receipts.

A production reducer — the component that folds a stream of events into a current view — therefore needs exactly one rule: accept an event only if its revision is greater than the current revision for that $(\text{user}, \text{key})$; otherwise discard it. Duplicates are discarded by the same rule, because a duplicate carries the same revision as the already-applied event, not a greater one. Out-of-order events, duplicates, and stale replays are all the same case: revision not greater than current. One comparison handles all three.

<a name="chapter-section-7"></a>

## 7. From code to version algebra

Up to now we have talked about the store as code. It is useful to step back and describe it as algebra, because the algebra makes the design's promises explicit — and explicit promises can be tested.

The state of one fact is a triple $(v, x, s)$, where $v$ is the version, $x$ is the value, and $s$ is the source. An accepted write is a transition:

$$v_{n+1} = v_n + 1$$

Here $v_n$ is the version after $n$ accepted writes, and $v_{n+1}$ is the version after the next accepted write. The formula says versions advance by exactly one, never by two, never by zero. A rejected write leaves the state unchanged: $v_{n+1} = v_n$, where the subscript counts accepted writes only.

The acceptance rule is a second formula, just as short:

$$\text{accept}(e, v) \iff r(e) = v$$

Here $e$ is the incoming write event, $r(e)$ is the revision the event expects, $v$ is the stored version, and $\iff$ reads as "if and only if". The write is accepted exactly when the expected revision equals the stored version. There is no tolerance, no "close enough". Equality is the whole rule.

The reducer rule from Section 6 is a third:

$$\text{apply}(e) \iff r(e) > v$$

Here $r(e)$ is the event's revision and $v$ is the current stored version. An event from a stream is applied exactly when its revision is strictly greater than the current version. Notice the difference from the acceptance rule: the store's `update` demands equality, because the writer computed its change against a specific version; the stream reducer demands strict greater-than, because events arrive with revisions already assigned and may be duplicates or delayed.

![Late v2 envelope bounces, v4 passes](../../docs/diagrams/textbook/25-stale-envelope.svg)
**Figure 25.3.** Versions v1, v2, v3 on the timeline: the late v2 envelope bounces off the wall marked stale: 2 < 3, while the fresh v4 passes — the tombstone at v3 is a version too.

A state machine with three states captures the lifecycle: `ABSENT` ($v = 0$, never written), `PRESENT` ($v \geq 1$, holding a value), and `DELETED` (a tombstone at version $v \geq 1$). The transitions are:

| Event | Transition | Invariant |
|---|---|---|
| Write with $r(e) = v$ | ABSENT/PRESENT → PRESENT | Version increases by exactly one |
| Write with $r(e) \neq v$ | any → same state | Nothing changes; report conflict |
| Delete with $r(e) = v$ | PRESENT → DELETED | Tombstone keeps the version |
| Stale event with $r(e) \leq v$ | any → same state | No resurrection |
| Fresh write with $r(e) > v$ | DELETED → PRESENT | New value replaces the tombstone |

Read the invariant column as a list of promises. Each one is a property you can write a test for. "Version increases by exactly one" is a test: write twice, assert the version went from $1$ to $2$. "Nothing changes; report conflict" is a test: attempt a stale write, assert the store is byte-identical afterwards. "No resurrection" is a test: delete, then replay an older event, assert the fact stays deleted. The algebra turns good intentions into checkable facts.

Production needs one more piece the teaching store lacks: a **version authority**. When several writers can each assign versions, two writers can both believe they are writing version $4$. Somebody must own the sequence — usually the store itself, which assigns the next version at acceptance time — or writers must coordinate through a single leader.

Without an authority, versions from different writers are not comparable, and the comparison $r(e) > v$ stops meaning anything. The teaching store is its own authority, because it is the only writer. A distributed store must say, in writing, who the authority is.

<a name="chapter-section-8"></a>

## 8. The mathematics of contention

Everything so far has been about one writer at a time. Now ask what happens when writers collide. The answer is a piece of arithmetic that explains why optimistic concurrency is cheap when contention is low and expensive when it is high — and why "optimistic" is in the name.

Start with one writer. Suppose each attempt conflicts with probability $p$, where $p$ is the chance that another writer committed between this writer's read and its write. A single attempt succeeds with probability $1 - p$. If attempts are independent — and hold that assumption in mind, because we will come back to it — the number of attempts $N$ until the first success follows a geometric distribution, and its expected value is:

$$E[N] = \frac{1}{1 - p}$$

Here $E[N]$ is the expected number of attempts, $N$ is the random count of attempts including the successful one, and $p$ is the per-attempt conflict probability. Work it out for numbers you can feel. At $p = 0.1$, one attempt in ten conflicts, $E[N] = \frac{1}{0.9} \approx 1.11$ attempts — barely more than one.

At $p = 0.5$, half of all attempts conflict, $E[N] = \frac{1}{0.5} = 2$ attempts. At $p = 0.9$, nine attempts in ten conflict, $E[N] = \frac{1}{0.1} = 10$ attempts. The cost grows slowly at first and then explodes: the curve is flat near $p = 0$ and vertical near $p = 1$.

Now the lost-update arithmetic for the unprotected case. Suppose $k$ writers all read version $v$ and all write without any check. The first write lands, and every later write overwrites it silently. The number of lost updates is:

$$L = k - 1$$

Here $L$ is the number of silently lost writes and $k$ is the number of concurrent writers. With $k = 2$ writers, $L = 1$ update is lost — the case from Section 1. With $k = 5$ writers, $L = 4$ updates vanish without a trace. The version check converts all $k - 1$ of those silent losses into explicit conflicts, which is the entire value of the mechanism: nothing about the outcome changes for the winner, but the losers are told instead of ignored.

Now the assumptions, because they matter as much as the formulas. The geometric derivation assumed attempts are independent and $p$ stays constant across retries. Real contention violates both: a retry storm raises $p$ for everyone, because retriers collide with each other, and a hot key — one fact every writer wants — can drive $p$ toward $1$ no matter how polite the writers are.

So $E[N] = \frac{1}{1-p}$ is not a prediction of a real system's retry count. Treat anyone who quotes it as one with suspicion. It is a teaching model, and its value is what it motivates: keep contention low by splitting hot keys, back off between retries instead of hammering, and switch to a lock or a queue when one key is contended by many writers.

Optimistic concurrency is optimistic: it bets that conflicts are rare. When the bet stops paying, change the mechanism, not the retry loop.

The cost model for the store itself is simpler and exact. Each write costs $O(1)$ time — one dictionary lookup, one comparison, one assignment — where $O(1)$ means the cost does not grow with the number of facts stored. The current view costs $O(F)$ space, where $F$ is the number of $(\text{user}, \text{key})$ pairs, one record per fact. Those are the numbers for the teaching store. The history, if you keep it, is a different story, and it is the subject of the next section.

<a name="chapter-section-9"></a>

## 9. The cost of remembering every version

Look again at the code. Every write replaces the whole record. The old value is gone. That is cheap, and it is also a loss: the store cannot answer "what was the value before this change?" or "who changed it, and when?".

Keeping the history changes the storage arithmetic. If a fact has $H$ accepted versions and each version record costs $b$ bytes, the history costs:

$$S(H) = H \cdot b$$

Here $S(H)$ is the total storage for one fact's history, $H$ is the number of versions kept, and $b$ is the bytes per version record. The current view costs $S = b$ — one record. The full history costs $H$ times as much. For a fact updated ten times, the history is ten records where the current view is one; measured in Section 4, ten writes left exactly one key in the store, but a history-keeping store would hold ten records for that same key.

That linear growth is manageable for one fact and dangerous in aggregate. A memory system that keeps every version of every fact grows without bound, and unbounded growth is a retention problem before it is a storage problem: old versions may contain facts the user asked to delete, values collected under an old consent, or data past its retention deadline.

The engineering answer is a retention policy, not a bigger disk: keep the current version plus a bounded window of history, expire versions older than a stated age, and treat deletion as a tombstone that survives expiry, because a tombstone is what stops resurrection.

There is a second cost, quieter than storage: **read cost**. A current-view read is one lookup by $(\text{user}, \text{key})$. A historical read — "what was the value at version $v$?" — needs an index on version or a scan of the history. The teaching store has no such index, because it has no history to index. When you add history, add the index with it, or historical queries will quietly become the slowest queries in the system.

Notice the pattern across Sections 8 and 9. Both are the same kind of argument: a small per-write cost, repeated across many writes, becomes a structural problem. The response is also the same in both cases: do not just try harder. Change the structure — split hot keys, bound the history, expire old versions, keep tombstones. That is what memory engineering is.

<a name="chapter-section-10"></a>

## 10. Compare-and-set, last-writer-wins, merge, reject

The version check is one of four ways to resolve a conflict, and choosing between them is the first design decision in any memory system. Each one trades something away, and the trade is worth naming before you commit to it.

**Compare-and-set (CAS)** is this chapter's mechanism. The writer states an expected version; the store accepts or refuses. Its strength is precision: no update is ever silently lost, and every conflict is reported to the writer that can fix it. Its weakness is retries: under contention, writers loop, and a hot key can starve slow writers. Use it when correctness matters more than latency and conflicts are rare — user preferences, settings, profile facts.

**Last-writer-wins (LWW)** accepts every write and lets arrival order decide. Its strength is simplicity and zero retries: every write succeeds on the first attempt. Its weakness is exactly the lost update from Section 1: the loser never learns it lost, and a delayed event can overwrite a newer value, because arrival order is not causal order. Use it only when the values are interchangeable, or when a later correction is cheap — never for facts the user stated once and expects to stick.

**Field merge** keeps both changes when they touch different fields: A changes language, B changes timezone, and the merged record holds both. Its strength is that independent edits never conflict. Its weakness is that it needs to know which fields are independent, and two edits to the *same* field cannot both be kept — someone must still decide. Use it for records with many independent fields, and define the same-field policy in writing before the first conflict arrives.

**Reject** is CAS without retry: the store refuses the stale write and the caller gives up, surfacing the conflict to the user. Its strength is honesty: nothing is silently overwritten and nothing is retried into a storm. Its weakness is that the user must resolve it. Use it when a human is available to decide and the decision is genuinely ambiguous — two different corrections to the same fact, where merging would invent a value nobody stated.

![Four doors: compare-and-set, last-writer-wins, merge, reject](../../docs/diagrams/textbook/25-four-doors.svg)

**Figure 25.4.** Four doors for one conflict: compare-and-set opens only on a version match, last-writer-wins lets the late writer overwrite silently, merge splits one field into two, and reject hands the conflict back to a person.

| Strategy | Silent loss? | Retries? | Needs field knowledge? | Best when |
|---|---|---|---|---|
| Compare-and-set | No | Yes | No | Conflicts rare, correctness matters |
| Last-writer-wins | Yes | No | No | Values interchangeable, corrections cheap |
| Field merge | No, for different fields | No | Yes | Many independent fields |
| Reject | No | No | No | A human can decide |

The common failure is choosing LWW by default, because it is the easiest to implement and the hardest to notice failing. A memory system that silently loses updates will pass every test that uses a single writer — which is most tests — and fail in production, where writers are plural. If you take one design rule from this section, take this: **the conflict policy is part of the contract, not an implementation detail**. Write it down, test it with two writers, and revisit it when the writer count grows.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real user trust.

> **Misunderstanding 1 — "A version is a timestamp."** No. A timestamp records wall-clock time; a version counts accepted writes in a sequence the store controls. A delayed event can carry a newer timestamp than a fresher write, and a model can invent any timestamp it likes. Versions are comparable across writers and immune to clock skew. Timestamps are neither.

> **Misunderstanding 2 — "Last write wins is fine, because the latest write is the most recent."** No. The latest *arrival* is not the most recent *decision*. A delayed write can arrive after a newer one and overwrite it. Recency is a property of the version sequence, not of the arrival order. LWW confuses the two.

> **Misunderstanding 3 — "Deleting means removing the row."** No. Physical removal leaves nothing to stop a delayed older write from resurrecting the fact. Deletion must leave a tombstone — a durable record that this fact was deleted at version $v$ — so that stale events arriving later are recognized as stale.

> **Misunderstanding 4 — "A conflict is a bug in the writer."** No. A conflict is the mechanism working as designed. It means the world moved while the writer was thinking, and the writer now has fresher information to work with. A system with zero conflicts is a system with one writer, not a system with no bugs.

> **Misunderstanding 5 — "The version check makes writes safe."** No. The version check makes *this* write safe against *this* kind of loss. It does not make multi-fact updates atomic, it does not protect against a crash between two writes, and — in the teaching code — it is not even atomic itself. Safety is a property of the whole path: check, atomicity, persistence, and recovery together.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of tracing a version by hand before trusting it.

### Q1 · Beginner: count versions

**Question.** A fact starts missing. Three writers each read version $0$. The first writes successfully. The second and third then write with their original expectation. What are the outcomes, and what is the final version?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The fact starts at $v = 0$. The first writer expects $0$, matches, and the version becomes $v = 1$. The second writer still expects $0$, but the store holds $1$, so it is refused with a conflict. The third writer is in the same position: expected $0$, stored $1$, refused. Only one of the three writes is accepted.

**Answer.** First write accepted, version becomes $1$. Second and third writes refused with `ValueError: conflict`. Final version is $1$.

**What this teaches.** With $k = 3$ concurrent writers and no coordination, $L = k - 1 = 2$ writes lose. The version check does not make them succeed; it makes their failure visible. The two losers must reread (now $v = 1$) and try again with fresh expectations.

</details>

### Q2 · Calculation: expected retries

**Question.** Under a per-attempt conflict probability of $p = 0.25$, what is the expected number of attempts until a write succeeds? What happens to that expectation as $p$ approaches $1$, and why must you not quote it as a production measurement?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The expected attempts are $E[N] = \frac{1}{1 - p}$. With $p = 0.25$, that is $E[N] = \frac{1}{0.75} \approx 1.33$ attempts — most writes succeed first try, one in three needs a second attempt. As $p \to 1$, the denominator $1 - p \to 0$ and $E[N] \to \infty$: under total contention, the writer never succeeds. The formula assumes independent attempts with a constant $p$, but real retries collide with each other and raise $p$, so the true expectation is worse than the formula says.

**Answer.** $E[N] = \frac{1}{1 - 0.25} \approx 1.33$ attempts. As $p \to 1$, $E[N] \to \infty$.

**What this teaches.** Do not apply the formula directly to production, for the reasons in Section 8: attempts are not independent, $p$ rises under retry storms, and a hot key can drive $p$ toward $1$. The product is a teaching model. Its job is to motivate backoff, key splitting, and switching mechanisms under contention — not to predict a real system's retry count.

</details>

### Q3 · Coding: implement and test the conflict exits

**Question.** Add tests for a stale write, missing provenance, and an independent second user.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The trick to testing "this must not change anything" is to snapshot the store before the failing call and compare it afterwards. A rejected write must leave the store byte-identical. Test the three provenance failures separately — empty user, empty key, empty source — because the gate checks all three and a test that only covers one leaves the others unproven.

```python
def test_stale_write_changes_nothing():
    s = {}
    update(s, 'a', 'lang', 0, 'en', 'turn1')
    update(s, 'a', 'lang', 1, 'zh', 'turn2')
    before = dict(s)
    try:
        update(s, 'a', 'lang', 1, 'en', 'stale')
    except ValueError as exc:
        assert 'conflict' in str(exc)
    else:
        raise AssertionError('expected conflict')
    assert s == before
    assert s[('a', 'lang')]['version'] == 2

def test_provenance_gate():
    for args in [('', 'k', 0, 'v', 'src'),
                 ('u', '', 0, 'v', 'src'),
                 ('u', 'k', 0, 'v', '')]:
        try:
            update({}, *args)
        except ValueError as exc:
            assert 'provenance' in str(exc)
        else:
            raise AssertionError('expected provenance error')

def test_users_are_independent():
    s = {}
    assert update(s, 'a', 'lang', 0, 'en', 't1') == 1
    assert update(s, 'b', 'lang', 0, 'fr', 't1') == 1
    assert len(s) == 2
```

Trace the first test: after two accepted writes the store holds version $2$. The stale write expects $1$ and must raise. The `else` clause matters: without it, a test that never raises would pass silently. The snapshot comparison proves the refusal was pure — no version bump, no value change.

**What this teaches.** Negative tests are as important as positive ones, and the snapshot-before-and-after comparison is the standard technique for proving that a rejected operation changed nothing. Notice the tests also pin the exact error words, `'conflict'` and `'provenance'`, because callers will branch on them.

</details>

### Q4 · Intermediate: a real conditional write

**Question.** Move the check-then-write into a single atomic database operation, and show how two connections behave when they race.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference design.** Use SQLite, one table, one conditional `UPDATE`. The `WHERE version = ?` clause is the atomic check: the database evaluates it and performs the write as one step, so no interleaving can slip between them. The number of affected rows is the verdict — one row means accepted, zero rows means conflict.

```python
import sqlite3

conn = sqlite3.connect(':memory:')
conn.execute('CREATE TABLE facts (user TEXT, key TEXT, version INT, value TEXT, source TEXT, PRIMARY KEY (user, key))')
conn.execute('INSERT INTO facts VALUES (?, ?, 0, NULL, NULL)', ('a', 'lang'))

def cas(user, key, expected, value, source):
    cur = conn.execute(
        'UPDATE facts SET version = version + 1, value = ?, source = ? '
        'WHERE user = ? AND key = ? AND version = ?',
        (value, source, user, key, expected))
    conn.commit()
    if cur.rowcount == 0:
        raise ValueError('conflict')
    return expected + 1

assert cas('a', 'lang', 0, 'en', 'turn1') == 1
try:
    cas('a', 'lang', 0, 'zh', 'stale')
except ValueError as exc:
    assert 'conflict' in str(exc)
```

With two connections, open a second `sqlite3.connect` to the same file, read version $1$ on both, and have both attempt the write with expected $1$: exactly one succeeds, the other sees `rowcount == 0`. That is the experiment the teaching dictionary cannot run, because its check and write are two Python steps.

Add deletion tombstones by writing a row with `value = NULL` and a `deleted = 1` flag instead of `DELETE FROM`, add a `source_confidence` column, an `expires_at` column, and a retention job that removes expired versions but never removes tombstones younger than the maximum event delay you are willing to tolerate.

**Limits.** SQLite serializes writers with a database lock, so a two-connection test measures the logic, not true concurrent throughput. A production store also needs a version authority (Section 7), cross-key transactions for linked facts, and a retention policy (Section 9). State these limits in the report, alongside the results.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that a revision-aware reducer beats an arrival-last reducer?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Generate a stream of events for a small set of keys: in-order updates, out-of-order updates, duplicates, a deletion, a delayed write after the deletion, and a fresh re-creation after the deletion. Feed the identical stream to two reducers. The arrival-last reducer applies every event in arrival order. The revision-aware reducer applies an event only when $r(e) > v$, where $r(e)$ is the event's revision and $v$ is the current version.

Assert three properties on every key: the accepted revision is monotonically non-decreasing; no stale event alters the current view; and historical queries follow the explicit policy you wrote down (for example, "history is readable only when the caller is explicitly authorized").

For multiple writers, define the version authority before the experiment — who assigns the next revision — and do not trust model-generated timestamps anywhere in the stream. Report, per key, the number of stale events discarded, the number of resurrections prevented, and the final version. Run the same stream with a seeded shuffle of arrival order several times and check that the revision-aware reducer reaches the same final state every time, while the arrival-last reducer does not.

**Limits.** A generated stream establishes mechanism behavior, not production correctness. Real streams have clock skew, partial failures, and writers that disagree about the authority. Production requires a durable log, a stated retention policy, and an evaluation against real user corrections — none of which a generated stream can provide. State these limits in the report, alongside the results.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

A version number turns a silent overwrite into an explicit conflict: the writer states the version it read, and the store accepts the write only if that version is still current. A missing fact has version $0$, each accepted write adds exactly one, and a rejected write changes nothing. Provenance is checked before the version, because a fact without a source cannot be trusted, corrected, or deleted on request.

Arrival order is not causal order: a delayed event with a smaller revision than the current state is stale and must be discarded, and deletion must leave a tombstone so that a stale write cannot resurrect the fact. Under contention the expected attempts are $E[N] = \frac{1}{1-p}$, where $p$ is the per-attempt conflict probability — cheap when conflicts are rare, unbounded when they are not.

And the check is only as strong as the atomicity behind it: in production the comparison and the write must be one database statement, not two application steps.

**Self-check.** Can you explain why a missing fact has version $0$ and why that matters? Can you trace the delayed-write-after-delete case and say which revision wins and why? Can you write a test that proves a rejected write leaves the store unchanged?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 25-memory-versioning --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into SQLite conditional writes, tombstones, and a layered experiment comparing arrival-last against revision-aware reduction. Lesson 26 turns from single facts to whole histories — how to shrink a context without losing the constraints that make it safe.
