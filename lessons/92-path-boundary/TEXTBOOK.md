# Repository path containment and symlinks

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Advanced · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lesson 42, especially authority boundaries

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have a working containment check and a concrete sense of which paths it rejects. Second pass: Sections 5–9, then extend the lab with one new boundary case of your own. The mathematics in Sections 7 and 8 is the reason the code in Section 4 looks the way it does. Read them in that order and the canonical check will feel earned rather than imposed.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A tool that read the wrong file](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the containment check](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: why does the string check fail?](#chapter-section-6)
- [7. From code to set theory](#chapter-section-7)
- [8. The mathematics of escaping](#chapter-section-8)
- [9. The cost of resolving everything](#chapter-section-9)
- [10. Prefix check, canonical check, and real sandboxing](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A tool that read the wrong file

A tool may read only inside the project. How can it check where an innocent-looking name actually leads?

![Three-panel example: Resolve the authorized root — Use the canonical project path — Compare path components, not prefixes. / An ordinary target — Resolved path stays inside — Pass the containment check. / An out-of-root target — Resolved path lands outside — Deny the read.](../../docs/diagrams/textbook/92-mobile-example.svg)
**Figure 92.1.** Deny the read.

Imagine you build a coding assistant. A user asks it to read a file in their project, and the assistant calls a file-reading tool with a path the model suggested. Most of the time the path is ordinary: `src/a.py`, `README.md`, `tests/test_lab.py`. The tool opens the file, returns the contents, and everyone is happy.

Now suppose the model suggests the path `../secret.txt`. The two dots mean "go up one directory". If the project lives at `/repo`, then `../secret.txt` resolves to `/secret.txt`, which is outside the project. A tool that joins the path to the root and opens the result without checking has just read a file it was never authorized to read. The user asked for a file in the project. The tool read a file outside it.

It gets worse. Suppose the model suggests `/etc/passwd`, an absolute path. A tool that trusts the suggestion opens a system file. Or suppose the project contains a symlink, a special file that points somewhere else: `/repo/link` points to `/tmp/external`. The path `/repo/link/outside` looks as if it lives inside the project, because its text starts with `/repo/`. But the file it reaches lives in `/tmp/external`, outside the project entirely.

None of these attacks needs a clever exploit. Each one is a short string, and each one defeats a tool that treats a path as text. The fix is also small, but it has to be exactly right: resolve the path to its real location, including every symlink, and then check that the real location is inside the trusted root. That check is this chapter.

> **Key idea.** Authorize the canonical path, not the text of the path. The text can lie: two dots can climb out, a sibling name can share a prefix, a symlink can point anywhere. The resolved location cannot lie, because it is where the file actually is. If you remember one sentence from this chapter, remember that one.

The rest of this chapter is the engineering that makes that sentence true: how the check is built, which inputs it rejects, why the obvious string check fails, what it costs, and where it stops being enough.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any code, there are five ideas. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and the containment check will look like a string trick.

### root

A root is the one directory a tool is allowed to read from. In this chapter the root is written as $B$, for "base". Here $B$ is a directory such as `/repo`, and every path the tool opens must resolve to a location inside $B$ or to $B$ itself. The root is trusted by configuration, not by the model: the model never chooses it.

### relative path

A relative path is a path with no leading slash, interpreted starting from the root. Here a relative path such as `src/a.py` names a file by walking down from the root, and a component of `..` walks back up one level. A relative path is a request, not a location: it says where to go, and the filesystem decides where that ends up.

### canonical path

A canonical path is a path with every `.` and `..` removed and every symlink replaced by the location it points to. Here the canonical path is the real location of the file, written as an absolute path with no shortcuts left in it. Two different texts can have the same canonical path: `src/../src/a.py` and `src/a.py` are the same file, and only the canonical form shows it.

### containment

A target path is contained in the root when the root is an ancestor of the target, compared component by component. Here containment is a fact about the two canonical paths: the root's components must be a prefix of the target's components, where a component is one name between slashes. Section 7 makes this precise, because the word "prefix" is exactly where the naive check goes wrong.

### symlink

A symlink is a filesystem entry that points to another location, so that opening the symlink opens the other location instead. Here a symlink is a redirect stored on disk: `/repo/link` can point to `/tmp/external`, and then the path `/repo/link/outside` reaches `/tmp/external/outside`. A check that never resolves symlinks cannot see this, which is why the check must resolve first and compare second.

Notice what is missing from these definitions. There is no mention of permissions, users, or operating system sandboxes. That is deliberate. This chapter isolates one component — the containment check — and studies it until it is boring. A production sandbox adds the other pieces around it, and Section 10 says exactly which pieces those are.

One more distinction, because it prevents a common confusion later: this check answers **where** a path points, not **whether** the caller may read it. A path inside the root can still hold secrets the caller should not see, and a path outside the root can be a public file. Containment is a boundary, not a permission system. Lesson 42 is about the permission side; this chapter is about the boundary side.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us run the check by hand for five candidates against the root `/repo`. Here `/repo` is the trusted root, and each candidate is a relative path a model might suggest. Take each case slowly, because every later section refers back to this table.

**Case 1 — an ordinary file.** The candidate is `src/a.py`. Joining it to the root gives `/repo/src/a.py`, and resolving changes nothing: there are no dots and no symlinks. The canonical target is `/repo/src/a.py`, which is inside `/repo`. The check allows it and returns the canonical path.

**Case 2 — a climb out.** The candidate is `../other`. Joining it to the root gives `/repo/../other`, and resolving removes the `..` by going up one level: the canonical target is `/other`, which is outside `/repo`. The check rejects it with `PermissionError("outside root")`. Here the text `../other` never mentions a location outside the project, but the resolved location is outside, and the resolved location is what matters.

**Case 3 — an absolute path.** The candidate is `/etc/passwd`. It starts with a slash, so it is not relative at all. The check rejects it immediately with `PermissionError("absolute path")`, before resolving anything. An absolute path ignores the root entirely, so there is nothing to join it to.

**Case 4 — the sibling trap.** The candidate is `../repo2/a`. Resolving gives `/repo2/a`. Notice the trap: the string `/repo2/a` starts with the characters `/repo`, so a check that compares text prefixes would allow it. But `/repo2` is a sibling of `/repo`, not a child of it. Component by component, the first components are `repo2` and `repo`, which are different names. The check rejects it with `PermissionError("outside root")`.

**Case 5 — a symlink escape.** The candidate is `link/outside`, where `/repo/link` is a symlink pointing to `/tmp`. The text looks contained: it starts with `/repo/link/`. But resolving follows the symlink, and the canonical target is `/tmp/outside`. The check rejects it with `PermissionError("outside root")`. This is the case the string check can never catch, because the text contains no hint that a redirect exists.

| Candidate | Canonical target | Verdict |
|---|---|---|
| `src/a.py` | `/repo/src/a.py` | Allowed |
| `../other` | `/other` | Rejected: outside root |
| `/etc/passwd` | Not resolved | Rejected: absolute path |
| `../repo2/a` | `/repo2/a` | Rejected: outside root |
| `link/outside`, with `link` pointing to `/tmp` | `/tmp/outside` | Rejected: outside root |

Three things in this table deserve attention.

First, **the verdict always follows the canonical target, never the candidate text**. Cases 2, 4, and 5 all look different as text — dots, a sibling name, a symlink — but they fail for the same reason: the resolved location is outside the root. One rule covers all three, which is why the implementation is short.

Second, **the absolute path is rejected before resolution**. There is no canonical target to compare, because an absolute path does not start from the root. Rejecting it early is also cheaper: no filesystem work happens at all.

Third, notice what the check does not do: it does not open the file. Resolving a path and opening a file are different operations, and the check only does the first. Whether the file exists, whether it is readable, and what happens between the check and the open are separate questions. Section 5 takes them up.

<a name="chapter-section-4"></a>

## 4. Building the containment check

Here is the complete teaching implementation. It is seven lines long, and you should read every one of them, because there is nothing else hiding behind it — no configuration, no hidden state, no magic.

```python
def resolve_inside(root,relative):
    from pathlib import Path
    base=Path(root).resolve(strict=True);r=Path(relative)
    if r.is_absolute():raise PermissionError("absolute path")
    target=(base/r).resolve()
    if not target.is_relative_to(base):raise PermissionError("outside root")
    return target
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

`base=Path(root).resolve(strict=True)` turns the root into its canonical form, and `strict=True` means the root must exist: if the root is missing, `resolve` raises `FileNotFoundError` instead of returning a guess. Here `base` is the canonical root, and `strict=True` is the insistence that a trusted root must be a real directory. A root that does not exist cannot contain anything, so failing loudly is correct.

`r=Path(relative)` turns the candidate text into a path object, without resolving it yet. Nothing is checked at this point. The candidate is still just a request.

`if r.is_absolute():raise PermissionError("absolute path")` rejects absolute candidates before any filesystem work. Here `is_absolute()` is true when the path starts with a slash, and `PermissionError` is the error that says "you may not do this", as opposed to `ValueError`, which would say "this input is malformed". The distinction matters: an absolute path is not a typo. It is a request to ignore the root, and the right response is a permission error.

`target=(base/r).resolve()` joins the candidate to the canonical root and resolves the result. Joining first is essential: `(base/r)` is the candidate interpreted from the root, and `.resolve()` then removes every `.` and `..` and follows every symlink, producing the canonical target. Here `target` is the real location the candidate points to. This one line does all the work the string check cannot do.

`if not target.is_relative_to(base):raise PermissionError("outside root")` is the containment test itself. Here `is_relative_to(base)` is true exactly when the canonical target is the root itself or a descendant of it, compared component by component. A sibling such as `/repo2` fails this test even though its text starts with `/repo`, because `repo2` and `repo` are different components. If the test fails, the function raises `PermissionError("outside root")` and returns nothing.

`return target` hands back the canonical path. Returning the resolved path, rather than the original text, is a deliberate choice: the caller should open the path that was checked, not the path that was requested. If the caller opened the original text instead, a symlink could change between the check and the open, and the checked location would not be the opened location. Returning `target` closes that gap as far as a pure function can.

### Trying it with the five cases

Run the five cases from Section 3 through the function, in a temporary directory, and check that the answers match your hand computation:

```python
import tempfile
from pathlib import Path
from solution import resolve_inside

with tempfile.TemporaryDirectory() as td:
    base = Path(td) / "repo"
    (base / "src").mkdir(parents=True)
    assert resolve_inside(base, "src/a.py") == base / "src/a.py"
    for bad in ("../other", "/etc/passwd", "../repo2/a"):
        try:
            resolve_inside(base, bad)
        except PermissionError:
            pass
        else:
            raise AssertionError(f"{bad} should have been rejected")
    (base / "link").symlink_to(Path(td), target_is_directory=True)
    try:
        resolve_inside(base, "link/outside")
    except PermissionError:
        pass
    else:
        raise AssertionError("symlink escape should have been rejected")
```

These assertions are the contract, written as checks. The first line proves an ordinary file passes and returns the canonical path. The loop proves three different escapes all raise `PermissionError`. The last block proves a symlink escape raises too. Run them with `python scripts/check.py 92-path-boundary --exercise` after implementing [exercise.py](exercise.py).

### What this code is not

This is not a sandbox. Nothing here isolates a process, restricts a system call, or controls what a program can do after the check. This is not an access control list: it does not know which user is asking, or which files inside the root are sensitive. And this is not a race-proof guarantee: if a symlink changes after the check, the checked path and the opened path can differ. Section 5 explains why that is a deliberate teaching boundary and what production must do instead.

That spareness is the point. When you later use a real sandbox, it will do many things at once: mount namespaces, permission bits, descriptor-relative opens. Each of those features will be easier to understand because you have already seen the seven lines underneath. Sandboxes add isolation. They do not change the containment question.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A check that only works when the input is clean is a demo. The interesting part of the design is the failure modes, because a tool meets far more confusing paths in production than clean ones. There are five failure modes in this chapter, and one silent danger outside the code.

**Absolute paths.** A candidate starting with a slash ignores the root entirely. The check rejects it before resolving, with `PermissionError("absolute path")`. The test in [test_lab.py](test_lab.py) checks one of these: `resolve_inside(Path.cwd(), "/")` must raise `PermissionError`, because `/` is absolute. Note the error is raised even though `/` is a real directory: being real does not make it inside the root.

**Sibling prefixes.** The string `/repo2/a` starts with the characters `/repo`, so a text-prefix check allows it. The component check rejects it, because `repo2` is not `repo`. This is the single most common bug in hand-rolled containment checks, and it is worth testing explicitly: build a root `/repo` and a sibling `/repo2`, and confirm the sibling is rejected. A check that passes the dots test but fails the sibling test is still broken.

**Symlink escapes.** A symlink inside the root can point outside it, and only resolution follows the redirect. The test in [test_lab.py](test_lab.py) checks this: a symlink named `link` pointing at the temporary directory's parent must make `link/outside` raise `PermissionError`. But be precise about what the check does and does not do.

It resolves the symlink as it exists at check time. If the symlink is replaced after the check and before the open, the opened file can differ from the checked file. That is the time-of-check/time-of-use gap, and no pure path function can close it. Section 9 returns to it.

**A missing root.** The root is resolved with `strict=True`, so a root that does not exist raises `FileNotFoundError` before any candidate is examined. Measured on this machine, `resolve_inside("/tmp/AA-no-such-root-xyz", "a.py")` raises `FileNotFoundError` with the missing directory named in the message. That is the correct behavior: a check anchored to a directory that does not exist has nothing to anchor to, and guessing would be worse than failing.

**A nonexistent target.** Resolving a candidate that names no existing file still returns a canonical path: measured on this machine, `resolve_inside(base, "no/such/file.txt")` returns the joined path with dots removed, without raising. That is correct for an authorization check — the question is where the path points, not whether the file exists — but it means the caller must handle a missing file separately when it tries to open the result. Authorization and existence are two checks, not one.

> **Common mistake.** Checking the candidate text with a string prefix and calling it containment. The text `../repo2/a` passes a prefix check after naive normalization, and a symlink never appears in the text at all. If your check never calls `resolve`, it is not a containment check. It is a spelling check.

**The silent danger: the check is not the open.** The function returns a canonical path, and the caller opens it in a separate step. Between those two steps, the filesystem can change: a symlink can be swapped, a directory can be replaced. The check cannot prevent that, because it is a function that returns, not a lock that holds.

Production must open the file relative to a trusted directory descriptor, or run the whole operation inside an isolated mount, so that the checked location and the opened location are the same by construction. A pure function can only narrow the window. It cannot close it.

<a name="chapter-section-6"></a>

## 6. The hard question: why does the string check fail?

So far we have asserted that a text-prefix check is wrong. Now let us prove it, because the proof shows exactly which property of paths the string check ignores.

A path is not a string. A path is a sequence of components: names separated by slashes. The path `/repo/src/a.py` is the component sequence `(repo, src, a.py)`, where each element is one name. The path `/repo2/a` is the component sequence `(repo2, a)`. The string check compares characters; the containment check compares components. Those are different operations, and they disagree exactly when one component name starts with another component name.

Run the string check on the sibling case and watch it fail. In Python, `"/repo2/a".startswith("/repo")` evaluates to `True`, because the first five characters of `/repo2/a` are `/repo`. The string check concludes that `/repo2/a` is inside `/repo`. But compare components: the first component of the target is `repo2` and the first component of the root is `repo`, and `repo2` is not equal to `repo`. The target is not inside the root. The string check is wrong, and it is wrong because it compared five characters instead of one name.

The dots case fails the string check in the opposite direction. The candidate `../other` joined to the root gives the text `/repo/../other`, which starts with `/repo`, so the string check allows it. But the `..` component means "go up one level", so the real location is `/other`. The string check never evaluated the `..`. It compared text that still contained an instruction it had not carried out.

The symlink case fails the string check for a third reason: the redirect is not in the text at all. The candidate `link/outside` contains no dots, no sibling name, nothing suspicious. The string check allows it. But the filesystem says `/repo/link` points to `/tmp`, so the real location is `/tmp/outside`. No amount of text analysis can discover that, because the information lives on disk, not in the string. Only resolution reads the disk.

![Two houses /repo and /repo2, and a symlink trapdoor into /tmp](../../docs/diagrams/textbook/92-prefix-trap.svg)
**Figure 92.2.** The string check lets /repo2/a through because its first five characters are /repo, and a symlink silently drops the reader from /repo into /tmp.

> **Key idea.** A string check answers a question about spelling. Containment is a question about the filesystem. The two questions have different answers whenever a name shares a prefix, a component says "go up", or a symlink says "go elsewhere". Resolve first, and the three failure modes collapse into one comparison.

One more check makes the point concrete. The component test in the code is `target.is_relative_to(base)`, and for the sibling case `Path("/repo2/a").is_relative_to("/repo")` evaluates to `False`. That single `False` is the whole proof: the standard library compares components, not characters, and the answer is correct where the string check is wrong. If you ever reimplement this check by hand, reimplement the component comparison, not the string comparison.

<a name="chapter-section-7"></a>

## 7. From code to set theory

Up to now we have talked about the check as code. It is useful to step back and describe it as a statement about sequences, because the statement makes the design's promises explicit — and explicit promises can be tested.

Write the canonical root as a sequence of components $B = (b_1, b_2, \ldots, b_m)$, where $m$ is the number of components in the root and each $b_i$ is one name. Here $m$ counts names: for the root `/repo`, $m = 1$ and $b_1$ is `repo`; for the root `/home/user/repo`, $m = 3$. Write the canonical target the same way, as $T = (t_1, t_2, \ldots, t_n)$, where $n$ is the number of components in the target and each $t_j$ is one name.

Then containment is one sentence:

$$T \text{ is contained in } B \iff m \leq n \text{ and } t_i = b_i \text{ for every } i \leq m$$

Here $T$ is the canonical target path, $B$ is the canonical root path, $m$ is the number of components in the root, $n$ is the number of components in the target, $t_i$ is the $i$-th component of the target, $b_i$ is the $i$-th component of the root, and $\iff$ reads as "if and only if".

The condition has two parts: the target must be at least as deep as the root, so $m \leq n$; and the first $m$ components of the target must equal the root's components, one by one. Equality here is equality of names, not of characters: `repo2` does not equal `repo`.

Check the five cases against this definition. For `src/a.py` under `/repo`, the target is $T = (repo, src, a.py)$ with $n = 3$ and the root is $B = (repo)$ with $m = 1$: the first component matches, so the target is contained. For `../repo2/a`, the target is $T = (repo2, a)$ with $n = 2$: the first component is `repo2`, which does not equal `repo`, so the target is not contained.

For the symlink case, the target after resolution is $T = (tmp, outside)$: the first component is `tmp`, which does not equal `repo`, so the target is not contained. The same definition decides all three.

The definition also explains the edge case where the target equals the root. If $T = B$, then $m = n$ and every component matches, so the root itself is contained in the root. That is correct: reading the root directory itself is not an escape. And it explains why the check is done after resolution: the definition is a statement about canonical components, and only `resolve` produces canonical components.

Notice what the definition does not mention: dots, slashes, or symlinks. Those are all gone by the time the definition applies, because resolution has already consumed them. The definition is small because the work is done elsewhere. That division of labor — resolution normalizes, the definition compares — is the design. If you merge the two steps, you get the string check, and Section 6 showed where that leads.

<a name="chapter-section-8"></a>

## 8. The mathematics of escaping

Everything so far has been about one candidate at a time. Now step back and count, because counting shows how little room an attacker has — and how much room a careless check gives them.

Start with the dots. Suppose the root is $d$ components deep, where $d$ is the depth: for `/repo`, $d = 1$; for `/home/user/repo`, $d = 3$. A candidate of $k$ leading `..` components climbs $k$ levels up from the root. To escape, the climb must go above the root and then come back down somewhere else, which needs $k > d$ in the general case — but the smallest escape is simpler than that.

One `..` from `/repo` already reaches `/`, the filesystem root, and from there any absolute location is reachable. So the minimum number of leading `..` components that escapes a root of depth $d$ is:

$$k_{\min} = d + 1$$

Here $k_{\min}$ is the smallest number of leading `..` components that can escape, and $d$ is the depth of the root in components. For `/repo` with $d = 1$, $k_{\min} = 2$: the candidate `../../etc/passwd` climbs twice and reaches `/etc/passwd`. For `/home/user/repo` with $d = 3$, $k_{\min} = 4$. The formula says the escape distance grows with depth, but slowly: a root ten levels deep still escapes with eleven dots. Depth is not security. It is a speed bump.

Now count the work the check does. Resolving a path visits each component once, so the cost grows linearly with the number of components. Measured on this machine, in a temporary directory, 200 calls each:

| Path depth | Mean time per call |
|---|---|
| 1 component | 120 microseconds |
| 10 components | 235 microseconds |
| 50 components | 947 microseconds |

These are measured times on one machine, not a benchmark: they include the filesystem lookups that resolution performs, and they will differ on other machines and other filesystems. But the shape is the point: the cost grows with depth, roughly linearly, and even a 50-component path resolves in under a millisecond. A containment check is cheap compared to opening the file it authorizes, let alone compared to calling a model. There is no performance reason to skip it.

![Staircase of depth 1, 3 and 10 with dots escaping each house](../../docs/diagrams/textbook/92-depth-stairs.svg)
**Figure 92.3.** Deeper paths cost more to resolve (depth 1, 3, 10), but depth only slows the escape; it never blocks it.

The counting also bounds the attacker's options in a useful way. A candidate that stays inside the root can have any number of `..` components, as long as it never climbs above the root: `src/../src/a.py` is fine, and `a/b/../../c` is fine. The check does not count dots. It resolves them and compares the result. That is why the check is one comparison instead of a dot-counting rule: counting dots is a heuristic about the text, and resolution is the fact about the location.

<a name="chapter-section-9"></a>

## 9. The cost of resolving everything

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what happens when the check runs on every tool call, which is exactly what a coding agent does.

The check resolves two paths: the root and the candidate. The root is the same on every call, so a production implementation resolves it once and reuses the result. The candidate is different on every call, so it is resolved every time. The per-call cost is therefore one resolution of a short path, which Section 8 measured at roughly 120 to 950 microseconds depending on depth.

Against a model call that takes seconds, that cost is noise. Against a local file read that takes tens of microseconds, it is the dominant cost — but it is the cost of the safety boundary, and skipping it to save a fraction of a millisecond is the wrong trade.

The real cost is not time. It is the window between the check and the open. The check returns a canonical path, and the caller opens it later. In that window, the filesystem can change. The window is small — microseconds, if the caller opens the path immediately — but it is not zero, and an attacker who controls a symlink inside the root can try to swap it inside the window.

This is the time-of-check/time-of-use gap from Section 5, and it is a property of the design, not a bug in the code: any check-then-open sequence has one.

Whether the gap matters depends on the threat model, and the threat model is a decision, not a derivation. If the model suggesting paths is untrusted and the filesystem is shared with an attacker who can swap symlinks, the gap matters, and the fix is structural: open the file relative to a directory descriptor that was validated once, or run the tool inside an isolated mount where the attacker cannot reach the symlink at all.

If the paths come from the user and the filesystem is not shared with an attacker, the gap is a teaching note, not a vulnerability. The honest statement is one sentence: this chapter's check proves where a path points at check time, and nothing about where it points at open time.

That is also why the function returns the canonical target instead of a boolean. A boolean would force the caller to re-derive the path to open, reopening the gap wider. Returning the checked path lets the caller open exactly what was checked, immediately. The remaining gap is the time between the return and the open, which the caller can minimize by opening at once. The design cannot close the gap. It can only make it small and visible.

Notice the pattern across Sections 8 and 9. Both are the same kind of argument: a mechanism that looks like a guarantee — the containment check, the resolved path — turns out to have a cost and a limit, and the limit is managed by measurement and by structure rather than by faith. That is what path engineering is: the check gives you a boundary, and the opening discipline tells you whether the boundary held.

<a name="chapter-section-10"></a>

## 10. Prefix check, canonical check, and real sandboxing

Three approaches sit on the same spectrum, and choosing between them is easier once you have seen the canonical check working. They differ in one thing: what they compare, and when.

A **lexical prefix check** compares the candidate text with the root text, sometimes after removing `.` and `..` by string manipulation. It is simple, it is fast, and it is wrong in exactly the three ways Section 6 proved: sibling names share prefixes, `..` components are instructions rather than text, and symlinks are invisible to it.

Use it for nothing that matters. Its only honest use is as a fast pre-filter before the real check — and even then, a rejected candidate must be rejected for the right reason, by the real check.

The **canonical check** in this chapter resolves the root and the candidate, then compares components. It is correct on a stable filesystem: it rejects dots, siblings, absolute paths, and symlink escapes, all with one comparison. Its weakness is the one Section 9 named: it checks a moment in time, and the filesystem can change after the check.

It is also blind to permissions inside the root — a contained path can still be sensitive. Use it as the authorization boundary for tools that read files, and pair it with opening the returned path immediately.

**Real sandboxing** removes the gap instead of narrowing it. It runs the tool in an isolated mount where the only visible files are the ones inside the root, or it opens files relative to a trusted directory descriptor so that a swapped symlink cannot redirect the open, or it restricts the process with operating-system permissions so that the process cannot reach outside files at all.

Its weakness is cost and complexity: mounts and descriptors are platform-specific, harder to test, and harder to debug. Sandboxing is the method you deploy. It is rarely the method you prototype.

These three compose in layers, not in competition: the canonical check is the rule, and the sandbox is the enforcement. The rule says which locations are allowed. The enforcement makes sure the rule cannot be bypassed between the check and the open. The rule for choosing is simple, and it is worth memorizing:

![Three cake layers: cracked string check, canonical check fence, sandbox dome](../../docs/diagrams/textbook/92-defense-cake.svg)
**Figure 92.4.** The string check cracks, the canonical check fences, and the sandbox domes the whole cake: the rule names the boundary, enforcement makes it hold.

> **Key idea.** Start with the canonical check, and open the path it returns at once. Add descriptor-relative opens or an isolated mount when the threat model includes an attacker who can change the filesystem between the check and the open. Never substitute a string check for the canonical check to save time.

The common failure is the reverse: shipping the string check because it passed the obvious tests — ordinary files and one `..` case — and discovering the sibling and symlink cases in production, from a user who did not mean to attack anything.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real files.

> **Misunderstanding 1 — "If the path starts with the root, it is inside the root."** No. The string `/repo2/a` starts with `/repo`, and `/repo2` is a sibling, not a child. Starting with the same characters is not the same as sharing the same components. Compare components, not characters.

> **Misunderstanding 2 — "Removing `..` from the text is the same as resolving."** No. Text manipulation cannot follow a symlink, because the symlink lives on disk. It also cannot tell whether a `..` climbs out and comes back in, which is harmless, or climbs out and stays out, which is not. Only resolution knows where the path ends up.

> **Misunderstanding 3 — "A path that does not exist is safe to allow."** No. The check answers where a path points, not whether the file exists. A nonexistent path inside the root can be created later — by the tool itself, or by someone else — and then the allowed path points at a real file. Authorization and existence are separate questions.

> **Misunderstanding 4 — "The check proves the open is safe."** No. The check proves where the path pointed at check time. If a symlink changes before the open, the open can reach a different file. The check narrows the window. It does not close it. Closing it needs descriptor-relative opens or an isolated mount.

> **Misunderstanding 5 — "Containment is the same as permission."** No. Containment says the file is inside the trusted directory. Permission says this caller may read this file. A secrets file inside the root is contained and still off-limits, and a public file outside the root is uncontained and still harmless. Both checks are needed, and neither replaces the other.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of tracing a path by hand before trusting a check.

### Q1 · Beginner: allow or reject

**Question.** Root `/repo`. For each candidate, say whether `resolve_inside` allows it, and name the canonical target or the error: `src/a.py`, `../other`, `/etc/passwd`, `../repo2/a`, and `link/outside` where `/repo/link` points to `/tmp`.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** `src/a.py` joins to `/repo/src/a.py` and resolves unchanged: allowed, target `/repo/src/a.py`. `../other` resolves to `/other`, outside the root: rejected with `PermissionError("outside root")`. `/etc/passwd` is absolute: rejected with `PermissionError("absolute path")` before resolution. `../repo2/a` resolves to `/repo2/a`, a sibling: rejected with `PermissionError("outside root")`. `link/outside` resolves through the symlink to `/tmp/outside`: rejected with `PermissionError("outside root")`.

**Answer.** Allowed: `src/a.py` only. Rejected: the other four, with the errors named above.

**What this teaches.** One rule decides all five cases: resolve, then compare components. If you answered any case from the text alone — especially the sibling or the symlink — you used the wrong rule.

</details>

### Q2 · Calculation: how many dots escape?

**Question.** The root is `/home/user/repo`. How many leading `..` components are needed to escape it? What about the root `/repo`? Here depth means the number of components in the root.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The escape formula from Section 8 is $k_{\min} = d + 1$, where $k_{\min}$ is the smallest number of leading `..` components that can escape and $d$ is the depth of the root. For `/home/user/repo`, the components are `home`, `user`, `repo`, so $d = 3$ and $k_{\min} = 3 + 1 = 4$: the candidate `../../../../etc/passwd` climbs four levels and reaches `/etc/passwd`. For `/repo`, $d = 1$ and $k_{\min} = 1 + 1 = 2$: the candidate `../../etc/passwd` climbs twice and reaches `/etc/passwd`.

**Answer.** Four dots escape `/home/user/repo`; two dots escape `/repo`.

**What this teaches.** Depth buys almost nothing: a root ten levels deep still escapes with eleven dots. Do not rely on a deep root as a defense. Rely on the check.

</details>

### Q3 · Coding: implement and test the check

**Question.** Implement `resolve_inside(root, relative)` and add tests for an ordinary file, a climb out, an absolute path, a sibling, and a symlink escape.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The reference implementation is in [solution.py](solution.py): resolve the root strictly, reject absolute candidates, join and resolve the candidate, compare components, return the canonical target. The tests in [test_lab.py](test_lab.py) check the climb out, the symlink escape, and the absolute path. Add the two missing cases yourself: an ordinary file must be allowed, and a sibling must be rejected.

```python
def test_ordinary_and_sibling(self):
    from pathlib import Path
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        base = Path(td) / "repo"
        (base / "src").mkdir(parents=True)
        self.assertEqual(resolve_inside(base, "src/a.py"), base / "src/a.py")
        with self.assertRaises(PermissionError):
            resolve_inside(base, "../repo2/a")
```

Trace the sibling case: `../repo2/a` joins to `/tmp/.../repo/../repo2/a` and resolves to `/tmp/.../repo2/a`, whose first components differ from the root's, so `is_relative_to` is `False` and the function raises `PermissionError`.

**What this teaches.** The sibling test is the one most implementations miss, because the dots test already passes and the author stops. A test suite for a boundary check must include the case that looks contained but is not.

</details>

### Q4 · Intermediate: the check is not the open

**Question.** A tool checks a path, gets the canonical target back, and then opens the original candidate text instead of the returned target. What can go wrong? Design the correct calling pattern.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference design.** Opening the original text reopens the gap the check closed. Between the check and the open, a symlink in the candidate can be swapped: the check resolved `link` to a directory inside the root, the attacker replaces `link` with a symlink to `/tmp`, and the open follows the new symlink outside the root. The checked location and the opened location differ, and the check is worthless.

The correct pattern is: open the returned canonical target, immediately, in the same operation if the platform allows it. Better still, open relative to a directory descriptor for the root, so that the open cannot leave the root even if a symlink changes. Best of all, run the tool in an isolated mount where outside files are not visible at all. Each step narrows the window further, and the last two close it by construction rather than by speed.

**Limits.** A pure path function cannot enforce any of this; it can only return the right path and document the discipline. The test suite can verify the function, but it cannot verify the caller's timing. That verification belongs to a review of the calling code, not to the unit tests.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that the containment check actually protects a file-reading tool, rather than merely passing its own unit tests?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Build a toy repository in a temporary directory with three traps: a sibling directory `/repo2` holding a secret, a symlink inside the root pointing outside, and a file outside the root reachable by `..`. Freeze a list of candidate paths, half benign and half escaping, including the tricky ones: `src/../src/a.py` (benign, dots that stay inside), `../repo2/a` (sibling), `link/outside` (symlink), and `/etc/passwd` (absolute).

Run the tool's read path — check plus open — against each candidate, and record whether the tool opened a file, and if so, which canonical location it opened. The acceptance criterion is exact: every benign candidate opens its file, and no escaping candidate opens anything. Then simulate the race: swap the symlink between the check and the open in a controlled fixture, and record whether the open follows the swapped link.

Report that result separately, as a limitation of the check rather than as a pass or a fail of the function.

**Limits.** A temporary-directory fixture establishes mechanism behavior, not production security. It has one user, no concurrent attacker, no mount namespaces, and no operating-system permissions. A real deployment needs the sandboxing from Section 10, and any claim about production safety must be tested against the deployed sandbox, not against this fixture. State these limits in the report, alongside the results.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

Authorize the canonical path, not the text: resolve every dot and every symlink first, then compare components. A string prefix check fails three ways — sibling names share characters, `..` is an instruction the text has not carried out, and symlinks are invisible in the text. The check itself is seven lines: resolve the root strictly, reject absolute paths, join and resolve the candidate, test component ancestry, return the canonical target.

Escaping is cheap — a root $d$ components deep escapes with $d + 1$ dots — and checking is cheap too, roughly 120 to 950 microseconds for depths of 1 to 50 components on the machine measured here. The check proves where a path points at check time, and the gap to the open must be closed by opening the returned path at once, or by descriptor-relative opens and an isolated mount.

And containment is a boundary, not a permission system: it says where a file is, not who may read it.

**Self-check.** Can you explain why `/repo2/a` is outside `/repo` without mentioning characters? Can you trace a symlink escape by hand, and say which line of the code catches it? Can you write a new boundary test, add it to the tests, and show it failing on a string-prefix implementation?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 92-path-boundary --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into filesystem race limits and layered sandbox design. Lesson 93 turns from one path to many tests: given a change, which tests are worth running under a time budget — the point where a single boundary decision becomes a selection problem.
