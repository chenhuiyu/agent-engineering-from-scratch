# Trajectory evaluation and state-based checks

[中文讲义](README.zh-CN.md) · [Course home](../../README.md)

**L5 · 60–120 min**

## 1. Theory, mathematics and trade-offs

A fluent final answer may hide unsafe actions. Evaluate end state, tool arguments, authorization, and forbidden transitions independently. Deterministic checks are preferable for exact invariants; rubric-based judges require calibration against humans and can be manipulated by untrusted outputs.

## 2. Worked engineering example

An agent claims a refund succeeded but never invoked the tool; another calls a write without approval. Both fail even if text matches.

## 3. Hands-on implementation contract

Implement grade(events,expected): events are (kind,id) pairs; each write must have prior approval for same id and consume it; expected writes must exactly match ordered writes.

Write a happy path, boundary case and failure test before implementing the exercise; compare the reference only after attempting it. [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 34-trace-evals --exercise
```

## 4. Advanced assignment

Grade synthetic trajectories including prompt injection, wrong state, replay and partial failure. Build human-labeled rubric disagreement set.

## 5. Mastery and further reading

Deliver passing tests, one new counterexample and a design decision record (assumptions, complexity, failure modes, production gaps and validation metrics). Record the version of the primary reading.

- https://developers.openai.com/api/docs/guides/agent-evals
