# Guarded edits: prove what you saw before you change it

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Core · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lessons 59–60, especially file windows (Lesson 60)

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have applied a guarded edit and you will know exactly which two checks protect it. Second pass: Sections 5–9, then read the [deep dive](DEEP_DIVE.md) and change one variable at a time. The mathematics in Sections 7 and 8 is the reason the code in Section 4 looks the way it does. Read them in that order and the hash will feel earned rather than imposed.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A question that needs a proof](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the guard](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: why hash the whole file?](#chapter-section-6)
- [7. From code to the hash](#chapter-section-7)
- [8. The mathematics of optimistic concurrency](#chapter-section-8)
- [9. The cost of guarding, and where the guard ends](#chapter-section-9)
- [10. Guarded edits, blind replace, and three-way merge](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A question that needs a proof

A colleague changes only a comment after your editor reads a file. Should your patch still apply if its target line is untouched?

![Three-panel example: Read the old file — Save the whole-file digest — The patch is based on this read / Someone saves first — A comment changes the digest — The file changed despite the same target line / Reject the stale edit — Read again and re-check — Do not overwrite unreviewed changes](../../docs/diagrams/textbook/61-mobile-example.svg)
**Figure 61.1.** Do not overwrite unreviewed changes.

Imagine your agent reads a file and sees `x=1` on line 1. It decides the line should read `x=2`, and it writes the change. Meanwhile, a collaborator has edited the same file: they changed a different line, `y=1`, to `y=2`. The agent's write is a whole-file overwrite based on the version it read — the version where `y` was still 1.

The collaborator's change is gone. Nobody reported an error. The file is now wrong in a way that looks right, and the next person to read it will not know anything was lost.

The problem is not that two people edited the same file. The problem is that the agent's edit carried no proof of what it had seen. It wrote as if the file were still the version it read, and nothing checked whether that was true. An edit without a proof is an edit that can silently destroy someone else's work, and the silence is the worst part: the agent reports success, because from its point of view, the write went through.

A guarded edit is the fix, and the fix is smaller than it sounds. Before writing, the edit checks two things: that the file still matches the version the agent read, proven by a content hash, and that the fragment to replace occurs exactly once, so the replacement cannot land in the wrong place.

If either check fails, the edit refuses — loudly, with an error — and nothing is written. The refusal is the feature. A system that fails honestly is worth more than a system that succeeds by destroying evidence.

> **Key idea.** An edit is a claim about the past: "the file looked like this when I read it." A guarded edit makes the claim checkable, and refuses to write when the claim is false. If you remember one sentence from this chapter, remember that one.

That is the whole idea. The rest of this chapter is the engineering that makes it reliable: how the hash proves the version, why the fragment must occur exactly once, what happens when the guard refuses, and what the guard cannot protect against — because no guard can protect against everything, and knowing the boundary is part of using it.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any code, there are five ideas. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and the hash will look like a password instead of the proof it is.

### revision

A revision is one version of a file: its exact contents at one moment in time. Here a revision is identified by its content, not by a number or a timestamp: two files with the same bytes are the same revision, and two files that differ by one character are different revisions. The agent reads a revision, reasons about it, and must edit that revision — not whatever the file has become since.

### digest

A digest, also called a hash, is a short fixed-length string computed from the file's contents, such that any change to the contents changes the digest. Here the digest is SHA-256, a 256-bit value written as 64 hexadecimal characters. The digest is the proof: if the digest of the current file matches the digest of the file the agent read, the contents are the same, for every practical purpose.

### stale

A revision is stale when the file has changed since it was read. Here "stale" is decided by the digest, not by a clock: the expected digest is the digest of the version the agent read, and the file is stale when its current digest differs. A stale revision is not an error in the file. It is an error in the assumption that the file has not changed.

### ambiguous

A fragment is ambiguous when it occurs more than once in the file, or not at all. Here "occurs" means an exact substring match: the fragment `aa` occurs twice in `aaa`, at positions 0 and 1, so it is ambiguous, and the edit refuses rather than guessing which occurrence was meant. An absent fragment — zero occurrences — is refused for the same reason: there is nothing to replace.

### atomic

An operation is atomic when it either happens completely or not at all, with no visible intermediate state. Here "atomic" is a property of the publication step, not of this chapter's function: the teaching `edit` returns a new string and writes nothing to disk, so there is no partial write to observe.

In production, the write itself must be atomic — write a temporary file, then rename it over the original — so a crash cannot leave half a file behind. Section 9 says exactly where this chapter's guarantee ends and production's begins.

Notice what is missing from these definitions. There is no mention of a particular version control system, a particular editor, or a particular database. That is deliberate. The guarded edit is an optimistic concurrency idea, not a tooling idea. You can understand all of it with one string and the standard library, no repository, no server, no account. That is exactly what this chapter does.

One more distinction, because it prevents a common confusion later: the guard is **optimistic**, not **pessimistic**. It does not lock the file before reading. It lets anyone read and edit freely, and checks at write time whether the file changed since the read. The check is cheap — one hash — and conflicts are rare, so optimism wins in practice. A lock would be safer against concurrent edits and far more expensive in coordination. The guard bets that conflicts are rare, and it refuses loudly when the bet is wrong.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us apply one guarded edit by hand. The file contains `x=1`. The agent read it, computed its digest, and now wants to change `1` to `2`.

First, the digest. The SHA-256 digest of the three bytes `x=1` is:

$$1\text{f}206\text{b}11\text{c}23\text{e}28\text{cc}250\text{ded}7\text{fc}0098\text{d}3823\text{a}8467\text{a}54340\text{f}1\text{ac}4\text{e}535\text{cb}8544493\text{f}$$

Here each pair of characters is one byte of the 256-bit digest, written in hexadecimal, and the whole string is 64 characters long. That string is the identity of the revision `x=1`. Any file with different contents has a different digest, for every practical purpose.

Now the edit. The agent calls `edit("x=1", sha, "1", "2")`, where `sha` is the digest above. The function hashes the current text and compares: the hash matches, so the revision is fresh. It finds `"1"` in the text exactly once, at position 2, so the fragment is unambiguous. It returns `"x=2"`. The original string is untouched — strings are immutable in Python, and the function returns a new string rather than modifying the old one. The result is:

| Step | Check | Result |
|---|---|---|
| 1 | Hash the current text, compare with expected | Match — revision is fresh |
| 2 | Find `"1"` in the text | One occurrence, at position 2 |
| 3 | Replace that occurrence with `"2"` | `"x=2"` |

Three things in this table deserve attention.

First, **the order of the checks matters**. The hash is checked before the fragment is searched. If the file changed, the edit refuses immediately, without even looking for the fragment — because searching a stale file for a fragment is work spent on a version nobody should edit. The order is: prove the version, then locate the fragment, then write. Any other order does work that a stale revision makes pointless.

Second, **the hash covers the whole file, not just the line being edited**. That is the point of the next section's counterexample, and it is worth stating now: the digest of `x=1` changes if any byte of the file changes, including a line the agent never looked at. A guard that hashed only the target line would miss a collaborator's change elsewhere — and missing it is exactly how the collaborator's change gets destroyed.

Third, notice what a one-character change does to the digest. The digest of `x=2` is:

$$93188956\text{c}3\text{adf}4\text{e}6\text{fbd}1517046217\text{e}27229\text{b}7889\text{d}4\text{bd}6337\text{e}9464\text{b}664\text{bad}8172$$

Compare the two digests character by character: 60 of the 64 hexadecimal characters differ. Here $60$ is the count of positions where the two strings disagree, out of 64 total. One character changed in the input — `1` became `2` — and nearly every character of the output changed. That is the avalanche property, and Section 7 explains why it is what makes the digest a proof rather than a summary.

Now consider the unhappy versions of the same edit. Suppose the file now contains `x=2` — the collaborator already made the change — but the agent still holds the digest of `x=1`. The function hashes the current text, the digest differs, and the edit raises `ValueError("stale revision")`. Nothing is written.

The agent must re-read, see `x=2`, and decide again. Suppose instead the file contains `aaa` and the agent wants to replace `aa` with `z`. The fragment `aa` occurs twice, so the edit raises `ValueError("ambiguous or absent fragment")`. And suppose the file contains `a` and the agent wants to replace the empty string `""` with `z`.

The empty string is treated as absent — `first = -1` — and the edit raises the same error. In every case, the refusal is the correct outcome: a refused edit can be retried, and a wrong edit cannot be unmade.

![Two file cards whose digests differ in 60 of 64 characters](../../docs/diagrams/textbook/61-fingerprint-digest.svg)
**Figure 61.2.** Changing one character, `x=1` to `x=2`, changes 60 of the 64 digest characters. That avalanche is what makes the digest a proof rather than a summary.

<a name="chapter-section-4"></a>

## 4. Building the guard

Here is the complete teaching implementation. It is eight lines long, and you should read every one of them, because there is nothing else hiding behind it — no file system, no lock, no hidden state.

```python
def edit(text,expected_sha,old,new):
    import hashlib
    if hashlib.sha256(text.encode()).hexdigest()!=expected_sha:
        raise ValueError("stale revision")
    first=text.find(old) if old else -1
    if first<0 or text.find(old,first+1)!=-1:
        raise ValueError("ambiguous or absent fragment")
    return text[:first]+new+text[first+len(old):]
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

`hashlib.sha256(text.encode()).hexdigest()` computes the digest of the current text. `text.encode()` turns the string into bytes — UTF-8 by default — because a hash operates on bytes, not characters. `sha256(...)` computes the 256-bit digest, and `.hexdigest()` writes it as 64 hexadecimal characters. The comparison `!= expected_sha` asks whether the current text is the revision the caller claims to have read.

If it differs, the function raises `ValueError("stale revision")` before anything else happens. That is the first guard, and it is checked first for the reason Section 3 gave: there is no point locating a fragment in a version nobody should edit.

`first=text.find(old) if old else -1` locates the fragment. `text.find(old)` returns the position of the first occurrence of `old`, or `-1` if there is none. The conditional `if old else -1` handles the empty string: an empty `old` would match at position 0 in every text, which would make every empty replacement "succeed" by inserting `new` at the start — so the code treats an empty `old` as absent, with `first = -1`, and the next line refuses it.

That is a deliberate choice, and it is worth remembering: **an empty fragment is not a fragment**.

`if first<0 or text.find(old,first+1)!=-1` is the second guard, and it rejects two cases at once. `first<0` means the fragment does not occur at all — absent. `text.find(old,first+1)!=-1` means the fragment occurs again after the first occurrence — ambiguous. Either case raises `ValueError("ambiguous or absent fragment")`. The second `find` starts at `first+1`, one character past the start of the first occurrence, so overlapping occurrences are caught too: in `aaa`, the first `aa` starts at position 0, and the second search from position 1 finds another `aa` at position 1.

Overlapping counts, because replacing the first occurrence of `aa` in `aaa` is just as ambiguous as replacing the first of two separate occurrences.

The last line performs the replacement: `text[:first]+new+text[first+len(old):]`. It takes everything before the occurrence, then `new`, then everything after the occurrence. Here `text[:first]` is the prefix before the fragment, `new` is the replacement text, and `text[first+len(old):]` is the suffix after the fragment. The original string is never modified — the function builds a new string and returns it. That immutability is itself a small safety property: a failed edit leaves the input untouched, and a successful edit leaves the caller's copy of the old version intact for comparison.

### Trying it with the worked example

Run the cases from Section 3 through the function and check that the answers match your hand computation:

```python
import hashlib
sha = lambda s: hashlib.sha256(s.encode()).hexdigest()
assert edit("x=1", sha("x=1"), "1", "2") == "x=2"
```

This assertion is the contract, written as a check. If your implementation in [exercise.py](exercise.py) passes it, it agrees with the hand computation. Run it with `python scripts/check.py 61-guarded-edits --exercise`.

### Trying it with the lab tests

The tests in [test_lab.py](test_lab.py) pin down the three refusal cases, all measured by running the code. The stale case: `edit("x=2", sha("x=1"), "2", "3")` raises `ValueError`, because the text is `x=2` but the expected digest is the digest of `x=1`. The ambiguous case: `edit("aaa", sha("aaa"), "aa", "z")` raises `ValueError`, because `aa` occurs twice.

The empty case: `edit("a", sha("a"), "", "z")` raises `ValueError`, because the empty fragment is treated as absent. And the positive case works on more than one line: editing `"def f():\n    return 1\n"` by replacing `"return 1"` with `"return 2"` returns `'def f():\n    return 2\n'` — the rest of the file is untouched, including the newline at the end.

### How fast is it?

The guard's cost is the cost of one hash plus two substring searches, and it is answered by measurement. A file of 100,001 lines — 400,011 bytes — with a unique target near the end edits in 0.0027 seconds on this machine, hash and replacement together. That is the whole operation: hash 400,011 bytes, find the fragment, build the new string.

At that rate, the guard costs milliseconds on a file of any size an agent is likely to edit, which means there is no performance excuse for skipping it. The expensive part of editing is deciding what to change, not proving what you saw.

One more measured fact, and it is a trap for the unwary: the digest covers the exact bytes, including the trailing newline. The digest of `"x=1"` is `1f206b11...`, and the digest of `"x=1\n"` is `98752ee2...` — different strings, different digests. A caller that reads a file, strips its trailing newline, and then hashes the stripped text will compute a digest that matches nothing, and every edit will be refused as stale. The revision is the exact bytes. Strip nothing, normalize nothing, hash exactly what was read.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A guard that only works on clean edits is a demo. The interesting part of the design is the failure modes, because a real agent meets far more confusing edits in production than clean ones. There are four failure modes in this chapter, and one silent danger outside the code.

**Stale revision.** The file changed since it was read, so the digest differs and the edit raises `ValueError("stale revision")`. That is the correct behavior: the edit was computed against a version that no longer exists, and applying it would risk destroying the change that made it stale. But notice what the caller must do: re-read the file, recompute the digest, and decide again whether the edit still makes sense.

A guard that refuses without a recovery path is a guard that turns every concurrent edit into a dead end. The recovery is re-reading, not retrying blindly — and Section 9 explains why the retry must be a fresh decision, not a mechanical repeat.

**Ambiguous fragment.** The fragment occurs more than once, so the edit raises `ValueError("ambiguous or absent fragment")`. The refusal is correct, because the edit cannot know which occurrence was meant — and guessing wrong means changing the wrong line. The fix is to widen the fragment: include more surrounding context until it occurs exactly once.

A fragment of one line is often ambiguous; a fragment of three lines, with the lines above and below, usually is not. The cost of a wider fragment is that it is more likely to go stale — more lines, more chances that one of them changed — and that trade-off is the caller's to manage.

**Absent fragment.** The fragment occurs zero times, so the edit raises the same error. An absent fragment usually means the file changed in a way the hash did not catch — which should be impossible, because the hash covers the whole file — or, more commonly, that the caller's fragment was wrong from the start: a typo, a line remembered from a different version, a fragment copied from a window that was truncated.

The error message does not distinguish absent from ambiguous, and that is deliberate: in both cases the correct response is the same, which is to stop and re-read.

**Empty fragment.** An empty `old` is treated as absent and refused. That is a design choice, not an accident of the code: an empty fragment matches everywhere, so "replace the empty string" has no well-defined meaning, and any implementation that allowed it would insert text at an arbitrary position. The test in [test_lab.py](test_lab.py) checks this: `edit("a", sha("a"), "", "z")` must raise `ValueError`.

> **Common mistake.** Treating a refused edit as a failure to report. A refusal is the guard working, not the guard breaking. The correct response to "stale revision" is to re-read and decide again — not to retry the same edit, not to bypass the guard, and never to overwrite the file without the check. An edit that bypasses its own guard is an edit that has given up the only proof it had.

**The silent danger: the check-then-write race.** The guard checks the hash, then builds the new string. Between the check and the actual write to disk — which this teaching function does not perform — another writer could change the file. The check and the write are two separate steps, and nothing in this chapter's code makes them one step.

That gap is called a time-of-check/time-of-use race, and it is the reason Section 9 says the teaching guard is not the whole production story. The check catches the common case, where the file changed before the edit was attempted. It does not catch the rare case, where the file changes during the edit.

Production closes that gap with atomic publication and, where it matters, a file lock — and the difference between "usually safe" and "safe" is exactly that gap.

One more detail deserves a second look: the function returns a new string and writes nothing. That means the guard in this chapter proves the version at the moment of the check, and the caller is responsible for everything after — writing the file, handling a write error, confirming the write landed.

A caller that computes the guarded string and then writes it with an unguarded whole-file overwrite has kept the proof and thrown away the protection. The guard must cover the write, not just the computation, or it is a proof about a string that was never published.

<a name="chapter-section-6"></a>

## 6. The hard question: why hash the whole file?

So far we have used the whole-file hash because the code computes it. Now let us ask why the code bothers, because the answer is the difference between a guard that works and a guard that looks like it works.

Consider the cheaper alternative: hash only the target line. The agent read line 1, `x=1`, and wants to change it to `x=2`. Hash line 1, compare, replace. That check is faster — one line instead of the whole file — and it seems to prove exactly what matters: the line being edited has not changed.

It proves the wrong thing. Return to the story from Section 1: the agent read `x=1` on line 1, and a collaborator changed `y=1` to `y=2` on line 5. The target line is unchanged. A line-only hash matches. The edit proceeds — and if the edit is published as a whole-file overwrite based on the version the agent read, the collaborator's change to line 5 is destroyed. The line-only guard saw the line it was asked to check, and it missed the change that mattered, because the change was elsewhere.

The whole-file hash catches it. The digest of the file changed when line 5 changed, even though line 1 did not, so the edit is refused as stale — even though the target line is untouched. That refusal can feel wasteful: the agent's edit and the collaborator's edit touched different lines, and a smarter system could apply both.

But that smarter system is a merge, not a guard, and it is a separate operation with its own rules. The guard's job is to refuse when it cannot prove the file is unchanged, and a line-only hash cannot prove that. The whole-file hash can.

![A line-only hash allows the edit; a whole-file hash refuses it](../../docs/diagrams/textbook/61-line-vs-file-hash.svg)
**Figure 61.3.** A line-only hash sees line 1 unchanged and allows the edit, destroying the collaborator's change to line 5. A whole-file hash refuses, because something changed.

There is a second reason, quieter than the first. The whole-file hash makes the guard **independent of the edit**. The caller does not need to decide which lines matter, which lines the edit touches, or which lines a collaborator might have touched. It hashes the file, compares one string, and the answer is yes or no.

A line-only guard would need the caller to enumerate the relevant lines — and the caller that forgets a line has a guard with a hole in it. The whole-file hash has no such hole, because there is nothing to enumerate. The simplicity is the safety: one digest, one comparison, no list of lines to get wrong.

The counterexample that breaks the whole-file hash is the one Section 5 already named: the check-then-write race. The hash proves the file at the moment of the check. It proves nothing about the moment of the write. A guard that hashes the whole file is still a guard with a gap, and the gap is closed by atomic publication, not by a bigger hash.

The principle generalizes: **a guard proves what it checks, at the moment it checks it, and nothing more**. Know what your guard checks, know when it checks it, and do not claim more than that.

<a name="chapter-section-7"></a>

## 7. From code to the hash

The digest in this chapter is SHA-256, and it is worth understanding what that name promises, because the guard's strength is exactly the strength of the hash.

SHA-256 is a function from arbitrary bytes to a fixed 256-bit value:

$$H: \{0, 1\}^* \to \{0, 1\}^{256}$$

Here $H$ is the hash function, $\{0, 1\}^*$ is the set of all finite bit strings — any input of any length — and $\{0, 1\}^{256}$ is the set of all 256-bit outputs. The output is written as 64 hexadecimal characters, because each hexadecimal character encodes 4 bits and $64 \times 4 = 256$. The digest of `x=1` is 64 characters long for the same reason the digest of a million-line file is 64 characters long: the output length does not depend on the input length.

Three properties make a hash useful as a proof, and SHA-256 is designed to have all three. The first is **determinism**: the same input always produces the same digest, so a digest computed today can be compared with a digest computed tomorrow. The second is **preimage resistance**: given a digest, it is infeasible to find an input that produces it — finding one by brute force takes on the order of $2^{256}$ tries, which is not a number any computer will ever reach.

The third is **collision resistance**: it is infeasible to find two different inputs with the same digest, which takes on the order of $2^{128}$ tries by the birthday bound. Here $2^{256}$ and $2^{128}$ are work factors, not probabilities: they say how many attempts an attacker would need, not how likely one attempt is to succeed.

The avalanche property from Section 3 is a consequence of the design, not a separate feature: changing one input bit changes about half the output bits, unpredictably. Measured on the two digests in Section 3, one changed character in the input — `1` to `2` — changed 60 of the 64 hexadecimal characters, which is close to the expected fraction.

That is why the digest is a proof rather than a summary: a summary preserves the shape of the input, so a small change makes a small difference; a hash destroys the shape, so a small change makes an unpredictable difference, and the only way to produce the right digest is to have the right input.

Now the number that matters for the guard: how likely is an accidental collision — two different revisions with the same digest, with no attacker involved? The birthday approximation says that among $k$ revisions, the collision probability is approximately:

$$P(\text{collision}) \approx \frac{k^2}{2^{257}}$$

Here $P(\text{collision})$ is the probability that some pair of the $k$ revisions shares a digest, $k$ is the number of revisions, and $2^{257}$ is twice the size of the digest space — the factor of 2 comes from the birthday calculation. For a million revisions, $k = 10^6$, so $k^2 = 10^{12}$, and $2^{257} \approx 2.3 \times 10^{77}$, which gives $P \approx \frac{10^{12}}{2.3 \times 10^{77}} \approx 4 \times 10^{-66}$.

Here $10^{12}$ is the number of pairs among a million revisions, $2.3 \times 10^{77}$ is the size of the digest space doubled, and $4 \times 10^{-66}$ is the resulting probability. That number is so small that it is not a risk to manage. It is a risk to ignore, and to say so plainly: the guard will not fail by accidental collision.

It will fail by a stale read, an ambiguous fragment, or a race — the failure modes in Section 5 — and those are the ones to design for.

<a name="chapter-section-8"></a>

## 8. The mathematics of optimistic concurrency

Everything so far has been about one edit. Now step back and ask what happens when many edits happen over time, because the guard's value is decided by the pattern, not by the single case.

The guard is optimistic: it assumes the file has not changed since the read, and it checks that assumption at write time. Optimism wins when conflicts are rare, and the arithmetic of "rare" is worth writing down. Suppose edits arrive at a rate where each edit's read-to-write window — the time between reading the file and attempting the edit — overlaps another writer's edit with probability $q$.

Here $q$ is the probability that a given edit attempt finds the file changed, and it depends on how many writers there are and how long each edit takes. If $q$ is small, most attempts succeed on the first try. If an attempt fails, the caller re-reads and retries, and each retry succeeds with the same probability $1 - q$, assuming retries are independent. The expected number of attempts is then:

$$E[\text{attempts}] = \frac{1}{1 - q}$$

Here $E[\text{attempts}]$ is the expected number of tries before one succeeds, and $q$ is the conflict probability per attempt. For $q = 0.1$ — one edit in ten conflicts — the expected number of attempts is $\frac{1}{0.9} \approx 1.11$, barely more than one. For $q = 0.5$, it is $\frac{1}{0.5} = 2$.

For $q = 0.9$, it is $\frac{1}{0.1} = 10$, and optimism has stopped paying: the caller spends most of its time retrying. That is the boundary where a lock — pessimistic concurrency, where the file is held while editing — becomes the better design. The guard does not tell you where the boundary is. The measured conflict rate does, and a system that never measures it is guessing.

The cost side of the arithmetic is the hash. Hashing is linear in the file size: doubling the file roughly doubles the hash time, because the hash processes each byte once. Measured in Section 4, hashing plus editing 400,011 bytes took 0.0027 seconds — about 148 million bytes per second on this machine.

The substring searches are linear in the worst case as well, and the string construction copies the file once. The whole operation is $O(n)$, where $n$ is the file size in bytes and $O(n)$ means the cost grows in proportion to $n$. That linearity is the reason the guard is affordable: it costs one pass over the file, and one pass over a file the agent was going to read anyway is not a cost worth arguing about.

![Expected attempts 1/(1-q) bending upward with conflict probability](../../docs/diagrams/textbook/61-retry-curve.svg)
**Figure 61.4.** Expected attempts $1/(1-q)$: 1.11 at $q = 0.1$, 2 at $q = 0.5$, 10 at $q = 0.9$. Past the steep part, a lock beats optimism.

There is a second cost, quieter than the first: the cost of a refused edit. A refusal is cheap in computation — one hash, no write — and expensive in time, because the caller must re-read, re-decide, and retry. That cost is paid in the caller's reasoning, not in the function's runtime, which is why it does not show up in a timing measurement.

A system with a high conflict rate pays it often, and the payment is measured in model calls and latency, not in milliseconds. Optimism is cheap when conflicts are rare and expensive when they are common, and the only number that decides which world you are in is $q$.

<a name="chapter-section-9"></a>

## 9. The cost of guarding, and where the guard ends

Section 8 priced one edit. Now price the pipeline around it, because a guard that only covers the computation is a guard with a hole in it — and the hole is the write.

The full pipeline has four steps, in order. First, **read** the current file and record its digest. Second, **decide** what to change, based on the lines that were read. Third, **guard**: compute the edit against the recorded digest, and refuse if the file changed. Fourth, **publish**: write the new content so that a reader never sees a half-written file.

The teaching function in this chapter does the third step only. It takes the text and the digest as arguments, returns a new string, and writes nothing. The caller owns the other three steps, and the caller that skips the fourth step has a guard that proves the version and a write that can still corrupt the file.

Publication must be atomic, and the standard mechanism is write-then-rename: write the new content to a temporary file in the same directory, flush it to disk, then rename the temporary file over the original. The rename is atomic on most file systems — a reader sees either the old file or the new file, never a mixture.

Here "atomic" means the rename itself cannot be observed halfway through, and "same directory" matters because a rename across file systems is a copy, not an atomic operation. That mechanism closes the partial-write hole: a crash during the write leaves the temporary file behind and the original untouched.

But atomic publication does not close the check-then-write race from Section 5. Between the guard's check and the rename, another writer can still publish a different version, and the rename will overwrite it silently. Closing that gap needs a lock: hold an exclusive lock on the file from the read through the rename, so no other writer can publish in between.

The lock is the pessimistic half of the design, and it costs coordination — waiting, timeouts, deadlocks — which is why the teaching guard does not use one. The honest summary is one paragraph: the hash proves the version at check time, the rename proves the write is whole, and only a lock proves that nothing changed between the two.

This chapter gives you the first two. Production adds the third where it matters, and says so where it does not.

Notice the pattern across Sections 8 and 9. Both are the same kind of argument: a mechanism that looks like a guarantee — the hash, the atomic rename — turns out to cover one step, and the cost of covering the next step is a different mechanism with its own trade-offs. That is what concurrency engineering is: a stack of narrow guarantees, each honest about what it covers, and no single one pretending to cover everything.

<a name="chapter-section-10"></a>

## 10. Guarded edits, blind replace, and three-way merge

Three ways to change a file sit on the same spectrum, and choosing between them is easier once you have seen the guard working. They differ in one thing: what they do when the file has changed since it was read.

A **blind replace** finds the fragment and replaces it, with no version check. It is simple, it never refuses, and it is the right choice when the caller owns the file exclusively — a generated file, a scratch file, a file no one else touches. Its weakness is the one from Section 1: when someone else has changed the file, the blind replace destroys their change and reports success. It is fast, and it is wrong exactly when being wrong is expensive.

A **guarded edit** checks the digest and the fragment, and refuses when either fails. It is the right choice when the caller shares the file with others and conflicts are rare — the common case for an agent editing a codebase. Its weakness is the one Section 5 named: it refuses even when the conflicting change touched a different line, and the caller must re-read and decide again. The refusal is the price of the proof.

A **three-way merge** takes the original version, the caller's edited version, and the current version, and combines the changes line by line. It is the right choice when conflicts are common and the changes touch different lines — the case where the guard refuses wastefully. Its weakness is that it is a separate mechanism with its own failure modes: when two changes touch the same lines, the merge conflicts, and a human must resolve it.

A merge is not a guard. It is a different operation that answers a different question: not "is the file unchanged", but "can these two changes coexist".

These three compose. Use the guarded edit as the default, fall back to a merge when the guard refuses and the changes are independent, and use a blind replace only when the caller owns the file. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Start with the guarded edit. If it refuses, re-read and decide again — do not bypass it. Reach for a merge only when refusals are frequent and the changes are independent. Never use a blind replace on a file someone else can change.

The common failure is the reverse: bypassing the guard because it refused once, and concluding that "the guard gets in the way". The guard refused because the file changed. The refusal is information, not obstruction, and the correct response to information is a fresh decision, not a louder write.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real work.

> **Misunderstanding 1 — "The hash is a password."** No. The hash is a fingerprint, not a secret. It is computed from public content, it is compared in the open, and knowing it gives an attacker nothing — the content it fingerprints is the file itself. Treating a digest as a secret is a confusion between integrity and confidentiality.

> **Misunderstanding 2 — "A matching hash proves nothing changed."** Almost. A matching hash proves nothing changed, except for a collision — and Section 7 computed that probability at about $4 \times 10^{-66}$ for a million revisions. The honest statement is "nothing changed, up to a collision probability so small it is not a risk to manage". The qualifier is real, and it is negligible, and both halves of that sentence matter.

> **Misunderstanding 3 — "A refused edit is a failure."** No. A refused edit is the guard working. The failure would be an edit applied to the wrong version. The correct response to a refusal is to re-read and decide again, not to report the guard as broken.

> **Misunderstanding 4 — "Hashing one line is enough."** No. A line-only hash misses a collaborator's change elsewhere in the file, and a whole-file overwrite based on a stale read destroys it. The guard must hash the whole file, because the overwrite replaces the whole file. Section 6 proved this with the counterexample.

> **Misunderstanding 5 — "The guard makes the edit safe."** Not by itself. The guard proves the version at check time. It does not make the write atomic, and it does not close the check-then-write race. Safety is the stack — hash, atomic rename, and a lock where it matters — and the guard is one layer of it, not the whole stack.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of checking the guard before trusting the edit.

### Q1 · Beginner: trace the guard

**Question.** The file contains `"x=1"`. The expected digest is the digest of `"x=1"`. Trace `edit("x=1", sha("x=1"), "1", "2")` step by step: what does each check do, and what is returned? Here `sha` is the SHA-256 hex digest function.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** First the hash check: the digest of the current text `"x=1"` equals the expected digest, so the revision is fresh and the function continues. Then the fragment search: `"1"` occurs once, at position 2, so `first = 2`. Then the ambiguity check: searching from position 3 finds no further `"1"`, so the fragment is unambiguous. Then the replacement: `text[:2]` is `"x="`, `new` is `"2"`, and `text[3:]` is `""`, so the result is `"x=" + "2" + "" = "x=2"`. The original string is untouched.

**Answer.** `"x=2"`.

**What this teaches.** The guard is three checks in a fixed order — version, presence, uniqueness — and the replacement is the last line, not the first. If you got a different answer, check the order: a function that searches before hashing does work on a stale version, and a function that replaces before checking uniqueness can change the wrong occurrence.

</details>

### Q2 · Calculation: the avalanche

**Question.** The digest of `"x=1"` and the digest of `"x=2"` differ in 60 of their 64 hexadecimal characters. What fraction is that, and what does it say about the hash? Here each hexadecimal character encodes 4 bits of the 256-bit digest.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The fraction is $\frac{60}{64} = 0.9375$, or 93.75 percent of the characters. One input character changed — `1` to `2` — and nearly every output character changed. That is the avalanche property: a small change in the input produces an unpredictable, widespread change in the output, close to the expected fraction of about half the bits.

A hash that changed only one output character for one input character would be a summary, not a proof — and a summary can be forged by changing the input a little at a time.

**Answer.** $\frac{60}{64} = 0.9375$, about 93.75 percent. The hash avalanches: one changed input character changes nearly every output character.

**What this teaches.** The avalanche is what makes the digest a proof. If a small input change made a small output change, an attacker — or a careless caller — could nudge the file toward a target digest. Because the output changes unpredictably, the only way to produce the right digest is to have the right input.

</details>

### Q3 · Coding: implement and test the guard

**Question.** Implement `edit(text, expected_sha, old, new)` and add tests for a successful edit, a stale revision, and an ambiguous fragment.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The reference implementation is in [solution.py](solution.py): hash the text and compare, find the fragment, reject it when absent or repeated, splice in the replacement. The tests in [test_lab.py](test_lab.py) check the successful edit — `edit("x=1", sha("x=1"), "1", "2")` must return `"x=2"` — and the three refusals: stale, ambiguous, and empty. Add a fourth test of your own: an absent fragment must raise, because a fragment that occurs zero times is as uneditable as one that occurs twice.

```python
def test_absent(self):
    import hashlib
    sha = lambda s: hashlib.sha256(s.encode()).hexdigest()
    with self.assertRaises(ValueError):
        edit("x=1", sha("x=1"), "9", "2")
```

**What this teaches.** The absent test is the test that distinguishes a guard from a blind replace. A blind replace of a missing fragment would silently return the text unchanged — or insert the replacement somewhere arbitrary — and report success. The guard refuses, and the refusal is the evidence that the fragment was checked at all.

</details>

### Q4 · Intermediate: collision probability

**Question.** Among a million revisions, what is the approximate probability that some pair shares a SHA-256 digest? Use $P \approx \frac{k^2}{2^{257}}$. Here $k$ is the number of revisions and $2^{257}$ is twice the digest space.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** With $k = 10^6$, $k^2 = 10^{12}$. The digest space doubled is $2^{257} \approx 2.3 \times 10^{77}$. So $P \approx \frac{10^{12}}{2.3 \times 10^{77}} \approx 4 \times 10^{-66}$. That is 4 in $10^{66}$ — a probability so small that it is not a risk to manage. For comparison, a million revisions is already far more than any single file will ever have.

**Answer.** About $4 \times 10^{-66}$.

**What this teaches.** The collision probability is negligible, and saying so plainly is part of using the guard honestly. The guard's real failure modes are stale reads, ambiguous fragments, and races — the ones in Section 5 — and those are the ones worth designing for. Worrying about a $10^{-66}$ collision while ignoring a race is worrying about the wrong risk.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that guarded edits actually prevent lost updates, rather than merely refusing more often?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Simulate two editors working on the same file, with a scripted interleaving: editor A reads, editor B writes, editor A attempts its edit. Run the same interleaving three ways: blind replace, guarded edit, and three-way merge. Record, per interleaving: whether any change was lost, whether the edit was refused, and whether the final file contains both changes.

Then vary the pattern — changes to the same line, changes to different lines, changes to the same fragment — and repeat. The guarded edit should lose nothing and refuse exactly when the file changed; the merge should lose nothing and refuse only when the changes touch the same lines; the blind replace should lose the earlier change whenever the later write is a whole-file overwrite.

If the guarded edit loses a change, say so in the report: the guard is only as strong as the write it protects, and a guarded computation followed by an unguarded write is not a guarded edit.

**Limits.** A simulation establishes mechanism behavior, not production performance. It has no real file system, no crash during the write, no lock contention, and no network delay between the check and the write. A real system has all four, and any of them can dominate the effect of the guard. State these limits in the report, alongside the results, and do not present toy numbers as evidence about production concurrency.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

A guarded edit is an edit with a proof: it hashes the current file and compares the digest with the version the agent read, and it refuses with `ValueError("stale revision")` when they differ, before anything is written. It then requires the fragment to occur exactly once — absent and ambiguous fragments both raise `ValueError("ambiguous or absent fragment")` — so the replacement cannot land in the wrong place, and it returns a new string, leaving the original untouched.

The hash covers the whole file, not just the target line, because a collaborator's change elsewhere is exactly what a whole-file overwrite would destroy, and the digest of `x=1` differs from the digest of `x=2` in 60 of 64 characters — the avalanche that makes the digest a proof. Accidental collisions are negligible, about $4 \times 10^{-66}$ for a million revisions, so the real risks are stale reads, ambiguous fragments, and the check-then-write race.

And the guard is one layer of a stack, not the whole stack: it proves the version at check time, atomic rename proves the write is whole, and only a lock proves nothing changed between the two.

**Self-check.** Can you trace the three checks in order and explain why the hash comes first? Can you compute the collision probability for a million revisions and say why it is negligible? Can you explain why a line-only hash misses the collaborator's change, and what closes the check-then-write race?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 61-guarded-edits --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into atomic publication, three-way merge, and a simulated two-editor experiment. Lesson 62 turns from editing code to measuring models — the point where the proof is about a number, not a file.
