<!-- landing-page -->
# Weighted LRU: when entries are not all the same size

[中文版](README.zh-CN.md) · [Course home](../../README.md)

**Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)**

The textbook chapter is the complete treatment of this lesson: the story, the definitions, the worked examples, the failure modes, the mathematics, and exercises Q1–Q5 with full solutions. This page is only a landing page; all teaching lives in the textbook. Start with the textbook chapter; use this page to run the lab.

**Level:** L4 · **Suggested time:** 90–180 min with the exercises · **Prerequisites:** Lesson 56 (prefix cache), especially caching basics

## What you will learn

- What capacity, weight, size, recency, and admission mean, and how they fit together.
- Why a count limit cannot bound memory when entries differ in size.
- How the byte-budget invariant is maintained: check before storing, subtract on replacement, evict until it fits.
- Why an oversized entry is refused with the cache untouched.
- How a single read changes the eviction order and saves a hot entry.
- How to read a hit-rate comparison fairly: hits, byte-hits, evictions, and peak bytes held.
- Why eviction is O(1) amortized even though one put can evict many entries.
- What eviction regret is, and why one large arrival can destroy many hot hits.
- What the size counter does not count: per-entry overhead in real memory.
- How count LRU, byte LRU, and size-aware admission compare, and when to add each.

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] I can trace the capacity-5 cache and the 9-byte arrival by hand.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.

## Run the lab

1. Read [exercise.py](exercise.py) and [test_lab.py](test_lab.py), and predict each test result before running anything.
2. Implement `Cache` in [exercise.py](exercise.py): a byte budget, recency on read, subtract-on-replace, and refuse oversized values without mutating the cache.
3. Run the acceptance tests against your implementation with the `--exercise` command below.
4. Add at least two negative or boundary cases to the tests.
5. Compare your approach with the reference only after attempting the lab.

```bash
# From the repository root: run the acceptance tests against the reference solution
python scripts/check.py 80-weighted-lru

# Run the same tests against your own implementation in exercise.py
python scripts/check.py 80-weighted-lru --exercise
```

The first command runs the tests against the reference solution; the second runs the same tests against your implementation. Both must pass.

If a test fails, read the failure message first: it names the contract that broke.

Stretch assignment: replay the Section 6 trace under count LRU and byte LRU; add a size-aware admission rule and report hits, byte-hits, evictions, and peak bytes. The reference design is in the textbook, §12, Q4.

## Links

- Full textbook chapter: [TEXTBOOK.md](TEXTBOOK.md) · [完整教材](TEXTBOOK.zh-CN.md)
- Hands-on lab: [exercise.py](exercise.py)
- Reference solution: [solution.py](solution.py)
- Acceptance tests: [test_lab.py](test_lab.py)
- Advanced reading: [DEEP_DIVE.md](DEEP_DIVE.md) · [进阶研读](DEEP_DIVE.zh-CN.md)
