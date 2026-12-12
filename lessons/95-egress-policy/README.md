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

<!-- editorial-v1:start -->
## Supplementary textbook: concepts, worked examples and solutions

### Why does this mechanism matter?

An egress allowlist constrains external destinations. Origin is scheme, normalized host and port; parse URLs and compare exact origin rather than text prefix. URL syntax checks cannot enforce actual connection destination, redirects or DNS rebinding. A trusted proxy/network control must enforce policy at connection time.

### Predict before revealing the answer

**Question:** Allowed origin https://api.example.com. Is https://api.example.com.evil.test allowed? What about redirect to another origin?

<details><summary>Worked answer</summary>

Neither automatically. Exact host differs, redirect requires independent authorization. Reject credentials and ambiguous syntax by declared contract; connection enforcement must account for resolved destination. Test only synthetic/local fixtures.

</details>

### Complete reference implementation for the original coding exercise

Implement [exercise.py](exercise.py) independently first. Then trace the normal and failure cases in [test_lab.py](test_lab.py): which contract does each branch protect, and which assumptions would fail in production?

<details><summary>Reveal reference implementation (from solution.py)</summary>

```python
def allowed(url,hosts):
    from urllib.parse import urlsplit
    if not isinstance(url,str) or not url.isascii() or any(ord(c)<=32 or ord(c)==127 for c in url) or "\\" in url:return False
    try:
        u=urlsplit(url)
        return u.scheme=="https" and u.hostname in hosts and u.username is None and u.password is None and u.port in (None,443) and "%" not in u.netloc
    except ValueError:return False
```

</details>

```bash
python scripts/check.py 95-egress-policy
python scripts/check.py 95-egress-policy --exercise
```

### Advanced exercise: from counterexamples to validation

**Question:** How would you extend the mechanism to a more complex task and determine whether it actually helps?

<details><summary>Reference design, experiment and acceptance criteria</summary>

Use pure URL parser fixtures for scheme/host/port, malformed input and redirects. Mock resolver and connection policy; compare syntax-only vs connection-enforced decisions on synthetic addresses. Do not make actual internal probes; document network proxy and redirect revalidation.

This is an open research question with a reference design, not a claim that every extension was implemented. Submit new tests, actual results, counterexamples and limitations; distinguish mechanism validation from production performance.

</details>
<!-- editorial-v1:end -->
