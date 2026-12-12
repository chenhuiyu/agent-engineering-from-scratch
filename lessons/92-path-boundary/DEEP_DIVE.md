# Canonical paths and filesystem race limits

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

Textual prefix checks fail because /repo2 is not inside /repo. Resolve components including symlinks, then compare path ancestry. This still has time-of-check/time-of-use risk if an attacker changes symlinks after validation. Actual sandboxing needs OS-level permissions, isolated mounts and race-resistant open relative to trusted directory descriptors where supported. Restrict writes separately from reads.

## 2. Worked counterexample

Root /repo, candidate ../repo2/a passes naive startswith after normalization but escapes. A symlink /repo/link→/tmp/external also escapes despite lexical containment. Canonical check rejects both in a stable filesystem.

## 3. Layered experiment and research

Use temporary local directories to test nested paths, sibling prefixes, absolute paths, symlinks and nonexistent targets. Compare lexical vs resolved containment; describe a simulated check/use race without modifying external files. Write threat model for read-only tools, trusted roots and sandbox limitations.

Complete the original [exercise](exercise.py) with `python scripts/check.py 92-path-boundary --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** Root /repo, candidate ../repo2/a or /repo/link pointing outside. Which allowed by robust stable-filesystem check?

<details><summary>Reference answer</summary>

Neither. /repo2 is not a descendant, symlink resolves outside. Check read and write separately; race-resistant descriptor-relative operations or isolation are needed beyond a simple resolved path check.

</details>

**Reference research design**

Use temporary directories for siblings, relative paths, symlinks and missing files; compare prefix vs canonical ancestry. Simulate check/use race in controlled fixture only. Define trusted roots and read/write policy, note platform limitations and OS sandbox requirement.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
