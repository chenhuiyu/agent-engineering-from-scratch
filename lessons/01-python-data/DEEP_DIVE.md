# Contracts, identity and serialization

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

Parsing bytes into an object, validating the schema and granting authority are distinct operations. Assignment binds a name to an object; a shallow copy shares nested objects. JSON decoding and a complete validation walk take O(n) time and worst-case space in input bytes. Bound the input before decoding, and reject duplicate keys when canonical interpretation matters.

## 2. Worked counterexample

a={"events":[]}; b=a.copy(); b["events"].append(1) changes a too. JSON with two role keys may keep the last one; a role supplied by the caller is not trusted.

## 3. Layered experiment and research

Add UTF-8 byte limits, duplicate-key detection and mutation-isolation tests. Compare copy strategies on nested state; record memory vs message size. Explain why type hints cannot enforce an authorization boundary.

Complete the original [exercise](exercise.py) with `python scripts/check.py 01-python-data --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** Why can changing a copied message change the original history? Given h=[{"role":"user","content":"a"}], h2=h[:], h2[0]["content"]="b", predict both.

<details><summary>Reference answer</summary>

Both now contain b because the nested dictionary is shared. A fresh validated record or deepcopy removes that alias, but copying alone is not a trust boundary. Test missing roles, unexpected keys, wrong types and a forged system role separately.

</details>

**Reference research design**

Implement an immutable normalized message at ingress: validate the exact allowed role and content before constructing a new record, cap input bytes before decoding JSON, and keep external identity out of the record supplied by the model. Compare malformed-input rejection and valid-message round trips; reject the entire invalid record rather than silently turning it into policy.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
