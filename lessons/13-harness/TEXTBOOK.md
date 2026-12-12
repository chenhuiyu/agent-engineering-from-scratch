# Harness engineering: what happens if the agent crashes halfway?

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**First pass: sections 1–4 and one small change. Second pass: sections 5–7 and research.**

## 1. Start with the problem

A harness is the surrounding software that runs the model, manages tools, stores progress and decides when work stops. Imagine ordering a ticket: pressing pay may succeed even if the browser crashes before showing confirmation. Retrying with a new payment ID can charge twice. We simulate this with a harmless counter rather than a real payment.

![External effect count](../../docs/diagrams/textbook/13-concept.svg)

**Figure 13.1.** A local checkpoint cannot prove the external effect occurred.

## 2. Predict on paper

Record intent k. Call the fake service. It increments its count, then the runtime crashes before recording completion. On restart the checkpoint says incomplete. Naive retry with a new ID increments twice; retry with the same idempotency key returns the existing receipt and increments once. A service without idempotency or lookup must expose an uncertain result instead.

![External effect count](../../docs/diagrams/textbook/13-worked.svg)

**Figure 13.2.** The ambiguous window is between effect and acknowledgment. Stable IDs support service-side deduplication.

## 3. Run from scratch

```bash
python lessons/13-harness/research.py
```

No API key or GPU. Or [run in Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/13-harness/research.ipynb). Complete code:

```python
class Service:
    def __init__(self):
        self.receipts={}
        self.effects=0
    def execute(self,key):
        if key not in self.receipts:
            self.effects+=1
            self.receipts[key]=self.effects
        return self.receipts[key]

def trial(crash_point,policy):
    service=Service()
    checkpoint={"intent":"k","done":False}
    if crash_point in ("after_effect","after_ack"):
        service.execute("k")
    if crash_point=="after_ack":checkpoint["done"]=True
    # Simulated restart retains service and checkpoint.
    if not checkpoint["done"]:
        key="k-retry" if policy=="new_key" else checkpoint["intent"]
        receipt=service.execute(key)
        checkpoint["done"]=True
    return {"effect_count":service.effects,"done":checkpoint["done"]}

def experiment():
    return {policy:{point:trial(point,policy) for point in
            ("before_effect","after_effect","after_ack")}
            for policy in ("new_key","same_key")}

def verify():
    r=experiment()
    assert r["new_key"]["after_effect"]["effect_count"]==2
    assert all(x["effect_count"]==1 and x["done"] for x in r["same_key"].values())
verify()
print(experiment())
```

![External effect count](../../docs/diagrams/textbook/13-quantitative.svg)

**Figure 13.3.** Fake service counts after a crash between effect and acknowledgment; no real payments.

## 4. Walk through the code

Service.receipts represents a durable deduplication store at the fake effect boundary. execute uses the key to avoid repeated increments. checkpoint records local intent and done. trial models three possible crash points and restarts; it keeps both objects only to simulate persistence. In real systems both must use their own durable storage and atomic transactions. A check then increment without synchronization would race under concurrency.

## 5. Mathematics and engineering depth

A local checkpoint describes committed runtime state, not necessarily external state. With intent I, effect E and acknowledgement A, failure between E and A produces ambiguity. Exactly-once requires a stable operation identity and atomic deduplication at the effect boundary, or reconciliation with an authoritative external receipt. Repeating a key must not change parameters; same-key different arguments are a conflict. The toy experiment represents durable state as retained objects, not actual disk/fsync semantics.

## 6. Three levels of practice

**Beginner:** Predict the result, run it, explain each output field and change one input.

**Intermediate:** Extend the fake service to store request parameters and reject changed arguments for same key. Persist intent and receipts in SQLite and run actual process restart tests. Add a service that cannot deduplicate: return unknown after lost acknowledgement and reconcile rather than retrying blindly. Document all failure windows in a matrix.

**Expert:** Submit a report with seed, revision, baseline, counterexamples, results and limits; specify production invariants and recovery. Synthetic experiments are not production measurements.

### Worked answers and acceptance criteria

<details><summary>Beginner: explain the example and figure</summary>

The ambiguous window is between effect and acknowledgment. Stable IDs support service-side deduplication. Fake service counts after a crash between effect and acknowledgment; no real payments.

</details>

<details><summary>Intermediate and expert: reference derivation and experimental design</summary>

Bind key to canonical parameters. Persist intent before call; atomically commit dedup record and effect at service boundary. Without dedup or lookup expose UNKNOWN_EFFECT. Test crashes around actual SQLite commit.

The original coding answer is [solution.py](solution.py); [research.py](research.py) provides the executable research baseline. Open research tasks have reference designs, not a claim that every extension was implemented or measured.

</details>

## 7. Self-check

Explain the mechanism independently and write a failing test that catches an incorrect implementation. Complete the [original exercise](exercise.py), review [reference](solution.py), then proceed to the deep dive.
