<!-- landing-page -->
# Change one module, find everything it can break

[中文版](README.zh-CN.md) · [Course home](../../README.md)

**Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)**

The textbook chapter is the complete treatment of this lesson: the story, the definitions, the worked examples, the failure modes, the mathematics, and exercises Q1–Q5 with full solutions. This page is only a landing page; all teaching lives in the textbook. Start with the textbook chapter; use this page to run the lab.

**Level:** L3 · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lesson 89, especially the import graph (Lesson 89)

## What you will learn

- What a dependency, a reverse edge, an impact set, a transitive closure, and a strongly connected component are, and how they fit together.
- How to build the reverse graph from a dependency map and traverse it breadth-first.
- Why the changed modules are always in their own impact set.
- How the `seen` set keeps a traversal with cycles from looping forever.
- How to compute an impact set in rounds, and when the rounds stop.
- Why direct dependents understate the impact, and by how much.
- How SCC condensation turns the graph into a DAG without changing any impact set.
- How the cost of the traversal stays linear in the size of the graph.
- How the size of the impact set decides how much test time it can save.
- How direct dependents, transitive closure, and coverage-assisted selection compare.
- How to test a traversal without any test suite: the contract is checkable from the code alone.

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] I can trace the rounds of a traversal by hand, including a cycle.
- [ ] I can tell a direct dependent from a transitive one, and say which question each answers.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Run the lab

1. Read [exercise.py](exercise.py) and [test_lab.py](test_lab.py), and predict each test result before running anything.
2. Implement `impact(dependencies, changed)` in [exercise.py](exercise.py): return the transitive closure of the changed set under reverse edges, including the changed set itself.
3. Run the acceptance tests against your implementation with the `--exercise` command below.
4. Add at least two negative or boundary cases to the tests.
5. Compare your approach with the reference only after attempting the lab.

```bash
# From the repository root: run the acceptance tests against the reference solution
python scripts/check.py 90-change-impact

# Run the same tests against your own implementation in exercise.py
python scripts/check.py 90-change-impact --exercise
```

The first command runs the tests against the reference solution; the second runs the same tests against your implementation. Both must pass.

If a test fails, read the failure message first: it names the contract that broke.

Stretch assignment: combine the static graph with test coverage to select a regression subset, and measure missed failures under dynamic imports.
The reference design is in the textbook, §12, Q5.

## Links

- Full textbook chapter: [TEXTBOOK.md](TEXTBOOK.md) · [完整教材](TEXTBOOK.zh-CN.md)
- Hands-on lab: [exercise.py](exercise.py)
- Reference solution: [solution.py](solution.py)
- Acceptance tests: [test_lab.py](test_lab.py)
- Advanced reading: [DEEP_DIVE.md](DEEP_DIVE.md) · [进阶研读](DEEP_DIVE.zh-CN.md)
