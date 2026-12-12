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
