# Memory: remember the right fact, not every fact

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**First pass: sections 1–4 and one small change. Second pass: sections 5–7 and research.**

## 1. Start with the problem

A chatbot may forget something after the conversation ends. Memory is an explicit system for deciding what to save and what to retrieve later. It is not a giant transcript pasted into every prompt. A saved preference can be permanent, temporary, corrected or deleted; these cases have different meaning.

## 2. Predict on paper

At time 1 a user sets language English. At time 2 the user asks for Chinese just this session. At time 3 a new session starts: default remains English. At time 4 the user explicitly changes the permanent setting to Chinese. At time 5 deletion means no saved preference should be used. A simple latest-record policy mistakes a session override for a permanent fact.

## 3. Run from scratch

```bash
python lessons/10-memory/research.py
```

No API key or GPU. Or [run in Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/10-memory/research.ipynb). Complete code:

```python
EVENTS=[("permanent","en",None),("session","zh","s1"),
        ("permanent","zh",None),("delete",None,None)]
QUERIES=[(1,"s1","en"),(2,"s1","zh"),(2,"s2","en"),
         (3,"s2","zh"),(4,"s2",None)]

def retrieve(events,session,policy):
    if policy=="latest":
        return events[-1][1] if events else None
    permanent=None
    overrides={}
    for kind,value,scope in events:
        if kind=="permanent":permanent=value
        elif kind=="session":overrides[scope]=value
        elif kind=="delete":
            permanent=None
            overrides.clear()
    return overrides.get(session,permanent)

def experiment():
    out={}
    for policy in ("latest","scoped"):
        rows=[{"prefix":n,"session":s,"expected":y,"prediction":retrieve(EVENTS[:n],s,policy)}
              for n,s,y in QUERIES]
        out[policy]={"accuracy":sum(r["expected"]==r["prediction"] for r in rows)/len(rows),"rows":rows}
    return out

def verify():
    r=experiment()
    assert r["latest"]["accuracy"]==.8
    assert r["scoped"]["accuracy"]==1
    assert retrieve(EVENTS,"s1","scoped") is None
verify()
print(experiment())
```

## 4. Walk through the code

EVENTS is an ordered list of state changes. The prefix models observations available at each time. latest ignores scope; scoped keeps a permanent value and a mapping of session overrides. clear removes logical values in this toy state. The experiment compares predictions against a small explicit oracle; it does not measure real memory extraction accuracy.

## 5. Mathematics and engineering depth

Store events with key, value, scope, revision and type. A reducer applies events in revision order; a retrieval policy first filters scope and tombstones, then selects the newest eligible version. A session override may take precedence without mutating permanent state. This separates consistency from relevance ranking. If a source fact is deleted, derived summaries and indexes need lineage-based invalidation; this fixture only models logical exclusion in one process, not physical erasure or backups.

## 6. Three levels of practice

**Beginner:** Predict the result, run it, explain each output field and change one input.

**Intermediate:** Add a correction arriving out of order, overlapping user IDs and a time-limited override. Decide whether revision or observation time controls each event; test deletion followed by stale replication. Compare latest, scope-aware and version-aware policies on generated multi-session traces, and measure stale use, false memory and deletion coverage separately.

**Expert:** Submit a report with seed, revision, baseline, counterexamples, results and limits; specify production invariants and recovery. Synthetic experiments are not production measurements.

## 7. Self-check

Explain the mechanism independently and write a failing test that catches an incorrect implementation. Complete the [original exercise](exercise.py), review [reference](solution.py), then proceed to the deep dive.
