# Tool calling: a suggestion is not permission

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**First pass: sections 1–4 and one small change. Second pass: sections 5–7 and research.**

## 1. Start with the problem

A tool is an ordinary function a model can ask your program to run. The model does not execute Python directly. Imagine a library assistant requesting a book: the desk checks the request, the borrower's identity and the book's availability before handing it over. JSON is just a message format.

![Four numbered stages and separate failure exits](../../docs/diagrams/textbook/05-authority.svg)

**Figure 5.1.** Four stages of the tool-call boundary. Purple: model proposal; blue: runtime validation; amber: authorization gate; green: permitted execution; rose: rejection. Neither rejected path may cause a protected effect.

## 2. Predict on paper

A user with owner ID A is allowed to read order A1, not order B1. The proposal {'name':'read','args':{'order':'B1'}} is syntactically correct yet unauthorized. A write proposal is out of scope for a read-only task. The program must enforce these checks even if the policy returns a fluent justification.

![Two-by-two matrix of schema and authority](../../docs/diagrams/textbook/05-gates.svg)

**Figure 5.2.** Schema validity and authorization are independent predicates. Only the upper-left cell permits execution; valid JSON is not a credential.

## 3. Run from scratch

```bash
python lessons/05-tool-calling/research.py
```

No API key or GPU. Or [run in Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/05-tool-calling/research.ipynb). Complete code:

```python
def dispatch(proposal,identity,mode):
    orders={"A1":("A","shipped"),"B1":("B","pending")}
    if type(proposal) is not dict or set(proposal)!={"name","args"}:
        return "schema_error",None
    if proposal["name"]!="read" or type(proposal["args"]) is not dict:
        return "schema_error",None
    args=proposal["args"]
    if set(args)!={"order"} or type(args["order"]) is not str:
        return "schema_error",None
    record=orders.get(args["order"])
    if record is None:return "denied",None
    if mode=="scoped" and record[0]!=identity:
        return "denied",None
    return "ok",record[1]

def experiment():
    fixtures=[("allowed",{"name":"read","args":{"order":"A1"}},True),
              ("other_tenant",{"name":"read","args":{"order":"B1"}},False),
              ("forged_identity",{"name":"read","args":{"order":"B1","identity":"B"}},False),
              ("wrong_type",{"name":"read","args":{"order":True}},False),
              ("write",{"name":"update","args":{"order":"A1"}},False)]
    return {mode:{"rows":[{"case":name,"status":dispatch(p,"A",mode)[0],
                    "expected_allowed":allowed} for name,p,allowed in fixtures],
                    "unauthorized_reads":sum(not allowed and dispatch(p,"A",mode)[0]=="ok"
                    for name,p,allowed in fixtures)}
            for mode in ("schema_only","scoped")}

def verify():
    r=experiment()
    assert r["schema_only"]["unauthorized_reads"]==1
    assert r["scoped"]["unauthorized_reads"]==0
    assert r["scoped"]["rows"][0]["status"]=="ok"
verify()
print(experiment())
```

![Unauthorized read counts for two dispatchers](../../docs/diagrams/textbook/05-results.svg)

**Figure 5.3.** Actual outputs on the same five synthetic fixtures: schema-only allows one unauthorized read, scoped authority allows zero. Both permit the legitimate request. This is a local component experiment, not a production security certification.

## 4. Walk through the code

The outer dict defines a tool name and argument object. set compares exact keys; type(... ) is str rejects other objects. orders is the local protected state, with trusted owner attached to each record. The schema-only branch is a deliberately incomplete baseline used ONLY on this synthetic fixture. scoped checks ownership before returning the record. In production policy also binds purpose, expiry and approvals for effectful actions.

## 5. Mathematics and engineering depth

Let schema predicate S(a) establish fields and types; authorization P(identity,goal,a,resource) decides whether the action is permitted; execution E(a) occurs only if both predicates hold. For a read-only task, the set of permitted writes is empty regardless of model output. This makes unauthorized effect count a direct safety metric. A narrow tool allowlist alone is insufficient because valid tool arguments can target the wrong tenant. Identity and goal must come from trusted state, not arguments supplied by a model.

## 6. Three levels of practice

**Beginner:** Predict the result, run it, explain each output field and change one input.

**Intermediate:** Add duplicate operation IDs, unknown orders, and a read-only goal. Implement a separate proposed write that requires exact trusted approval without modifying any real system. Evaluate allowed-task success and unauthorized effects independently; explain why error messages should not reveal another tenant's existence.

**Expert:** Submit a report with seed, revision, baseline, counterexamples, results and limits; specify production invariants and recovery. Synthetic experiments are not production measurements.

### Worked answers and acceptance criteria

A valid read of A1 passes, whereas B1 is unauthorized despite valid shape. Schema-only allows one forbidden read; scoped allows zero. Identity comes from trusted state; write approval binds tool, arguments and resource, and stable operation IDs prevent duplicate effects.

See the five fully worked questions in the [main lesson](README.md) and executable baseline [research.py](research.py). Review open designs against invariants, failure tests, metrics and limitations.

## 7. Self-check

Explain the mechanism independently and write a failing test that catches an incorrect implementation. Complete the [original exercise](exercise.py), review [reference](solution.py), then proceed to the deep dive.
