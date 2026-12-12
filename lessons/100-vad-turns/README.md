# Voice agent turn segmentation with hysteresis

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../99-temporal-alignment/README.md)

**L5 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematical or engineering contract

A voice agent should avoid ending a turn after one quiet frame. A simple hysteretic VAD turns on after N consecutive active frames and closes after M consecutive quiet frames. Emit half-open intervals and preserve the first active frame of a confirmed speech segment. The input is already classified speech/no-speech, not raw audio; real systems handle barge-in, ASR uncertainty and endpoint latency.

![Voice agent turn segmentation with hysteresis](../../docs/diagrams/mermaid/100-vad-turns-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Frame speech flags"] -->
    B["Onset threshold"] -->
    C["Offset hysteresis"] -->
    D["Speech intervals"]
```
</details>

## 2. Worked example

Frames [0,1,1,0,1,0,0], onset=2, offset=2 → interval [1,5).

## 3. Hands-on lab

segments(frames,onset,offset) returns half-open speech frame intervals, exclude confirmed trailing silence, flush unfinished active segment through last active frame.

Read [tests](test_lab.py), implement [exercise.py](exercise.py), then compare [solution.py](solution.py).

```bash
python scripts/check.py 100-vad-turns --exercise
python scripts/check.py 100-vad-turns
```

## 4. Ablation and research assignment

Simulate pauses, background noise and interruptions; sweep thresholds and report false splits, missed turns and endpoint delay.

Fix the dataset or workload, seed, version, evaluation protocol and budgets before comparing. Record every failure and uncertainty; do not present an offline simulator as a production or real model result.

## 5. Mastery check

Pass the tests, derive the core formula or invariant, add one original boundary case and document time/space complexity and production limitations.

## 6. Further reading

- https://github.com/snakers4/silero-vad
