# Streaming stop-sequence detection

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../19-streaming/README.md)

**L1 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematical or engineering contract

A stop sequence may straddle streamed chunks. Before emitting buffered tokens, retain any suffix that is a prefix of the stop sequence. Otherwise stop text may leak into the output. The implementation below handles one nonempty token sequence, not multiple overlapping stop strings or byte-to-token alignment.

![Streaming stop-sequence detection](../../docs/diagrams/mermaid/69-stop-sequences-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Incoming tokens"] -->
    B["Retain possible prefix"] -->
    C["Match stop"] -->
    D["Emit safe prefix"]
```
</details>

## 2. Worked example

Stop [2,3]; chunks [1,2] then [3,4] emit only [1].

## 3. Hands-on lab

collect(chunks,stop) returns emitted tokens and a stopped flag. Consume chunks lazily and do not read after the match.

Read [tests](test_lab.py), implement [exercise.py](exercise.py), then compare [solution.py](solution.py).

```bash
python scripts/check.py 69-stop-sequences --exercise
python scripts/check.py 69-stop-sequences
```

## 4. Ablation and research assignment

Generalize to multiple stop patterns with a trie or Aho–Corasick; test overlapping prefixes and chunk boundaries.

Fix the dataset or workload, seed, version, evaluation protocol and budgets before comparing. Record every failure and uncertainty; do not present an offline simulator as a production or real model result.

## 5. Mastery check

Pass the tests, derive the core formula or invariant, add one original boundary case and document time/space complexity and production limitations.

## 6. Further reading

- https://docs.python.org/3/library/itertools.html

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

A stream stop sequence is a specified delimiter that can cross token or network chunk boundaries. Buffer enough suffix to detect a future match, emit only safe text, and stop at the earliest completed delimiter under declared tie policy. Distinguish delimiter matching from EOS, max tokens and transport closure.

### Predict before revealing the answer

**Question:** Stop="END", chunks ["abE","N","Dtail"]. What should user see?

<details><summary>Worked answer</summary>

Only "ab". Buffer E then EN rather than emitting them; complete END triggers stop and tail is discarded. On normal EOF without match flush buffered safe suffix; on incomplete transport failure expose incomplete state per protocol.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def collect(chunks,stop):
    stop=list(stop)
    if not stop:raise ValueError("empty stop")
    buf=[];out=[]
    for chunk in chunks:
        for t in chunk:
            buf.append(t)
            if buf==stop:return out,True
            while buf and buf!=stop[:len(buf)]:
                out.append(buf.pop(0))
    return out+buf,False
```

</details>

```bash
python scripts/check.py 69-stop-sequences
python scripts/check.py 69-stop-sequences --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Test every split position, multiple overlapping delimiters, UTF-8 boundaries and empty/invalid stop strings. Compare full concatenation oracle to incremental output, assert no delimiter leakage and bounded buffer. Test cancellation and EOS separately; matching text is not a tool authorization rule.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
