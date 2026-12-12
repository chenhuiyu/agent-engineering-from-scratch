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

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

Voice activity detection estimates speech presence from audio. Hysteresis starts after N active frames and ends after M quiet frames to suppress brief noise and pauses. It is not semantic turn completion. Endpoint delay, pre-roll, echo and barge-in require explicit streaming state.

### Predict before revealing the answer

**Question:** 20ms frame, start3, end10. Confirmation delays? Can 120ms pause end turn?

<details><summary>Worked answer</summary>

Onset about40ms relative to first active-frame timestamp (three frames span60ms of audio); endpoint requires200ms quiet. 120ms gives6 frames, not enough. Long pause can still be a semantic continuation; ASR/dialogue policy can refine.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def segments(frames,onset,offset):
    if type(onset) is not int or type(offset) is not int or onset<1 or offset<1:raise ValueError("invalid thresholds")
    out=[];start=None;active=quiet=0;last=-1
    for i,flag in enumerate(frames):
        if flag not in (0,1):raise ValueError("invalid flag")
        if flag:
            active+=1;quiet=0;last=i
            if start is None and active>=onset:start=i-onset+1
        else:
            active=0
            if start is not None:
                quiet+=1
                if quiet>=offset:
                    out.append((start,last+1));start=None;quiet=0
    if start is not None:out.append((start,last+1))
    return out
```

</details>

```bash
python scripts/check.py 100-vad-turns
python scripts/check.py 100-vad-turns --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Simulate ground-truth speech flags, false positives/negatives, pauses and playback overlap; sweep thresholds and report false starts, split/merge, missed turns and endpoint delay. Build barge-in state with cancellation and retained audio; true acoustic VAD/ASR requires separate recorded evaluation.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
