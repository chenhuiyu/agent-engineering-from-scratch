# File windows: read the lines you need, and know when you stopped early

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Core · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lessons 09 and 59, especially symbol indexing (Lesson 59)

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have read an exact line range from a file and you will know why the range endpoints are the whole design. Second pass: Sections 5–9, then read the [deep dive](DEEP_DIVE.md) and change one variable at a time.

The mathematics in Sections 7 and 8 is the reason the code in Section 4 looks the way it does. Read them in that order and the truncation flag will feel earned rather than imposed.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A question that needs a boundary](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the window](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: why return the flag at all?](#chapter-section-6)
- [7. From code to intervals](#chapter-section-7)
- [8. The mathematics of a bounded read](#chapter-section-8)
- [9. The cost of reading in pieces](#chapter-section-9)
- [10. Windows, AST spans, and whole files](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A question that needs a boundary

You ask for lines 98–105 of a 100-line file with a two-line cap. What is missing because of the cap rather than EOF?

![Three-panel example: Clamp to the file — Available range: 98–100 — Lines 101–105 don't exist / Apply cap of two — Return lines 98 and 99 — The cap omits line 100 / Raise cap to three — Return lines 98–100 — Nothing available was cut by the cap](../../docs/diagrams/textbook/60-mobile-example.svg)
**Figure 60.1.** Nothing available was cut by the cap.

Imagine your agent has found the definition it needs to change. Lesson 59's index says the function spans lines 10–20 of a 4,000-line file. The agent opens the file to read it — and reads all 4,000 lines. It needed 11. It paid for 4,000. The next step, the edit, needs the same 11 lines again, and the agent reads all 4,000 again. By the third read, the agent has spent twelve thousand lines of context on a function that occupies eleven.

The problem is not that the file is large. The problem is that the read has no boundary. A read that takes a whole file takes everything the file contains, whether the agent needs it or not, and the cost grows with the file instead of with the question. Every line the agent did not ask for is context it must carry, tokens it must pay for, and noise the next decision must see through.

A file window is the fix, and the fix is smaller than it sounds. You ask for lines `start` through `end`, with a cap on how many lines you will accept, and you get back exactly those lines — each tagged with its line number — plus one bit of information: whether the window stopped early. The cap is the boundary. The flag is the honesty. Together they turn "read the file" into "read this much, and tell me if there was more."

> **Key idea.** A bounded read answers two questions at once: what do these lines say, and was there more I did not see? A read that answers only the first question is a read that can silently omit the evidence that matters. If you remember one sentence from this chapter, remember that one.

That is the whole idea. The rest of this chapter is the engineering that makes it reliable: how the endpoints are defined, what happens at the edges of the file, why the truncation flag must be returned rather than hidden, and what bounded reads cost when they are used well and when they are used badly.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any code, there are five ideas. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and the off-by-one error will find you — it always does.

### line

A line is one row of the file, numbered from 1. Here line 1 is the first row, line 2 is the second, and the last line is line $N$, where $N$ is the total number of lines. Lines are 1-based in this chapter because editors, compilers, and the AST spans from Lesson 59 are all 1-based, and mixing conventions is how line numbers go wrong.

### range

A range is a pair of line numbers $(\text{start}, \text{end})$, both inclusive: the range $(10, 20)$ contains lines 10, 11, 12, and so on through 20. Here $\text{start}$ is the first line wanted and $\text{end}$ is the last line wanted, and the count of lines in the range is $\text{end} - \text{start} + 1$. The $+1$ is the whole chapter in miniature: forgetting it is the off-by-one error, and this chapter is largely about not forgetting it.

### window

A window is the lines actually returned for a range: the range clipped to the file, and then capped. Here "clipped to the file" means the window never extends past the last line, and "capped" means it never returns more than `max_lines` lines. The window is what the caller sees; the range is what the caller asked for. The two are equal only when the file is long enough and the cap is generous enough.

### cap

The cap, written `max_lines`, is the maximum number of lines one window may return. Here `max_lines` is a budget, not a suggestion: a window with a cap of 5 returns at most 5 lines, even if the range contains 11. The cap is what bounds the cost of a single read, and it is the number the caller chooses when it decides how much context one read is worth.

### truncated flag

The truncated flag is a boolean returned with the window: `True` when the window stopped early because of the cap, `False` otherwise. Here `True` means "there were more lines in the range that you did not see", and `False` means "you saw everything the range contained". The flag is not metadata. It is the difference between a complete answer and a partial one, and the caller must check it before acting on the lines.

Notice what is missing from these definitions. There is no mention of a particular editor, a particular file format, or a particular token counter. That is deliberate. The window is a range idea, not a tooling idea. You can understand all of it with one string and the standard library, no file system, no network, no account. That is exactly what this chapter does.

One more distinction, because it prevents a common confusion later: the window is **lines**, not **bytes** and not **tokens**. A line is the unit the index reports, the unit the editor shows, and the unit the edit in Lesson 61 will target. Bytes and tokens are real costs, and Section 9 converts lines into a cost argument, but the window itself is defined in lines because lines are the unit every other part of the system speaks.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us read one range by hand. The file has 30 lines, numbered `line1` through `line30`. The agent wants lines 10–20 inclusive. That range contains $20 - 10 + 1 = 11$ lines — eleven, not ten. Hold that number in mind, because the most common mistake in this chapter is to call it ten.

Now apply three different caps and watch what changes:

| Cap | Lines returned | Truncated |
|---|---|---|
| 5 | 10–14 | True |
| 11 | 10–20 | False |
| 20 | 10–20 | False |

Read the table slowly, because every later section refers back to it.

With a cap of 5, the window returns lines 10, 11, 12, 13, and 14 — five lines — and the flag is `True`, because six lines of the range (15–20) were not returned. The window stopped early, and it says so. With a cap of 11, the window returns all eleven lines of the range and the flag is `False`: the cap was exactly enough, and nothing was hidden.

With a cap of 20, the window still returns eleven lines — the range only contains eleven — and the flag is `False`. A generous cap does not invent lines. It only removes the cap as a constraint.

Three things in this table deserve attention.

First, **the cap binds from the start of the range, not from the end**. A cap of 5 returns the first five lines of the range, 10–14, not the last five. That is a design choice, and it matters: the agent that asked for lines 10–20 wanted to read from line 10 onward, and the window preserves that order. A window that returned the last five lines instead would answer a different question than the one asked.

Second, **the flag is `True` exactly when the cap cut something off**. With a cap of 11, the window returned eleven lines and the flag is `False`, even though the cap was "used up" exactly. The flag does not mean "the cap was reached". It means "lines were omitted". That distinction is what makes the flag trustworthy: a caller that sees `False` knows it saw everything, and a caller that sees `True` knows it must read again.

Third, notice what does not happen. The window never returns a line outside the requested range, and it never returns a line that does not exist. Ask for lines 28–40 of a 30-line file with a cap of 10 and the window returns lines 28, 29, and 30 — three lines — with the flag `False`, because the file simply ends.

Ask for lines 35–40, entirely past the end, and the window returns an empty list with the flag `False`: there was nothing to omit, because there was nothing there at all. The range is clipped to the file before the cap is applied, and the clipping is silent in exactly the right way — the file ending is not truncation, it is the file ending.

Now consider the unhappy version of the same read. Suppose the range is 10–20, the cap is 5, and the definition the agent needs has its signature on line 14 and its body on line 15. The window returns lines 10–14 with the flag `True`: the signature is visible, the body is not.

An agent that ignores the flag will reason about the signature as if it had seen the whole definition — and it will be wrong, because the body is where the behavior lives. The flag is the only thing standing between that agent and a confident mistake. Section 6 is entirely about why the flag must be returned and checked, and what happens when it is not.

![A vertical strip of boxes 10 through 20: cap 5 returns 10-14 and flags TRUNCATED = True, cap 11 returns all 11 and truncated = False](../../docs/diagrams/textbook/60-cap-window.svg)
**Figure 60.2.** A cap of 5 on lines 10–20 returns lines 10–14 and sets truncated to True; a cap of 11 returns all eleven lines and the flag is False.

<a name="chapter-section-4"></a>

## 4. Building the window

Here is the complete teaching implementation. It is seven lines long, and you should read every one of them, because there is nothing else hiding behind it — no file system, no cache, no hidden state.

```python
def window(text,start,end,max_lines):
    if any(type(v) is not int for v in (start,end,max_lines)) or start<1 or end<start or max_lines<1:
        raise ValueError("invalid range")
    lines=text.splitlines()
    stop=min(end,len(lines))
    cap=min(stop,start+max_lines-1)
    return [(i,lines[i-1]) for i in range(start,cap+1)],cap<stop
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

The guard clause checks the inputs before any reading happens. `type(v) is not int` rejects anything that is not exactly an integer — including booleans, which are a subclass of `int` in Python but are not line numbers, and floats, which are not line numbers either. Then `start<1` rejects a range that starts before the first line, `end<start` rejects a range that ends before it starts, and `max_lines<1` rejects a cap that allows zero lines.

Anything failing these checks raises `ValueError("invalid range")` before a line is ever returned. The guard exists so that a broken caller fails loudly at the window, instead of quietly reading the wrong lines.

`lines=text.splitlines()` splits the text into lines. `splitlines` handles the line endings and drops the trailing newline, so a file that ends with a newline does not gain a phantom empty line at the end. Each element of `lines` is one line of the file, without its newline, and `lines[i-1]` is line number `i` — the `-1` is the conversion from 1-based line numbers to 0-based list positions, and it is the only place in the function where the two conventions meet.

`stop=min(end,len(lines))` clips the requested end to the file. If the file has 30 lines and the range asks for line 40, the effective end is 30. If the range asks for line 20, the effective end is 20. This is the clipping from Section 3: the window never extends past the last line, and the clipping happens before the cap is applied.

`cap=min(stop,start+max_lines-1)` applies the cap. The expression `start+max_lines-1` is the last line the cap allows: starting at line 10 with a cap of 5, the allowed lines are 10, 11, 12, 13, 14, and the last of them is $10 + 5 - 1 = 14$. The `-1` is the same inclusive-endpoint arithmetic as the range count in Section 2, and it is the line where the off-by-one error lives if you forget it.

The `min` takes the smaller of the clipped end and the capped end, so whichever constraint is tighter wins.

The last line builds the result: `[(i,lines[i-1]) for i in range(start,cap+1)]` returns one `(line_number, line_text)` pair per line from `start` through `cap`, inclusive at both ends, and `cap<stop` is the truncated flag — `True` exactly when the cap cut the window short of the clipped end. Here `i` is the line number, `lines[i-1]` is the text of that line, `cap` is the last line returned, and `stop` is the last line the range contained.

If `cap` equals `stop`, nothing was cut and the flag is `False`. If `cap` is smaller, lines were omitted and the flag is `True`.

### Trying it with the worked example

Run the three cases from Section 3 through the function and check that the answers match your hand computation:

```python
lines = "\n".join(f"line{i}" for i in range(1, 31))
assert window(lines, 10, 20, 5)[1] is True    # 10-14, truncated
assert window(lines, 10, 20, 11)[1] is False  # all 11 lines
assert window(lines, 10, 20, 20)[1] is False  # still 11 lines
```

These assertions are the contract, written as checks. If your implementation in [exercise.py](exercise.py) passes them, it agrees with the hand computation. Run them with `python scripts/check.py 60-file-windows --exercise`.

### Trying it with the lab tests

The tests in [test_lab.py](test_lab.py) pin down three more behaviors, all measured by running the code. On the four-line text `"a\nb\nc\nd"`, `window("a\nb\nc\nd", 2, 4, 2)` returns `([(2, "b"), (3, "c")], True)`: here $2$ and $3$ are the line numbers, `"b"` and `"c"` are the line texts, and `True` says line 4 was cut off.

On the one-line text `"a"`, `window("a", 1, 10, 2)` returns `([(1, "a")], False)`: the range asked for ten lines, the file has one, and the flag is `False` because the file ending is not truncation. And `window("a", 5, 6, 1)` returns `([], False)`: the range starts past the end of the file, so nothing is returned, and again the flag is `False` — there was nothing to omit.

The empty-text case behaves the same way: `window("", 1, 5, 3)` returns `([], False)`, because an empty file has no lines at all.

### Edge cases the tests do not cover, but you should know

A window over Unicode text works line by line, not byte by byte: `window("a\né\n😀\nb", 2, 4, 10)` returns the lines with their numbers, `[(2, "é"), (3, "😀"), (4, "b")]`, and the flag `False`. Here the emoji is one character in the line, not four bytes, because the function operates on the decoded string. A window that counted bytes would misalign every line after the first non-ASCII character, and the line numbers it returned would point at the wrong rows.

The guard rejects a boolean start: `window("a", True, 1, 1)` raises `ValueError`, because `type(True) is not int` is `True` even though `True == 1` in Python. That strictness is deliberate. A caller that passes `True` where a line number belongs has a bug, and the window should report it rather than silently reading line 1. The same strictness rejects `2.0`: a float that happens to be whole is still not an integer, and accepting it would invite callers to pass computed floats that drift off by rounding.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A window that only works on clean ranges is a demo. The interesting part of the design is the failure modes, because a real agent meets far more confusing ranges in production than clean ones. There are four failure modes in this chapter, and one silent danger outside the code.

**Invalid ranges raise.** A start of 0, an end before the start, a cap of 0, or a non-integer argument all raise `ValueError("invalid range")` before anything is read. The test in [test_lab.py](test_lab.py) checks one of these: `window("a", 0, 1, 1)` must raise `ValueError`, because line numbers start at 1 and there is no line 0.

But notice what the caller must do: catch the error, fix the range, and read again. A window that silently clamped `start=0` to `start=1` would hide the caller's bug, and the caller would never learn that its line arithmetic was off by one.

**The off-by-one error.** The range $(10, 20)$ contains 11 lines, and the cap arithmetic `start+max_lines-1` contains the same $+1$ and $-1$ pair. Forget the $+1$ in the count and you will ask for 10 lines when you need 11; forget the $-1$ in the cap and a cap of 5 will return 6 lines.

Both mistakes are silent: the function still returns lines, still returns a flag, and nothing raises. The only defense is the arithmetic in Section 8, written down and tested against the table in Section 3. Test the boundaries, not just the middle: a range of one line, a cap of one line, a range that ends exactly at the last line.

**Silent truncation.** This is the failure mode the flag exists to prevent, and it is the only one that is entirely the caller's fault. The window returns the flag honestly; the caller ignores it. The agent reads lines 10–14, sees the signature on line 14, and edits as if it had seen the body on line 15.

The edit is made on incomplete evidence, and the failure shows up later, far from the read that caused it. The fix is a rule, not a mechanism: **never act on a window without checking its flag**. If the flag is `True`, read the next window before deciding. Section 6 explains why the flag has to be returned rather than hidden, and why no other design works as well.

**Stale reads.** A window is a snapshot of the text it was given. If the file changes after the read, the line numbers the window returned may point at different lines, and an edit based on them may change the wrong code. This chapter's function takes the text as an argument, so staleness is the caller's problem: it must read the current revision before editing.

Lesson 61 makes that problem explicit with a content hash — the guard that rejects an edit when the file has changed since it was read. A window without a revision is a location without a version, and a location without a version is a stale pointer waiting to happen.

> **Common mistake.** Treating the returned pairs as bare strings and dropping the line numbers. The pairs are `(line_number, line_text)` for a reason: the number is what lets the next step — the edit, the citation, the second window — refer to exactly the line that was read. A window that returned only texts would force the caller to recount lines from the start, and recounting is where the off-by-one error comes back. Keep the numbers attached to the lines, always.

One more detail deserves a second look: the empty window. `window("a", 5, 6, 1)` returns `([], False)` — an empty list and a `False` flag. The empty list is correct: there are no lines in that range. The `False` flag is also correct, and it is worth pausing on why.

The flag means "lines were omitted by the cap", and no lines were omitted, because there were no lines to omit. A caller that treats an empty window as an error will fail on a perfectly valid read; a caller that treats it as "nothing here" is right. The empty window is not a failure.

It is the answer "this range contains nothing", and it deserves to be handled as an answer.

<a name="chapter-section-6"></a>

## 6. The hard question: why return the flag at all?

So far we have used the flag because the code returns it. Now let us ask why the code bothers, because the answer decides the shape of every bounded read in the course.

Consider the alternatives. The first alternative is to not cap at all: return the whole range, however large. That is the whole-file read from Section 1, and it has no truncation problem because it has no boundary — but it has no boundary, which is the problem. A range of 10,000 lines costs 10,000 lines of context, and the agent pays it on every read.

The second alternative is to cap silently: return at most `max_lines` lines and say nothing about what was omitted. That is cheaper, and it is the design that causes the silent failure in Section 5. The caller cannot tell a complete read from a partial one. It sees five lines and assumes it saw the definition. It did not. The silence is not a simplification. It is a lie by omission, and the agent will act on it with full confidence.

The third alternative is to raise an exception when the cap binds: refuse to return a partial window at all. That is honest, and it is also unusable. A cap of 5 on an 11-line range would raise on every read, and the caller would have to guess the right cap before reading — which requires knowing how many lines the range contains, which is the information the read was supposed to provide. An exception on truncation turns every bounded read into a guessing game.

The flag is the fourth alternative, and it is the only one that is both cheap and honest. It caps the cost, it reports the omission, and it leaves the decision to the caller: read the next window, widen the cap, or proceed with what was seen. The caller is the only party that knows whether the missing lines matter, so the caller is the only party that should decide.

![Three designs side by side: a silent cap that looks complete, a raise that returns nothing, and a flag that says the window was cut](../../docs/diagrams/textbook/60-three-designs.svg)
**Figure 60.3.** Three designs for a bounded read: cap silently and the caller cannot tell a partial read from a complete one; raise and nothing is returned; flag the cut and the caller decides.

There is a second reason, quieter than the first. The flag makes the window **composable**: a caller that needs the whole range can loop — read a window, check the flag, read the next window starting where the last one ended — until the flag is `False`. Each iteration is bounded, each flag is checked, and the loop terminates exactly when the range is exhausted.

Without the flag, the loop has no termination condition except guessing. With it, paging through a long definition is a loop with a proof of termination: the start line strictly increases on every iteration, and the range is finite. The flag is not just a warning. It is the loop condition that makes bounded reads usable for unbounded ranges.

<a name="chapter-section-7"></a>

## 7. From code to intervals

The window in this chapter returns lines for one range. Real agents read many ranges, and many ranges overlap. The question then is not how to read one window, but how to combine several — and the arithmetic of combining them is interval arithmetic, the same kind that appears in scheduling and in memory allocation.

Consider three windows, written in half-open form $[a, b)$, where $a$ is the first line included and $b$ is the first line excluded: $[5, 10)$, $[8, 12)$, and $[20, 22)$. Here the half-open form is used because it makes the arithmetic clean: the window $[5, 10)$ contains lines 5, 6, 7, 8, and 9 — five lines — and its length is $10 - 5 = 5$, with no $+1$ to remember.

The first two windows overlap: $[5, 10)$ and $[8, 12)$ share lines 8 and 9. Merged, they become $[5, 12)$, which contains $12 - 5 = 7$ lines. The third window, $[20, 22)$, does not touch the merged one, so it stays separate. The merged set is $[5, 12)$ and $[20, 22)$, with $7 + 2 = 9$ unique lines in total.

Three things in that small computation deserve attention.

First, **merging saves reads**. The three windows asked for $5 + 4 + 2 = 11$ lines in total, and the merged set contains 9 unique lines. The 2 saved lines are the overlap — lines 8 and 9, requested twice and read once. An agent that reads the three windows separately pays for 11 lines; an agent that merges first pays for 9.

The saving is small here and large when windows overlap heavily, as they do when an agent reads a definition, then reads its caller, then reads the definition again.

Second, **adjacent windows can be merged by policy**. Two windows that touch but do not overlap — $[5, 10)$ and $[10, 12)$ — contain 7 unique lines either way, merged or not. Merging them into $[5, 12)$ saves one read call, at the cost of one slightly larger read. Whether that trade is worth it depends on what a read costs: if each read has a fixed overhead, merge; if each line has the cost, it does not matter. The policy is the caller's choice, and it should be declared, not assumed.

Third, **clipping must happen consistently**. A window that extends past the end of the file is clipped to the file length, and the merged result must be clipped the same way. If one window is clipped and another is not, the merge can produce a range that claims to contain lines that do not exist. Clip first, merge second, and the merged set is always a set of lines that exist.

The general rule for merging is one sentence: sort the windows by start, then walk them in order, extending the current merged window whenever the next one starts before the current one ends. Two windows $[a, b)$ and $[c, d)$ with $a \leq c$ overlap or touch when $c \leq b$, and their merge is $[a, \max(b, d))$.

Here $a$ and $c$ are the starts, $b$ and $d$ are the ends, and $\max(b, d)$ is the further of the two ends. That is the whole algorithm, and it is linear after the sort: $O(m \log m)$ to sort $m$ windows, $O(m)$ to merge them. The teaching function in this chapter does not merge — it returns one window — and merging is the caller's job. But the caller that merges is the caller that stops paying for the same lines twice.

<a name="chapter-section-8"></a>

## 8. The mathematics of a bounded read

Everything so far has been about one window. Now write down the formulas, because the formulas are what make the boundary conditions checkable instead of arguable.

Let $N$ be the number of lines in the file, let the requested range be $(\text{start}, \text{end})$, both inclusive, and let $M$ be the cap. Here $N$ is the file length, $\text{start}$ is the first line wanted, $\text{end}$ is the last line wanted, and $M$ is the maximum number of lines one window may return. The window is computed in two steps, exactly as the code does them. First, clip to the file:

$$\text{stop} = \min(\text{end}, N)$$

Here $\text{stop}$ is the last line the range actually contains, $\text{end}$ is the requested last line, and $N$ is the file length. If the range ends inside the file, $\text{stop} = \text{end}$. If it ends past the file, $\text{stop} = N$. Then, apply the cap:

$$\text{cap} = \min(\text{stop}, \text{start} + M - 1)$$

Here $\text{cap}$ is the last line returned, $\text{stop}$ is defined above, $\text{start}$ is the first line wanted, and $M$ is the cap. The expression $\text{start} + M - 1$ is the last line the cap allows, and the $-1$ is the inclusive-endpoint arithmetic from Section 2.

From those two, the number of lines returned and the flag follow directly. The returned count is:

$$\text{returned} = \max(0, \text{cap} - \text{start} + 1)$$

Here $\text{returned}$ is the number of lines in the window, $\text{cap}$ is the last line returned, and $\text{start}$ is the first line wanted. The $\max(0, \cdot)$ handles the case where the range starts past the end of the file: then $\text{cap} < \text{start}$, the difference is negative, and the count is 0 rather than a negative number. The flag is:

$$\text{truncated} = (\text{cap} < \text{stop})$$

Here $\text{truncated}$ is `True` exactly when the cap cut the window short of the clipped end. That is the whole specification in two lines, and every behavior in Section 4 follows from it.

Check the table from Section 3 against the formulas. For the 30-line file, the range $(10, 20)$, and $M = 5$: $\text{stop} = \min(20, 30) = 20$, $\text{cap} = \min(20, 10 + 5 - 1) = 14$, $\text{returned} = 14 - 10 + 1 = 5$, and $\text{truncated} = (14 < 20) = \text{True}$.

For $M = 11$: $\text{cap} = \min(20, 10 + 11 - 1) = 20$, $\text{returned} = 20 - 10 + 1 = 11$, and $\text{truncated} = (20 < 20) = \text{False}$. For the range $(35, 40)$ on the same file with $M = 5$: $\text{stop} = \min(40, 30) = 30$, $\text{cap} = \min(30, 35 + 5 - 1) = 30$, $\text{returned} = \max(0, 30 - 35 + 1) = \max(0, -4) = 0$, and $\text{truncated} = (30 < 30) = \text{False}$.

The empty window with a `False` flag is not a special case. It is what the formulas say.

Now the cost model. Suppose the agent makes $R$ window reads with cap $M$. Each read returns at most $M$ lines, so the total lines read is at most $R \times M$. Here $R$ is the number of reads and $M$ is the cap. That bound is the point of the cap: without it, one read could cost the whole file, and $R$ reads could cost $R$ whole files.

With it, the cost of reading is bounded by the number of reads times the cap, and the agent can budget its context before it reads anything. If the windows overlap, merging from Section 7 lowers the actual cost below the bound; the bound is the worst case, and the merge is the optimization.

![A number line from 1 to 30 with a bracket over 10-20, and two shorter brackets: cap 5 over 10-14, truncated, and cap 11 over 10-20, complete](../../docs/diagrams/textbook/60-number-line.svg)
**Figure 60.4.** The range 10–20 holds 11 lines of a 30-line file. A cap of 5 returns 5 lines and the window is truncated; a cap of 11 returns all 11 and it is complete.

There is one more piece of arithmetic, and it is the one that justifies the whole chapter. A whole-file read of the 4,000-line file from Section 1 costs 4,000 lines. A 5-line window costs 5 lines, which is $\frac{5}{4000} = 0.00125$ of the file — 0.125 percent. Three such windows cost 15 lines, or 0.375 percent.

The agent that reads windows pays in proportion to what it needs; the agent that reads whole files pays in proportion to what exists. The difference is the difference between a cost that scales with the question and a cost that scales with the codebase, and only the first one stays affordable as the codebase grows.

<a name="chapter-section-9"></a>

## 9. The cost of reading in pieces

Section 8 priced one window. Now price the pattern, because an agent rarely reads once — it reads, reasons, reads again, and the total cost is the sum of the reads, not the cost of any single one.

The honest way to read a long definition is to page through it: read a window, check the flag, read the next window starting where the last one ended. Each page is bounded by the cap, and the number of pages is the range length divided by the cap, rounded up.

For an 11-line range with a cap of 5, that is $\lceil 11/5 \rceil = 3$ pages: lines 10–14, lines 15–19, and line 20. Here $\lceil \cdot \rceil$ is the ceiling function, rounding up to the next whole number. Three reads instead of one, each bounded, each checked. The total lines read is 11 — exactly the range — and no line is read twice, because each page starts where the last one ended.

Compare that with the naive alternative: re-reading the whole range from the start every time, because the agent forgot where it stopped. Three reads of the same 11-line range cost 33 lines, and the agent has seen lines 10–14 three times. The saving from paging is not in the first read.

It is in every read after the first, and it grows with the number of reads. A window that returns its line numbers — the `(line_number, line_text)` pairs from Section 4 — makes paging possible, because the caller always knows where the last page ended. A window that returned bare texts would not.

There is a cost to paging too, and it is worth naming: each page is a separate read, and each read has a fixed overhead — a tool call, a round trip, a moment of the model's attention. Three pages cost three overheads where one whole-range read costs one. The trade is real: small caps mean many cheap pages, large caps mean few expensive ones.

The right cap is the one that balances the two, and it depends on the task. A cap of 5 on an 11-line range is three pages; a cap of 11 is one page. Neither is wrong in general. What is wrong in general is a read with no cap at all, because then the overhead is zero and the content is unbounded — and unbounded content is the cost that actually breaks budgets.

Notice the pattern across Sections 8 and 9. Both are the same kind of argument: a small per-read cost, repeated across a task, becomes a structural problem. The response is also the same in both cases: do not just try harder. Change the structure — bound each read, page through what remains, merge what overlaps. That is what context engineering is.

<a name="chapter-section-10"></a>

## 10. Windows, AST spans, and whole files

Three ways to read code sit on the same spectrum, and choosing between them is easier once you have seen the window working. They differ in one thing: how much they assume about what you need.

A **whole-file read** takes everything. It is simple, it never truncates, and it is the right choice when the file is small or when the agent genuinely needs the whole file — a 20-line configuration file, a short script. Its weakness is the one from Section 1: the cost scales with the file, not with the question, and a 4,000-line file costs 4,000 lines for an 11-line question.

A **file window** takes a declared range with a cap. It is the right choice when the agent knows which lines it needs — because an index gave it a span, or because the previous window's flag told it where to continue. Its weakness is the one Section 5 named: it returns only what was asked for, so an agent that asks for the wrong range reads the wrong lines with full confidence. The window is only as good as the range it is given.

An **AST-span read** is a window whose range comes from the index: the span of a definition, lines 10–20 because the definition lives there. It is the right choice when the agent knows the name of the thing it wants, because the span is exact — no more, no less. Its weakness is that it depends on the index being fresh and the span being right, which is Lesson 59's problem, not this chapter's.

These three compose. Use the index to find the span, the window to read the span, and the whole-file read when the file is small enough that the distinction does not matter. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Start with the smallest read that can answer the question. Widen the range only when the flag says there was more, or when the evidence says the answer is elsewhere. Never read a whole file to answer a question about eleven lines, and never read eleven lines to answer a question about a whole file.

The common failure is the reverse: reading the whole file "just in case", because the agent is unsure what it needs. The uncertainty is real, but the whole-file read does not resolve it — it just pays for it. Read the smallest window that could contain the answer, check the flag, and let the evidence decide the next read.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real context.

> **Misunderstanding 1 — "Lines 10–20 is ten lines."** No. It is eleven lines: $20 - 10 + 1 = 11$. The $+1$ is the inclusive endpoint, and forgetting it is the off-by-one error. Every range count in this chapter has the $+1$, and every cap has the matching $-1$.

> **Misunderstanding 2 — "Truncated means the cap was reached."** No. Truncated means lines were omitted. A cap of 11 on an 11-line range reaches the cap exactly and returns `False`, because nothing was omitted. The flag reports omission, not cap usage.

> **Misunderstanding 3 — "A False flag means the read was complete."** Not quite. It means the range was complete — everything the range contained was returned. It does not mean the range was the right range. An agent that asked for the wrong lines gets a complete answer to the wrong question, and the flag cannot save it.

> **Misunderstanding 4 — "An empty window is an error."** No. An empty window is the answer "this range contains nothing". A range past the end of the file returns `([], False)`, and the `False` is correct: nothing was omitted, because there was nothing there. Handle the empty window as an answer, not as a failure.

> **Misunderstanding 5 — "The cap is a suggestion."** No. The cap is a budget. A window with a cap of 5 returns at most 5 lines, and the flag says when that bound cut something off. A cap the caller ignores is not a cap, and a read with no cap is a read whose cost scales with the file.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of counting a range by hand before trusting it.

### Q1 · Beginner: count the range

**Question.** A file has 30 lines. How many lines are in the range $(10, 20)$ inclusive, and how many in the range $(15, 15)$? Here the range endpoints are both inclusive.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The count is $\text{end} - \text{start} + 1$. For $(10, 20)$: $20 - 10 + 1 = 11$ lines. For $(15, 15)$: $15 - 15 + 1 = 1$ line — a range that starts and ends on the same line contains exactly that line, not zero lines.

**Answer.** 11 lines and 1 line.

**What this teaches.** The $+1$ is the difference between counting lines and measuring a distance. A distance from 10 to 20 is 10; a count of lines from 10 through 20 is 11. Every off-by-one error in this chapter is a confusion between those two numbers.

</details>

### Q2 · Calculation: cap and flag

**Question.** A file has 30 lines. For the range $(10, 20)$ with caps $M = 3$, $M = 11$, and $M = 12$, compute the last line returned, the number of lines returned, and the truncated flag. Here $M$ is the cap and the range is inclusive.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The clipped end is $\text{stop} = \min(20, 30) = 20$. The capped end is $\text{cap} = \min(20, 10 + M - 1)$. For $M = 3$: $\text{cap} = \min(20, 12) = 12$, $\text{returned} = 12 - 10 + 1 = 3$, $\text{truncated} = (12 < 20) = \text{True}$.

For $M = 11$: $\text{cap} = \min(20, 20) = 20$, $\text{returned} = 20 - 10 + 1 = 11$, $\text{truncated} = (20 < 20) = \text{False}$. For $M = 12$: $\text{cap} = \min(20, 21) = 20$, $\text{returned} = 11$, $\text{truncated} = \text{False}$ — the extra cap buys nothing, because the range only contains 11 lines.

**Answer.** $M = 3$: last line 12, 3 lines, `True`. $M = 11$: last line 20, 11 lines, `False`. $M = 12$: last line 20, 11 lines, `False`.

**What this teaches.** The cap binds only when it is smaller than the range. A cap larger than the range is harmless but useless, and a cap exactly equal to the range is the boundary: one line less and the flag flips to `True`. Test the boundary, because the boundary is where the flag changes meaning.

</details>

### Q3 · Coding: implement and test the window

**Question.** Implement `window(text, start, end, max_lines)` and add tests for a truncated read, a read past the end of the file, and one invalid input.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The reference implementation is in [solution.py](solution.py): validate the inputs, clip the end to the file length, apply the cap, return the pairs with the flag. The tests in [test_lab.py](test_lab.py) check the truncated case — `window("a\nb\nc\nd", 2, 4, 2)` must return `([(2, "b"), (3, "c")], True)` — the clipped case, the empty case, and one invalid input: `window("a", 0, 1, 1)` must raise `ValueError`.

Add a second invalid-input test of your own: a cap of zero must raise, because a window that may return zero lines is a read that cannot return anything.

```python
def test_invalid_cap(self):
    with self.assertRaises(ValueError):
        window("a", 1, 1, 0)
```

**What this teaches.** The guard clause is part of the contract, not decoration. A test that only checks correct ranges cannot catch an implementation that silently accepts a cap of zero or a start of zero. Negative tests — tests that something *must* fail — are how you prove the guard works.

</details>

### Q4 · Intermediate: merging windows

**Question.** Three windows are requested, in half-open form: $[5, 10)$, $[8, 12)$, and $[20, 22)$. Merge the overlaps. How many unique lines are returned, and how many lines were requested in total? Here $[a, b)$ contains lines $a$ through $b - 1$.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The length of $[a, b)$ is $b - a$. The three windows request $5 + 4 + 2 = 11$ lines. The first two overlap on lines 8 and 9, so they merge into $[5, 12)$, which contains $12 - 5 = 7$ lines. The third window does not touch the merged one, so it stays as $[20, 22)$, with $22 - 20 = 2$ lines. The merged set is $[5, 12)$ and $[20, 22)$, with $7 + 2 = 9$ unique lines.

**Answer.** 9 unique lines; 11 lines requested; 2 lines saved by merging.

**What this teaches.** Overlap is duplicated cost. An agent that reads three overlapping windows separately pays for the shared lines twice, and the merge is what recovers the difference. The saving is small when windows barely overlap and large when they overlap heavily — which is exactly when the agent is re-reading the same definition from different directions.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that bounded reads actually help an agent fix bugs, rather than merely returning fewer lines?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze a small repository snapshot with known bugs, each labeled with the lines that must change. Run two agents that differ only in reading: one reads bounded windows — a span from the index, then pages while the flag is `True` — and the other reads whole files.

Use the same model, the same prompts, and the same budgets. Record, per bug: whether the correct lines were edited, how many lines were read before the edit, and how many reads hit the truncation flag. Then inject a hard case — a definition whose signature is on the last line of the first window and whose body is on the first line of the next — and repeat.

The windowed agent should edit the right lines more often and read fewer lines in total, and the flag should be checked on every read. If the windowed agent ignores the flag and edits on partial evidence, say so in the report: the mechanism is only as honest as the caller that checks it.

**Limits.** A frozen snapshot establishes mechanism behavior, not production performance. It has no stale reads, no files that change mid-task, no token pricing, and no concurrent edits. A real codebase has all four, and any of them can dominate the effect of the window. State these limits in the report, alongside the results, and do not present toy numbers as evidence about production context cost.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

A file window is a bounded read: lines `start` through `end`, both inclusive, clipped to the file and capped at `max_lines`, returned as `(line_number, line_text)` pairs with a flag that says whether the cap cut anything off. The range $(10, 20)$ contains $20 - 10 + 1 = 11$ lines, and the cap arithmetic `start + max_lines - 1` carries the matching $-1$ — forgetting either one is the off-by-one error.

The flag is `True` exactly when lines were omitted, not when the cap was merely reached, and it is the only thing that makes a bounded read honest: without it, a partial read looks complete. The formulas are two lines — $\text{stop} = \min(\text{end}, N)$ and $\text{cap} = \min(\text{stop}, \text{start} + M - 1)$ — and every edge case, including the empty window with a `False` flag, follows from them.

Overlapping windows merge into fewer unique lines — $[5, 10)$, $[8, 12)$, and $[20, 22)$ become 9 unique lines out of 11 requested — and paging through a long range costs one line per line of the range, never twice. And a window is only as good as the range it is given: it returns exactly what was asked for, so the caller must choose the range well and check the flag before acting.

**Self-check.** Can you compute the returned lines and the flag for a range and a cap without looking at the table? Can you merge three overlapping windows by hand and say how many lines were saved? Can you explain why a silent cap is worse than a flag, and why a raising cap is unusable?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 60-file-windows --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into revision-bound reads and comparative window strategies. Lesson 61 turns the read into an edit — the point where knowing which lines you saw becomes proving which version you saw.
