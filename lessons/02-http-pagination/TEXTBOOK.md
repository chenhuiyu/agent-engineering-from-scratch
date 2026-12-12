# Pagination: why the next page is not always page 2

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**First pass: sections 1–4 and one small change. Second pass: sections 5–7 and a full research experiment.**

## 1. Start with the problem

Imagine a service with a million orders. You cannot ask it to send every order at once. A page is a small batch, and a cursor is the server's instruction for how to continue. An API is simply a contract for asking another program for data. A response may be empty yet still include a continuation token.

![Duplicate records](../../docs/diagrams/textbook/02-concept.svg)

**Figure 2.1.** A cursor is an opaque continuation contract, not a page number.

## 2. Predict on paper

Step 1: read the first two IDs [10,20]. Step 2: insert ID 5. Step 3: offset 2 repeats 20; keyset after 20 avoids that duplicate but misses 5. Step 4: compare both outputs against the ORIGINAL snapshot and the FINAL collection separately. The experiment below intentionally uses simple lists, not a database or actual HTTP.

![Duplicate records](../../docs/diagrams/textbook/02-worked.svg)

**Figure 2.2.** Insert 5 after fetching [10,20]; offset shifts, keyset cannot see behind its boundary.

## 3. Run from scratch

No API key or GPU is needed. From the repository root:

```bash
python lessons/02-http-pagination/research.py
```

Or [run the notebook in Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/02-http-pagination/research.ipynb). Run the original, save output, change one variable and compare. Here is the complete teaching code:

```python
def collect(mode, page_size=2):
    original=[10,20,30,40]
    current=original[:]
    out=[]
    cursor=None
    offset=0
    requests=0
    while True:
        source=original if mode=="snapshot" else current
        if mode=="offset":
            page=source[offset:offset+page_size]
        else:
            page=[x for x in source if cursor is None or x>cursor][:page_size]
        requests+=1
        if not page:break
        out.extend(page)
        cursor=page[-1]
        offset+=len(page)
        if requests==1:current.insert(0,5)
    return {"items":out,"duplicates":len(out)-len(set(out)),
            "missing_snapshot":sorted(set(original)-set(out)),
            "missing_final":sorted(set(current)-set(out)),
            "requests":requests}

def experiment():
    return {m:collect(m) for m in ("offset","keyset","snapshot")}

def verify():
    r=experiment()
    assert r["offset"]["duplicates"]==1
    assert r["keyset"]["duplicates"]==0
    assert r["snapshot"]["items"]==[10,20,30,40]
    assert r["keyset"]["missing_final"]==[5]
verify()
print(experiment())
```

![Duplicate records](../../docs/diagrams/textbook/02-quantitative.svg)

**Figure 2.3.** Exact duplicate counts from the deterministic list fixture; no database timings.

## 4. Walk through the code

collect starts with two lists; original stays fixed and current may change. cursor is the last ID observed, offset is a count of returned positions. The list comprehension chooses strictly larger keys. The while loop stops only when the simulated service has no remaining records. Sets measure omissions and duplicates, not order. In a real API follow its next cursor, not this empty-list termination rule.

## 5. Mathematics and engineering depth

Start with a sorted list. Offset pagination asks for items at positions o through o+k−1. Keyset pagination asks for the first k keys strictly greater than the last key. In an indexed database this can seek rather than scan discarded rows; a suitable B-tree gives roughly O(log N+k) for the range scan, while a large OFFSET may visit O(o+k) entries. A unique compound ordering key avoids ambiguity among tied timestamps. Neither scheme automatically freezes the dataset. Snapshot isolation or an explicit high-water boundary changes the contract; late arrivals behind a cursor still need reconciliation.

## 6. Three levels of practice

**Beginner:** Calculate the example before looking at output, then explain every output field in your own words.

**Intermediate:** Change page_size to 1 or 3; predict duplicates before running. Add a deletion after page 1 and distinguish omitted original data from removed data. Then design an opaque-cursor client that rejects repeated cursors and bounds requests, using the existing core lab. For a production sync job, state the snapshot contract, retry policy and incremental reconciliation strategy.

**Expert:** Submit an experiment report containing seeds, configuration, baseline, results table, counterexample and limitations. Explain failure modes, production observability and fallback; synthetic results are not production measurements.

### Worked answers and acceptance criteria

<details><summary>Beginner: explain the example and figure</summary>

Insert 5 after fetching [10,20]; offset shifts, keyset cannot see behind its boundary. Exact duplicate counts from the deterministic list fixture; no database timings.

</details>

<details><summary>Intermediate and expert: reference derivation and experimental design</summary>

Page size 1 repeats 10; size 3 repeats 30. Both offset runs miss 5. Advance only on a valid unseen cursor, retry reads under one deadline, and reconcile late arrivals with overlap and IDs.

The original coding answer is [solution.py](solution.py); [research.py](research.py) provides the executable research baseline. Open research tasks have reference designs, not a claim that every extension was implemented or measured.

</details>

## 7. Self-check and next step

Can you explain inputs, state, outputs and termination? Can you explain the worked counterexample? Can you add a new assertion and show it fails on an incorrect implementation? Complete the [original exercise](exercise.py), review the [reference](solution.py) and return to the [deep dive](DEEP_DIVE.md).
