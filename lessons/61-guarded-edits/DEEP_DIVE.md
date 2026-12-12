# Optimistic edits and atomic replacement

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

An edit should bind to a file identity and expected content hash. Re-read before applying; if hash differs, report conflict rather than overwriting. Exact occurrence checks prevent ambiguous substitutions, but check+write must also be protected against races; atomic rename prevents partial file visibility, not concurrent lost updates by itself. Stage, validate syntax/tests, then publish with explicit approval.

## 2. Worked counterexample

Agent reads v1 'x=1'; collaborator changes y in v2. A replacement based on v1 would drop y if whole-file overwrite. Hash guard rejects even if target line unchanged; rebase/review is a separate operation.

## 3. Layered experiment and research

Simulate two editors, repeated target strings and syntax-invalid patches. Compare unguarded replace, exact hash guard and explicit three-way merge. Track lost updates, conflict detection and successful independent edits; verify original unchanged on failure and discuss filesystem locking.

Complete the original [exercise](exercise.py) with `python scripts/check.py 61-guarded-edits --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** Agent reads x=1, another edit changes x=2, agent proposes replacement x=1→x=3. What should happen?

<details><summary>Reference answer</summary>

Reject stale expected text/hash; refresh, understand concurrent change and produce a new patch. Blind replacing current line loses another edit. A no-op or mismatch must not be reported as successful change. Validate exact occurrence and path scope.

</details>

**Reference research design**

Build temp repo fixtures with matching, stale, ambiguous and overlapping edits. Validate before any write, apply to copy and run regression tests, then atomic publish with revision check. Compare blind vs guarded on interleaved changes; report rejected edits and lost updates. OS sandbox separate from string path validation.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
