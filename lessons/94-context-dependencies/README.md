<!-- landing-page -->
# Dependency-aware context packing

[中文版](README.zh-CN.md) · [Course home](../../README.md)

**Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)**

The textbook chapter is the complete treatment of this lesson: the story, the definitions, the worked examples, the failure modes, the mathematics, and exercises Q1–Q5 with full solutions. This page is only a landing page; all teaching lives in the textbook. Start with the textbook chapter; use this page to run the lab.

**Level:** Advanced · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lesson 08, especially context engineering

## What you will learn

- What an item, a dependency, a closure, a budget, and marginal density are, and how they fit together.
- Why a snippet's price is the price of its closure, not the price of its text.
- Why two snippets that share a prerequisite cost less together than apart.
- Why independent sorting by value per cost fails, and what it gets wrong twice.
- How many feasible subsets a small dependency graph has, and why exact search costs two to the power of the item count.
- How far greedy packing can fall short of the optimum, and which tie-break decides it.
- What packing itself costs, and when the tokens it saves are worth the risk.
- Why cycles terminate, why zero-value items are never picked alone, and why a missing prerequisite is a hard failure.
- Why authorization applies to every node in a closure, not just to the item asked for.
- How to test a packer, including cycles and the integer-budget guard.

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] I can compute closures and trace a packing by hand.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Run the lab

1. Read [exercise.py](exercise.py) and [test_lab.py](test_lab.py), and predict each test result before running anything.
2. Implement `pack(items, deps, budget)` in [exercise.py](exercise.py): validate the graph, define the closure walk with a visited set, then loop, picking the highest marginal-density feasible closure until none remains.
3. Run the acceptance tests against your implementation with the `--exercise` command below.
4. Add at least two negative or boundary cases to the tests.
5. Compare your approach with the reference only after attempting the lab.

```bash
# From the repository root: run the acceptance tests against the reference solution
python scripts/check.py 94-context-dependencies

# Run the same tests against your own implementation in exercise.py
python scripts/check.py 94-context-dependencies --exercise
```

The first command runs the tests against the reference solution; the second runs the same tests against your implementation. Both must pass.

If a test fails, read the failure message first: it names the contract that broke.

Stretch assignment: add a mandatory-first layer that packs required closures before the greedy rule runs, and an exhaustive oracle that reports the greedy gap on graphs of ten items or fewer. The reference design is in the textbook, §12, Q4 and Q5.

## Links

- Full textbook chapter: [TEXTBOOK.md](TEXTBOOK.md) · [完整教材](TEXTBOOK.zh-CN.md)
- Hands-on lab: [exercise.py](exercise.py)
- Reference solution: [solution.py](solution.py)
- Acceptance tests: [test_lab.py](test_lab.py)
- Advanced reading: [DEEP_DIVE.md](DEEP_DIVE.md) · [进阶研读](DEEP_DIVE.zh-CN.md)
