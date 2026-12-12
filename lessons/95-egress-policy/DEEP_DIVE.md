# Origin validation and connection-time enforcement

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

An origin consists of scheme, canonical host and port. Parse first, reject credentials and ambiguous syntax, compare an exact allowlist. URL validation is only one layer: DNS answers may resolve to disallowed addresses, redirects change destinations, and a subsequent resolution can differ. Trusted network proxy should enforce resolved destination and revalidate redirects at connection time. Test only controlled local fixtures.

## 2. Worked counterexample

Allowed api.example.com does not include api.example.com.evil.test. A credential-bearing URL can make human-visible prefix misleading. A redirect to another origin requires a new authorization decision, not reuse of initial approval.

## 3. Layered experiment and research

Use pure parser fixtures for scheme/port/credentials, encoded delimiters, malformed host and redirects. Mock DNS and connection policy separately with synthetic addresses; compare syntax-only and end-to-end denial behavior. Document that no network requests or real internal probes are performed.

Complete the original [exercise](exercise.py) with `python scripts/check.py 95-egress-policy --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.

<!-- editorial-v1:start -->
## Worked solution and research acceptance

**Self-check:** Allowed origin https://api.example.com. Is https://api.example.com.evil.test allowed? What about redirect to another origin?

<details><summary>Reference answer</summary>

Neither automatically. Exact host differs, redirect requires independent authorization. Reject credentials and ambiguous syntax by declared contract; connection enforcement must account for resolved destination. Test only synthetic/local fixtures.

</details>

**Reference research design**

Use pure URL parser fixtures for scheme/host/port, malformed input and redirects. Mock resolver and connection policy; compare syntax-only vs connection-enforced decisions on synthetic addresses. Do not make actual internal probes; document network proxy and redirect revalidation.

Verify the [original reference implementation](solution.py) and [tests](test_lab.py), then implement the extension independently. Record the baseline, controls, seeds, failed cases and actual results. This reference design is not a claim that the extension was run; never substitute teaching numbers for measurements.
<!-- editorial-v1:end -->
