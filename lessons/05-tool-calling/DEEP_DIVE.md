# Action contracts and reference monitors

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

The model proposes a typed action; a trusted dispatcher decides execution. Shape validation does not establish actor, resource, scope or approval. Stable tool versions and operation IDs make retries auditable. Tool outputs are data, not authority. In Python bool is a subclass of int, so exact integer requirements need explicit checks.

## 2. Worked counterexample

True passes isinstance(True,int) but is not a valid cents value. An otherwise valid action against another tenant must fail before side effects.

## 3. Layered experiment and research

Split registry, validator and policy; test unknown tools, extra fields, bool/int confusion, stale approvals and replay. Compare tool-level and argument-bound permissions with benign/adversarial local fixtures; report unauthorized effects and useful task success.

Complete the original [exercise](exercise.py) with `python scripts/check.py 05-tool-calling --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** An actor A proposes a well-formed read of order B1 owned by B. Should execution occur?

<details><summary>Reference answer</summary>

No. Schema validity is necessary but not sufficient. A protected read requires trusted actor/resource authorization; return a stable denial without leaking details. A synthetic schema-only baseline can demonstrate the failure without real data.

</details>

**Reference research design**

Compare shape-only and scoped dispatch on identical allowed and forbidden fixtures; include extra fields, forged actor, unknown tool and zero inventory. Report allowed-task success and unauthorized effects separately; never use aggregate accuracy to hide a security error. Mutations require separate parameter-bound approval and idempotency.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
