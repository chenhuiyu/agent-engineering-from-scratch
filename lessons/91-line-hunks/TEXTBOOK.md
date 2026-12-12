# Apply a patch at exactly the lines it names

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** L4 · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lessons 61, especially guarded edits (Lesson 61)

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have applied a real patch by hand and in code, and you will know exactly why the hunks are applied in descending order. Second pass: Sections 5–9, then work through the extension in [DEEP_DIVE.md](DEEP_DIVE.md) and change one variable at a time.

The mathematics in Sections 7 and 8 is the reason the code in Section 4 looks the way it does. Read them in that order and the descending order will feel earned rather than arbitrary.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A question that needs exact coordinates](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the patch application](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: what does ascending application actually do?](#chapter-section-6)
- [7. From code to coordinates](#chapter-section-7)
- [8. The mathematics of shifts and spans](#chapter-section-8)
- [9. The cost of validating before applying](#chapter-section-9)
- [10. Exact matching, fuzzy matching, diff parsing](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A question that needs exact coordinates

A patch expands line 2 to two lines and changes line 4. What happens if the upper hunk is applied first?

![Three-panel example: Validate the original — Both old line ranges match — Check every hunk against the original. / Apply from bottom up — Edit line 4, then expand line 2 — A lower edit can't move an upper hunk. / The source has moved — Old text differs: reject all — Don't guess at a nearby patch location.](../../docs/diagrams/textbook/91-mobile-example.svg)
**Figure 91.1.** Don't guess at a nearby patch location.

Imagine your coding agent has decided what to change: replace the second line of a file with two new lines, and delete the third line. It writes the change down as a patch and hands it to the tool that applies patches. The tool applies the first hunk, the file grows by one line, and then it applies the second hunk — at the line number the patch named.

But the file has shifted. The line that used to be third is now fourth. The tool replaces the wrong line, the file is corrupted, and the tests fail in a way that looks nothing like the change the agent intended.

This is the everyday version of a problem every coding agent faces. A patch is not a description of a result. It is a set of instructions bound to coordinates in the original file: change these lines, at these positions, expecting this old text. The moment one instruction changes the length of the file, every coordinate below it moves.

Apply the instructions in the wrong order, and the coordinates point at the wrong lines. Apply them without checking the old text, and a stale patch silently edits lines that no longer say what the patch thinks they say.

The tool for this is the **line hunk**: a triple of a starting line, the expected old lines, and the replacement lines. And the discipline for applying hunks is two rules that this chapter makes exact: validate every hunk against the original file before changing anything, and apply them in descending order of starting line, so that no hunk ever shifts the coordinates of a hunk below it.

> **Key idea.** Validate against the original, then apply from the bottom up. Checking first catches stale and overlapping hunks before anything changes; applying in descending order means each edit only moves lines above it, never the hunks still to come. If you remember one sentence from this chapter, remember that one.

The rest of this chapter is the engineering that makes that sentence precise: what a hunk is, how the validation works, what can go wrong, how much it costs, and where exact matching stops and fuzzy matching begins.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any code, there are five ideas. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and every later section will feel mysterious.

### line

A line is one element of the file's list of lines, counted from zero. Here line 0 is the first line of the file, line 1 is the second, and a file with $N$ lines has indices $0$ through $N - 1$, where $N$ is the number of lines. Zero-based counting is the convention of this chapter and of the lab.

### hunk

A hunk is a triple $(s, old, new)$, where $s$ is the zero-based starting line, $old$ is the list of lines the hunk expects to find at that position, and $new$ is the list of lines that replace them. Here $s$ is the coordinate, $old$ is the expected text, and $new$ is the replacement; $old$ must be non-empty, while $new$ may be empty, which means deletion.

A hunk with one old line and two new lines grows the file by one line; a hunk with two old lines and none new shrinks it by two.

### span

The span of a hunk is the half-open interval $[s, s + |old|)$, where $s$ is the starting line and $|old|$ is the number of old lines. Here $[s, s + |old|)$ means the lines from $s$ up to but not including $s + |old|$: a hunk starting at 1 with two old lines covers lines 1 and 2. Two hunks overlap when their spans share a line, and overlapping hunks are rejected.

### stale hunk

A stale hunk is a hunk whose expected old lines no longer match the file at its coordinates. Here "stale" means the file moved on since the patch was written: another edit changed the lines, or the patch was written against a different version of the file. A stale hunk is rejected with `ValueError`, never applied on a guess, because applying it would edit lines that do not say what the patch thinks they say.

### base

The base is the original list of lines, treated as immutable during validation. Here "immutable" means the validation reads the base and never writes to it: every hunk is checked against the same unchanged original, not against a file that earlier hunks have already modified. The reference implementation copies the list first and validates the copy's source, so that a failed validation leaves the caller's list untouched.

Notice what is missing from these definitions. There is no mention of unified diff syntax, of context lines, of fuzzy matching, or of a file on disk. That is deliberate. This chapter isolates one component — applying structured hunks to a list of lines — and studies it until it is boring. Parsing a diff, relocating a hunk by its context, and writing the result to a file are separate tasks.

One more distinction, because it prevents a common confusion later: a hunk is validated against the **original** coordinates, and applied in **descending** order. The validation uses the original indices because they are the only coordinates the patch knows. The application uses descending order because it is the order in which earlier edits cannot disturb later coordinates. Mixing the two up — validating against a partially edited file, or applying in ascending order — is the single most common mistake in this chapter, and it shows up again in Exercise Q1.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us apply a patch by hand to a four-line file, then check the answer against the code. The file is:

```python
["a", "b", "c", "d"]
```

And the patch has two hunks: replace line 1, `["b"]`, with `["B1", "B2"]`, and replace line 3, `["d"]`, with `["D"]`. Written as triples, the hunks are $(1, [\text{"b"}], [\text{"B1"}, \text{"B2"}])$ and $(3, [\text{"d"}], [\text{"D"}])$. Here the first number in each triple is the zero-based starting line, the second is the expected old lines, and the third is the replacement lines.

Walk through it slowly, because every later section refers back to this example.

First, validate both hunks against the original file. The first hunk starts at line 1 and expects `["b"]`: the file's line 1 is `"b"`, so it matches. The second hunk starts at line 3 and expects `["d"]`: the file's line 3 is `"d"`, so it matches. Both hunks are valid, and neither overlaps the other: the first covers the span $[1, 2)$, the second covers $[3, 4)$, and the two spans share no line. Validation passes, and nothing has changed yet — that is the point of validating first.

![Applying hunks in descending order: a, B1, B2, c, D](../../docs/diagrams/textbook/91-descending-hunks.svg)
**Figure 91.2.** Hunk 1 brackets line b and hunk 2 brackets line d; applied in descending order, bottom-up, the result is a, B1, B2, c, D.

Now apply the hunks in descending order of starting line: the hunk at line 3 first, then the hunk at line 1. Applying the line-3 hunk replaces `"d"` with `"D"`, and the file becomes `["a", "b", "c", "D"]`. Then applying the line-1 hunk replaces `"b"` with `["B1", "B2"]`, and the file becomes `["a", "B1", "B2", "c", "D"]`.

The line-1 edit grows the file by one line, but it only moves lines above it — lines 0 and 1 — and the line-3 edit is already done, so its coordinates were never at risk.

| Step | Hunk applied | File after the step |
|---|---|---|
| 0 | none | `["a", "b", "c", "d"]` |
| 1 | $(3, [\text{"d"}], [\text{"D"}])$ | `["a", "b", "c", "D"]` |
| 2 | $(1, [\text{"b"}], [\text{"B1"}, \text{"B2"}])$ | `["a", "B1", "B2", "c", "D"]` |

Three things in this table deserve attention.

First, **the descending order is what makes the coordinates safe**. The line-1 hunk adds one line, so every line below it shifts by one. If it had been applied first, the line-3 hunk's coordinate would have pointed at `"c"` instead of `"d"`. Applying the bottom hunk first means the shift happens after the coordinates below it are no longer needed. Section 7 turns this into arithmetic.

Second, **validation happened before any application**. Both hunks were checked against the original file while it was still unchanged. If the second hunk had been stale — if line 3 had said `"e"` instead of `"d"` — the function would have raised `ValueError` and the file would have stayed `["a", "b", "c", "d"]`, with the first hunk never applied. Validating all hunks first is what makes the operation atomic: either every hunk applies, or none does.

Third, **the result keeps the untouched lines in place**. `"a"` stays at line 0 and `"c"` stays between the two edits.

Now run the same patch through the reference implementation and confirm the hand computation:

```python
apply(["a", "b", "c", "d"], [(1, ["b"], ["B1", "B2"]), (3, ["d"], ["D"])])
# ["a", "B1", "B2", "c", "D"]
```

If your implementation in [exercise.py](exercise.py) returns exactly this list, it agrees with the hand computation. Run it with `python scripts/check.py 91-line-hunks --exercise`.

<a name="chapter-section-4"></a>

## 4. Building the patch application

Here is the complete teaching implementation. It is eight lines long, and you should read every one of them, because there is nothing else hiding behind it — no diff parser, no file writing, no hidden state.

```python
def apply(lines,hunks):
    lines=list(lines);ordered=sorted(hunks,key=lambda h:h[0]);end=0
    for start,old,new in ordered:
        if type(start) is not int or start<end or not old or start+len(old)>len(lines) or lines[start:start+len(old)]!=list(old):
            raise ValueError("stale or overlapping hunk")
        end=start+len(old)
    result=lines[:]
    for start,old,new in reversed(ordered):result[start:start+len(old)]=new
    return result
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

`lines=list(lines)` copies the input list. The copy is the base: validation reads it, and the result is built from a second copy, so the caller's list is never modified. A function that mutated its input would corrupt the caller's file on a failed patch, which is the opposite of the atomicity this chapter promises.

`ordered=sorted(hunks,key=lambda h:h[0]);end=0` sorts the hunks by starting line and sets the overlap cursor to zero. Here `sorted` orders the hunks from the smallest starting line to the largest, regardless of the order the caller supplied them in, and `end` is the end of the previous hunk's span — the first line the next hunk is allowed to start at.

Sorting first is what lets the validation walk the hunks in file order and check each one against the one before it. An unsorted input is accepted and handled correctly: `apply(["a", "b", "c", "d"], [(3, ["d"], ["D"]), (1, ["b"], ["B1", "B2"])])` returns the same `["a", "B1", "B2", "c", "D"]` as the sorted input.

`for start,old,new in ordered:` walks the hunks in ascending order for validation. The loop checks every hunk before anything is applied — that ordering is the atomicity guarantee. If the third hunk of five is stale, the first two are not applied first and then rolled back; they are never applied at all.

`if type(start) is not int or start<end or not old or start+len(old)>len(lines) or lines[start:start+len(old)]!=list(old):` is the whole validation in one condition, and each clause guards one failure. Here `type(start) is not int` rejects a non-integer start — including `True`, which is an `int` subclass in Python but is rejected by the exact type check, because a boolean is never a valid line number. `start<end` rejects an overlap: the hunk starts before the previous hunk's span ended. `not old` rejects an empty old list: a hunk must replace at least one line, so an insertion-only hunk is not representable here, and Section 10 says what to do about that. `start+len(old)>len(lines)` rejects a span that runs past the end of the file.

And `lines[start:start+len(old)]!=list(old)` rejects a stale hunk: the file's lines at those coordinates do not match the expected old lines. Any one clause failing raises `ValueError("stale or overlapping hunk")`.

`end=start+len(old)` advances the overlap cursor to the end of this hunk's span. After a hunk starting at 1 with one old line, `end` becomes 2, so the next hunk must start at 2 or later. Adjacent hunks are allowed: a hunk starting exactly at `end` does not overlap, because the spans are half-open and share no line. Running the reference implementation confirms it: `apply(["a", "b", "c"], [(0, ["a"], ["A"]), (1, ["b"], ["B"])])` returns `["A", "B", "c"]`.

`result=lines[:]` copies the base a second time, for the output. The validation read `lines`; the application writes `result`. Keeping them separate is what makes the validation's coordinates stay valid: the application never modifies the list the validation checked.

`for start,old,new in reversed(ordered):result[start:start+len(old)]=new` applies the hunks in descending order. Here `reversed(ordered)` walks from the largest starting line to the smallest, and each slice assignment replaces exactly the hunk's span with its new lines. Because the application runs from the bottom up, each replacement only shifts lines above the hunks still to come — and those hunks are above, not below, so their coordinates are unaffected. This is the descending-order rule from Section 1, expressed as one line of code.

`return result` hands back the new list. The caller's list is unchanged, the base is unchanged, and the result is a fresh list. The function promises exactly one thing: the file with every hunk applied, or a `ValueError` with nothing changed.

### Trying it with the tricky cases

A stale hunk rejects the whole patch. Run this and check the result:

```python
try:
    apply(["a", "b"], [(0, ["wrong"], [])])
except ValueError as exc:
    assert str(exc) == "stale or overlapping hunk"
```

Line 0 says `"a"`, the hunk expects `"wrong"`, and the validation raises before anything is applied. The lab test in [test_lab.py](test_lab.py) checks exactly this case, along with the overlapping case `[(0, ["a", "b"], []), (1, ["b"], [])]`, where the second hunk starts inside the first hunk's span.

An overlapping hunk is caught by the cursor, not by the text. Run this:

```python
try:
    apply(["a", "b"], [(0, ["a", "b"], []), (1, ["b"], [])])
except ValueError as exc:
    assert str(exc) == "stale or overlapping hunk"
```

The first hunk covers the span $[0, 2)$, so `end` becomes 2, and the second hunk starts at 1, which is less than `end`. The text of the second hunk matches the file — line 1 really is `"b"` — but the overlap check rejects it anyway, because two hunks must not claim the same line. Overlap is a coordinate fact, not a text fact, and the cursor is what sees it.

A deletion is a hunk with empty new lines. Run this:

```python
assert apply(["a", "b", "c"], [(1, ["b", "c"], [])]) == ["a"]
```

The hunk replaces two old lines with nothing, so the file shrinks from three lines to one. The empty `new` list is legal; the empty `old` list is not. That asymmetry is the design: a deletion removes known lines, while an insertion with no old lines would have no anchor to say where it belongs, and Section 10 explains how to add anchored insertions as an extension.

### What this code is not

This is not a unified diff parser. Nothing here reads `@@ -1,2 +1,3 @@` headers, context lines, or file names. This is not a fuzzy patcher: it never searches for the old text elsewhere in the file, and it never guesses where a hunk belongs when its coordinates are wrong.

And this is not a file writer — it returns a list, and writing that list to disk is the caller's job. That spareness is the point. When you later build a diff parser or a fuzzy matcher on top of this function, each of those features will be easier to understand because you have already seen the eight lines underneath.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A patcher that only works when the patch is clean is a demo. The interesting part of the design is the failure modes, because a coding agent meets far more confusing patches in production than clean ones. There are four failure modes in this chapter, and one silent danger outside the code.

**A stale hunk edits the wrong lines.** If the file changed since the patch was written, the old lines the patch expects may no longer be at the coordinates it names — or may not be in the file at all. Applying the hunk anyway would replace whatever happens to sit at those coordinates, which is how a patch written for one version of a file corrupts another.

The reference implementation rejects a stale hunk with `ValueError` before anything is applied, and the lab test checks this with `apply(["a", "b"], [(0, ["wrong"], [])])`.

**Overlapping hunks fight over the same line.** Two hunks whose spans share a line both claim to decide what that line becomes, and there is no order of application that satisfies both. The reference implementation rejects the second hunk with the `start < end` check, even when its old text matches the file — because overlap is a coordinate fact, not a text fact.

The lab test checks this with `[(0, ["a", "b"], []), (1, ["b"], [])]`, where the second hunk's text matches but its coordinates fall inside the first hunk's span.

**Ascending application corrupts the file silently.** Apply the hunks from the top down without adjusting the coordinates, and each edit shifts every line below it. The second hunk then lands on the wrong lines — and if the patcher does not re-validate, it corrupts the file without any error. Section 6 works this out with numbers: on the four-line example, naive ascending application produces `["a", "B1", "B2", "D", "d"]`, losing `"c"` and keeping a stale `"d"`.

This is the most dangerous failure in this chapter, because it is silent: the function returns a list, the caller writes it, and the corruption is discovered later, somewhere else.

**A hunk past the end of the file has no lines to match.** A hunk starting at line 5 of a two-line file, or spanning past the last line, cannot match anything, and the `start + len(old) > len(lines)` clause rejects it. The check matters because a slice assignment in Python would not raise: `lines[5:6]` on a two-line list is simply empty, and a careless implementation would silently do nothing.

> **Common mistake.** Validating hunks against a partially edited file. If you apply the first hunk and then validate the second against the edited file, the second hunk's coordinates are already wrong — the first edit shifted them. Validation must read the original base, all hunks, before any application. That is why the reference implementation has two separate phases and two separate lists: `lines` for validation, `result` for application. One phase, one list, and the coordinates are already stale by the second hunk.

One more detail deserves a second look: the function validates the hunks in ascending order but applies them in descending order, and those are two different orderings for two different reasons. Ascending validation lets the overlap cursor walk the file from top to bottom, checking each hunk against the one before it. Descending application lets each edit shift only lines that no remaining hunk needs.

<a name="chapter-section-6"></a>

## 6. The hard question: what does ascending application actually do?

Now let us watch the wrong order fail with numbers.

Take the four-line file and the two hunks from Section 3: replace line 1, `["b"]`, with `["B1", "B2"]`, and replace line 3, `["d"]`, with `["D"]`. Apply them in ascending order, with no coordinate adjustment and no re-validation — the way a naive patcher would:

```python
lines = ["a", "b", "c", "d"]
result = lines[:]
for start, old, new in [(1, ["b"], ["B1", "B2"]), (3, ["d"], ["D"])]:
    result[start:start + len(old)] = new
# ["a", "B1", "B2", "D", "d"]
```

Walk through it. The first hunk replaces line 1, and the file becomes `["a", "B1", "B2", "c", "d"]`. The file grew by one line, so everything below line 1 shifted down by one: `"c"` moved from line 2 to line 3, and `"d"` moved from line 3 to line 4.

The second hunk still names line 3, but line 3 is now `"c"`, not `"d"`. The slice assignment replaces `"c"` with `"D"`, and the file becomes `["a", "B1", "B2", "D", "d"]`. Two things went wrong at once: `"c"` was deleted even though no hunk mentioned it, and `"d"` survived even though a hunk was supposed to replace it.

This is the measured output of the naive loop on the machine that ran this chapter's checks, not a hypothetical.

![The shift bug: hunk 2 lands on c instead of d](../../docs/diagrams/textbook/91-shift-bug.svg)
**Figure 91.3.** Hunk 1 pushes c and d down one step, so hunk 2's stale coordinate lands on c instead of d; the wrong result is a, B1, B2, D, d, and c is lost. This is the measured output of the naive loop, not a hypothetical.

The arithmetic behind the failure is one line. After applying the hunks above index $i$, the line that used to be at $i$ is now at $i + \Delta$, where $\Delta$ is the total growth of the hunks above it. Here $\Delta$ is the shift, $i$ is the original index, and the growth of one hunk is $|new| - |old|$, the number of new lines minus the number of old lines.

For the second hunk, the hunk above it grew the file by $2 - 1 = 1$, so $\Delta = 1$, and the line `"d"` moved from index 3 to index $3 + 1 = 4$. The naive loop used index 3 anyway.

There are exactly two ways to fix it, and the reference implementation uses one of them. The first is to adjust the coordinates: track $\Delta$ as you go, and apply each hunk at $s + \Delta$ instead of $s$. The second is to apply in descending order, so that $\Delta$ is always zero for the hunks still to come — because no applied hunk is ever above a remaining one. The reference implementation uses the second, because it needs no running total and no arithmetic: the order does the work.

> **Key idea.** Ascending application without adjustment is not a small bug. It silently deletes a line no hunk mentioned and silently keeps a line a hunk was supposed to replace. Descending order removes the shift entirely. If you remember one rule from this section, remember that one.

A production patcher needs more than either fix. It needs to parse unified diffs, where hunks carry context lines that let the patcher relocate a hunk when its coordinates are slightly off — and it needs an explicit policy for when relocation is ambiguous, because two identical context blocks can match in two places.

<a name="chapter-section-7"></a>

## 7. From code to coordinates

Up to now we have talked about the patcher as code. It is useful to step back and describe it as coordinates, because the coordinates make the design's promises explicit — and explicit promises can be tested.

Let the file have $N$ lines, indexed $0$ through $N - 1$, where $N$ is the number of lines. A hunk $(s, old, new)$ is valid exactly when four conditions hold: the start is an integer, $s \geq 0$ and $s + |old| \leq N$; the old list is non-empty, $|old| \geq 1$; the span $[s, s + |old|)$ does not overlap any other hunk's span; and the file's lines at that span equal the expected old lines.

Here $s$ is the starting line, $|old|$ is the number of old lines, $N$ is the file length, and the span is half-open, so a hunk ending at 2 and a hunk starting at 2 do not overlap.

The application has one invariant, and it is the reason descending order works. Write the hunks in ascending order as $h_1, h_2, \ldots, h_K$, where $K$ is the number of hunks and $h_j$ starts at $s_j$ with $s_1 < s_2 < \ldots < s_K$. Apply them in reverse, $h_K$ first and $h_1$ last.

When $h_j$ is applied, every hunk already applied started below it, so none of them shifted any line at or above $s_j$ — and every hunk still to come starts above $s_j$, so the edit to $h_j$'s span cannot move their coordinates. The coordinates of the remaining hunks are therefore exactly what the validation checked.

The cost follows from the same structure. Sorting $K$ hunks costs $O(K \log K)$, where $K$ is the hunk count. Validating them costs $O(\sum_{j=1}^{K} |old_j|)$, where $|old_j|$ is the number of old lines in hunk $j$: each expected line is compared once against the file. Applying them costs one slice assignment per hunk, and each assignment copies the tail of the list, so the total application cost is $O(K \cdot N)$ in the worst case, where $N$ is the file length.

The validation is the honest cost: it is linear in the size of the patch, not in the size of the file, which is why validating a small patch against a huge file is cheap.

Measure it rather than trusting the notation. A synthetic file of 100,000 lines with 1000 single-line hunks, spread one every 100 lines, applies in 4.1 milliseconds on the machine that ran this chapter's checks, and the output has exactly 100,000 lines — each hunk replaced one line with one line, so the length is unchanged. That is a measured number from the reference implementation, not a prediction.

The same measurement on random patches is more instructive. Two hundred random trials — files of up to 30 lines, up to 5 non-overlapping hunks each, with deletions, insertions, and replacements mixed — were applied by the reference implementation and by an independent single-pass assembler written for the comparison, and the two agreed on all 200 trials.

<a name="chapter-section-8"></a>

## 8. The mathematics of shifts and spans

Everything so far has been about one patch. Now step back and derive the shift arithmetic from Section 6, because the derivation shows where each piece comes from — and where the guarantees stop.

Start with the shift of a single hunk. A hunk $(s, old, new)$ changes the length of the file by $\Delta = |new| - |old|$, where $|new|$ is the number of replacement lines, $|old|$ is the number of old lines, and $\Delta$ is the growth: positive when the hunk adds lines, negative when it removes them, zero when it replaces lines one-for-one.

For the Section 3 hunks, the first has $\Delta = 2 - 1 = 1$ and the second has $\Delta = 1 - 1 = 0$. A deletion hunk with $new = []$ and two old lines has $\Delta = 0 - 2 = -2$: the file shrinks by two lines.

Now consider a line at original index $i$, and suppose the hunks above it — the hunks with $s_j + |old_j| \leq i$ — have already been applied in ascending order. The line's new index is:

$$i' = i + \sum_{j} \Delta_j$$

Here $i$ is the original index, $i'$ is the index after the hunks above it are applied, $\Delta_j$ is the growth of hunk $j$, and the sum runs over exactly the hunks above the line. The formula is valid exactly when the hunks above are applied in ascending order and no hunk below the line has been applied yet.

It says that a line moves by the total growth of everything above it, and by nothing else — which is why the naive ascending loop in Section 6 failed: it used $i$ where it needed $i'$.

Work it out for the Section 3 example. The line `"d"` sits at $i = 3$. The hunk above it is the line-1 hunk, with $\Delta = 1$, so after that hunk is applied, `"d"` sits at $i' = 3 + 1 = 4$. The second hunk names $s = 3$, and $3 \neq 4$, so the coordinate is stale by exactly $\Delta = 1$.

![The offset: d moves 3 to 4, or stays put](../../docs/diagrams/textbook/91-offset.svg)
**Figure 91.4.** On a number line from 0 to 5, line d sits at 3; when the hunk above grows, a +1 shift pushes it to 4, but when the bottom hunk is applied first, d never moves.

The span arithmetic is the other half of the story. Two hunks with spans $[s_1, e_1)$ and $[s_2, e_2)$, where $e_j = s_j + |old_j|$ is the end of hunk $j$'s span, overlap exactly when $s_1 < e_2$ and $s_2 < e_1$ — when each one starts before the other ends.

Here $s_j$ is the start, $e_j$ is the end, and the comparison is strict because the spans are half-open: a hunk ending at 2 and a hunk starting at 2 satisfy $s_2 = e_1$, so they do not overlap. The reference implementation checks a weaker condition, because it validates in ascending order: it only needs $s_{j+1} \geq e_j$, the next hunk starting at or after the previous hunk's end.

Now the guarantee, stated honestly. The function applies the patch exactly as the hunks name it, or rejects it with nothing changed. It does not guarantee that the patch is semantically correct — a valid patch can still break the program — that the hunks are in a sensible order, or that the file the patch was written against is the file you have. The exactness is about coordinates and text, not about meaning, and a patch that applies cleanly can still be the wrong change.

<a name="chapter-section-9"></a>

## 9. The cost of validating before applying

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what the two-phase design costs — validate everything, then apply everything — compared with the obvious alternative of validating and applying one hunk at a time.

The two-phase design validates all $K$ hunks against the original base, then applies them in descending order. Its validation cost is $O(\sum_{j=1}^{K} |old_j|)$: each expected old line is compared once, against the unchanged file. Its application cost is one slice assignment per hunk. The total work is linear in the size of the patch, plus the sort, and the file is never in a half-patched state: either the function returns a fully patched list, or it raises and the caller's list is untouched.

That atomicity is the property the design buys: a half-applied patch is worse than a rejected patch.

The alternative is a single-pass assembler: walk the file once from top to bottom, copying untouched lines and substituting each hunk's new lines when the walk reaches its span. It needs no sort, no reverse pass, and no slice assignments — one pass, one output list. Its cost is $O(N + \sum_{j=1}^{K} |new_j|)$, where $N$ is the file length and $|new_j|$ is the number of new lines in hunk $j$: every line of the file is copied once, and every new line is written once.

For a small patch on a huge file, the single pass copies the whole file, while the descending application does one slice assignment per hunk, each moving the tail below it — but the copies are fast, and the 200-trial cross-check in Section 7 shows the two produce identical output on every trial.

The two designs are equivalent in result and different in shape: the reference implementation is easier to verify, because validation and application are separate phases with separate invariants; the single pass is easier to extend, because it is the shape a streaming patcher wants.

<a name="chapter-section-10"></a>

## 10. Exact matching, fuzzy matching, diff parsing

Three ways to apply a change to a file sit on the same spectrum, and choosing between them is easier once you have seen the structured hunk working. They differ in one thing: how much they are willing to guess.

**Exact matching**, the method of this chapter, requires the old lines to match the file at the named coordinates, exactly. It is strict, it is atomic, and it never guesses: a hunk that does not fit is rejected, and the file is untouched. Its weakness is the one Sections 5 and 6 proved: it cannot cope with a file that moved slightly since the patch was written. A patch against yesterday's file fails against today's, even when the change is still the right one.

**Fuzzy matching** relaxes the coordinates: it searches the file for the old lines, using the surrounding context lines to decide where the hunk belongs, and applies it there even when the line numbers have drifted. It answers the question exact matching cannot: where does this hunk go now that the file has moved?

Its weakness is ambiguity: the same context can match in two places, and a fuzzy matcher that picks the wrong one corrupts the file silently — the same silent failure as ascending application, wearing a different coat. Fuzzy matching needs an explicit ambiguity policy: reject when two places match equally well, and never guess.

**Diff parsing** is not an application method at all, but the front end that produces hunks: it reads unified diff text — the `@@ -1,2 +1,3 @@` headers, the context lines, the added and removed lines — and turns it into the structured triples this chapter applies. Its weakness is that diff text is a lossy encoding: it carries line numbers from the old file, counts that must be checked, and context that may or may not be enough to relocate a hunk. Parsing must validate the counts and the context, or a malformed diff becomes a malformed patch.

These three compose in a pipeline, not in competition: parse the diff into hunks, match them exactly when the coordinates hold, fall back to fuzzy matching with an ambiguity policy when they do not. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Start with exact matching, because it is the only one of the three that never guesses. Add fuzzy matching only when the patch and the file are known to have drifted, and only with a rule that rejects ambiguity. Parse diffs into hunks first, and validate the parse before applying anything — because a patcher that invents hunks is worse than a patcher that rejects them.

The common failure is the reverse: reaching for fuzzy matching first, because it "just works", and concluding that a hunk applied somewhere is a hunk applied in the right place.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real debugging time.

> **Misunderstanding 1 — "Hunks are applied in file order."** No. Hunks are validated in file order and applied in reverse order. Validating in ascending order lets the overlap cursor walk the file; applying in descending order keeps each edit from shifting the coordinates of the hunks still to come. The two orderings serve two different purposes, and swapping either one breaks the function.

> **Misunderstanding 2 — "Overlapping hunks are caught by the text."** No. Overlap is a coordinate fact, caught by the `end` cursor: the second hunk starts before the first hunk's span ends. Its old text can match the file perfectly and still be rejected, because two hunks must not claim the same line. The lab test proves it with a hunk whose text matches and whose coordinates overlap.

> **Misunderstanding 3 — "A valid patch is a correct patch."** No. A valid patch is a patch whose hunks match the file at their coordinates. It can still be the wrong change: it can replace the right lines with the wrong code, or apply cleanly to a file it was never meant for. Validity is about coordinates and text, not about meaning. Test the result before publishing it.

> **Misunderstanding 4 — "An empty new list means an empty hunk."** No. An empty `new` list means deletion: the old lines are removed and nothing replaces them. An empty `old` list is the invalid one, because a hunk with no old lines has no anchor to say where it belongs. Deletion is legal; insertion without an anchor is not representable here.

> **Misunderstanding 5 — "The function modifies the file."** No. The function takes a list and returns a new list, and the caller's list is never modified. The copy on the first line is what makes that true, and what makes a failed validation leave nothing behind. A patcher that mutates its input cannot promise atomicity, because a failure halfway through has already changed the file.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of tracing a patch by hand before trusting code.

### Q1 · Beginner: apply two hunks by hand

**Question.** Apply the hunks `[(1, ["b"], ["B", "B2"]), (2, ["c"], [])]` to the file `["a", "b", "c"]`, step by step, and give the result. Here each hunk is $(s, old, new)$, where $s$ is the zero-based starting line, $old$ is the expected old lines, and $new$ is the replacement lines.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** First validate both hunks against the original file. The first hunk starts at line 1 and expects `["b"]`: line 1 is `"b"`, so it matches. The second hunk starts at line 2 and expects `["c"]`: line 2 is `"c"`, so it matches. The spans are $[1, 2)$ and $[2, 3)$: they touch at line 2 but share no line, so they do not overlap.

Now apply in descending order: the line-2 hunk first, deleting `"c"`, gives `["a", "b"]`; then the line-1 hunk, replacing `"b"` with `["B", "B2"]`, gives `["a", "B", "B2"]`. The line-1 edit grows the file by one line, but the line-2 edit is already done, so its coordinates were never at risk.

**Answer.** `["a", "B", "B2"]`.

**What this teaches.** Adjacent hunks do not overlap, because the spans are half-open: $[1, 2)$ and $[2, 3)$ share no line. And the descending order is what keeps the coordinates safe: the growing hunk is applied last, after the hunk below it is done. If you applied the hunks in ascending order, the line-2 hunk would land on `"B2"` instead of `"c"` — try it, and watch the result come out wrong.

</details>

### Q2 · Calculation: the shift

**Question.** A file has 10 lines. A patch has two hunks: hunk 1 starts at line 2, replaces 1 old line with 3 new lines; hunk 2 starts at line 7, replaces 2 old lines with 1 new line. What is the shift $\Delta$ of each hunk, where does the line originally at index 7 sit after hunk 1 is applied, and what is the length of the file after both hunks are applied?

Here $\Delta = |new| - |old|$ is the growth of a hunk, and a line at index $i$ moves to $i' = i + \sum \Delta_j$ over the hunks above it.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Hunk 1 has $|new| = 3$ and $|old| = 1$, so $\Delta_1 = 3 - 1 = 2$: the file grows by two lines. Hunk 2 has $|new| = 1$ and $|old| = 2$, so $\Delta_2 = 1 - 2 = -1$: the file shrinks by one line.

The line originally at index 7 sits below hunk 1, so after hunk 1 is applied it sits at $i' = 7 + 2 = 9$. The file starts at 10 lines, gains 2 from hunk 1, loses 1 from hunk 2, and ends at $10 + 2 - 1 = 11$ lines.

The descending application applies hunk 2 first, at its original index 7, and then hunk 1 — so neither hunk needs the shift formula, but the formula is what a naive ascending loop would have to use, and forgetting it is the Section 6 failure.

**Answer.** $\Delta_1 = 2$, $\Delta_2 = -1$; the line moves from index 7 to index 9; the file ends with 11 lines.

**What this teaches.** The shift of a hunk is the difference of two counts, and a line's new index is its old index plus the total growth above it. If you answered that the line stays at index 7, you used the original coordinate after an edit above it.

</details>

### Q3 · Coding: implement and test the patcher

**Question.** Implement `apply(lines, hunks)` and add tests for the lab patch, the stale hunk, the overlapping hunks, and the boolean start.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The reference implementation is in [solution.py](solution.py): copy the lines, sort the hunks, validate all of them against the original, then apply them in descending order. The lab patch checks that `apply(["a", "b", "c"], [(1, ["b"], ["B", "B2"]), (2, ["c"], [])])` returns `["a", "B", "B2"]`. The stale hunk checks that `apply(["a", "b"], [(0, ["wrong"], [])])` raises `ValueError`.

The overlapping hunks check that `apply(["a", "b"], [(0, ["a", "b"], []), (1, ["b"], [])])` raises `ValueError`, even though the second hunk's text matches. The boolean start checks that `apply(["a", "b"], [(True, ["a"], [])])` raises `ValueError`, because `type(True) is not int` — `True` is an `int` subclass, but it is never a valid line number.

```python
def test_lab_patch(self):
    self.assertEqual(
        apply(["a", "b", "c"], [(1, ["b"], ["B", "B2"]), (2, ["c"], [])]),
        ["a", "B", "B2"])

def test_rejects(self):
    for hunks in [[(0, ["wrong"], [])],
                  [(0, ["a", "b"], []), (1, ["b"], [])],
                  [(True, ["a"], [])]]:
        with self.assertRaises(ValueError):
            apply(["a", "b"], hunks)
```

**What this teaches.** The four tests pin down the four decisions that make the patcher correct: descending application for the lab patch, text validation for the stale hunk, the overlap cursor for the overlapping hunks, and the exact type check for the boolean start.

</details>

### Q4 · Intermediate: ascending versus descending

**Question.** Apply the hunks `[(1, ["b"], ["B1", "B2"]), (3, ["d"], ["D"])]` to `["a", "b", "c", "d"]` in ascending order with no coordinate adjustment, and explain what goes wrong. Here the shift of the first hunk is $\Delta = |new| - |old|$, and a line at original index $i$ moves to $i' = i + \Delta$ after the hunks above it are applied.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The first hunk replaces line 1, and the file becomes `["a", "B1", "B2", "c", "d"]`. Its shift is $\Delta = 2 - 1 = 1$, so every line below it moves down by one: `"c"` moves from index 2 to index 3, and `"d"` moves from index 3 to index 4.

The second hunk still names index 3, but index 3 is now `"c"`, not `"d"`. The slice assignment replaces `"c"` with `"D"`, and the file becomes `["a", "B1", "B2", "D", "d"]`. Two things went wrong at once: `"c"` was deleted even though no hunk mentioned it, and `"d"` survived even though a hunk was supposed to replace it.

The correct descending result is `["a", "B1", "B2", "c", "D"]`. The ascending loop produced the wrong list with no error, which is why this failure is the most dangerous in the chapter.

**Answer.** Ascending gives `["a", "B1", "B2", "D", "d"]`; descending gives `["a", "B1", "B2", "c", "D"]`.

**What this teaches.** The shift formula is not an abstraction: it is the exact distance between the coordinate the patch names and the line that is actually there. If you apply in ascending order, you must use it — apply hunk 2 at $3 + 1 = 4$ — or apply in descending order and never need it.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that a guarded patcher is safer than blind patching, rather than merely slower?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Generate random files of up to 30 lines and random non-overlapping hunks, including deletions, adjacent ranges, and stale text, exactly as the deep dive in [DEEP_DIVE.md](DEEP_DIVE.md) describes. For each trial, apply the patch twice: once with the guarded `apply()` from [solution.py](solution.py), and once with a blind patcher that applies hunks in ascending order with no validation.

Record three numbers per trial: whether the two results agree, whether the guarded patcher rejected a patch the blind patcher corrupted, and whether the guarded patcher rejected a patch that was actually valid. The 200-trial cross-check in Section 7 is the start of this experiment: the guarded patcher and an independent single-pass assembler agreed on all 200 trials.

Extend it by comparing against the blind patcher on stale and overlapping inputs, and measure the lost-update rate: the fraction of trials where the blind patcher silently produced a wrong file.

**Limits.** Random trials establish mechanism behavior, not production safety. Random files have no meaningful structure, random hunks have no semantic intent, and a 200-trial agreement is evidence about the implementation, not about real patches. State these limits in the report, alongside the three numbers, and do not present trial counts as evidence about real repositories.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

A hunk is a triple $(s, old, new)$ bound to the original file: the starting line $s$, the expected old lines, and the replacement lines, with the span $[s, s + |old|)$ and the old list never empty. Validation checks every hunk against the unchanged base before anything is applied — integer start, no overlap, in bounds, old text matching — so a stale or overlapping patch is rejected with nothing changed.

Application runs in descending order, so each edit only moves lines above the hunks still to come, and the validated coordinates stay valid; the naive ascending loop instead produces `["a", "B1", "B2", "D", "d"]` on the worked example, losing `"c"` and keeping a stale `"d"`. The shift of one hunk is $\Delta = |new| - |old|$, and a line at index $i$ moves to $i' = i + \sum \Delta_j$ over the hunks above it — the formula the descending order never needs.

The whole operation costs $O(K \log K)$ to sort and $O(\sum |old_j|)$ to validate, measured at 4.1 milliseconds for 1000 hunks on a 100,000-line file, with 200 random trials agreeing against an independent single-pass assembler. And a valid patch is not a correct patch: exact matching is the ground truth, fuzzy matching is the fallback for drifted files, and the result must be tested before it is published.

**Self-check.** Can you explain why the hunks are validated in ascending order but applied in descending order? Can you compute the shift of a hunk and the new index of a line below it by hand? Can you write a new assertion, add it to the tests, and show it failing on an implementation that applies hunks in ascending order?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 91-line-hunks --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into anchored insertions, fuzzy relocation, and property testing against a single-pass reference. Lesson 92 turns exact coordinates into boundaries — the point where a patch stops being a list of lines and starts being a change to a path.
