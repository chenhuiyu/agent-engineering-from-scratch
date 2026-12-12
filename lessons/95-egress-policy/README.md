# Strict network egress policy for tools

[中文讲义](README.zh-CN.md) · [Course home](../../README.md) · [Prerequisite](../42-authority-boundaries/README.md)

**L4 · 90–180 min · Python 3.11+ standard library**

## 1. Theory and mathematical or engineering contract

Tool-proposed URLs are untrusted. An allowlist should compare the parsed scheme, canonical hostname and allowed port, not substring matches. Reject embedded credentials and malformed URLs. This is only a URL syntax gate: DNS rebinding, redirects, IP resolution and connection-time enforcement require a separate trusted network proxy.

![Strict network egress policy for tools](../../docs/diagrams/mermaid/95-egress-policy-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Untrusted URL"] -->
    B["Parse exact origin"] -->
    C["Scheme/host/port checks"] -->
    D["Allow or deny"]
```
</details>

## 2. Worked example

https://api.example.com/v1 passes exact allowed host; https://api.example.com.evil.test and user@host reject.

## 3. Hands-on lab

allowed(url,hosts) accepts HTTPS, exact ASCII lowercase allowed hostname, default/443 port, no credentials or control characters; reject malformed input.

Read [tests](test_lab.py), implement [exercise.py](exercise.py), then compare [solution.py](solution.py).

```bash
python scripts/check.py 95-egress-policy --exercise
python scripts/check.py 95-egress-policy
```

## 4. Ablation and research assignment

Design redirect revalidation and connect-time IP policy; test only in a local controlled environment, never probe real internal services.

Fix the dataset or workload, seed, version, evaluation protocol and budgets before comparing. Record every failure and uncertainty; do not present an offline simulator as a production or real model result.

## 5. Mastery check

Pass the tests, derive the core formula or invariant, add one original boundary case and document time/space complexity and production limitations.

## 6. Further reading

- https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html
