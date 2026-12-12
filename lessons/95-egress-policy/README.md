<!-- landing-page -->
# Strict network egress policy for tools

[中文版](README.zh-CN.md) · [Course home](../../README.md)

**Read the full chapter: [TEXTBOOK.md](TEXTBOOK.md)**

The textbook chapter is the complete treatment of this lesson: the story, the definitions, the worked examples, the failure modes, the mathematics, and exercises Q1–Q5 with full solutions. This page is only a landing page; all teaching lives in the textbook. Start with the textbook chapter; use this page to run the lab.

**Level:** L4 · **Suggested time:** 90–180 min with the exercises · **Prerequisites:** Lessons 06 and 42, especially the agent loop and authority boundaries

## What you will learn

- What an origin, a scheme, a host, an allowlist, and userinfo are, and how they fit together.
- How to parse a URL before comparing it, instead of matching raw text.
- Why an exact allowlist admits a finite set you chose, and a prefix rule admits an infinite set you did not.
- How credentials, the wrong scheme, the wrong port, and encoded delimiters each break the gate in a different way.
- Why port 443 and no port are the same origin, and why a trailing dot is a different host.
- What the gate does not do: DNS resolution, redirect revalidation, and connection-time enforcement.
- How the gate stays total and stateless, and what that costs per call.
- How an exact allowlist, a blocklist, a prefix rule, and a trusted proxy compare.
- How to test a URL gate without any network: the verdict contract is checkable from the code alone.
- What a denial means, and what the agent should do after one.

## Done when

- [ ] I can explain the key ideas and their trade-offs.
- [ ] I can trace an allowed URL and a denied look-alike by hand.
- [ ] My exercise passes the provided tests.
- [ ] I added edge cases and attempted the stretch assignment.
- [ ] I can describe what is missing for production deployment.

## Run the lab

1. Read [exercise.py](exercise.py) and [test_lab.py](test_lab.py), and predict each test result before running anything.
2. Implement `allowed(url, hosts)` in [exercise.py](exercise.py): HTTPS only, exact host membership, no credentials, port absent or 443, no percent sign in the netloc, and `False` for anything unparsable.
3. Run the acceptance tests against your implementation with the `--exercise` command below.
4. Add at least two negative or boundary cases to the tests.
5. Compare your approach with the reference only after attempting the lab.

```bash
# From the repository root: run the acceptance tests against the reference solution
python scripts/check.py 95-egress-policy

# Run the same tests against your own implementation in exercise.py
python scripts/check.py 95-egress-policy --exercise
```

The first command runs the tests against the reference solution; the second runs the same tests against your implementation. Both must pass.

If a test fails, read the failure message first: it names the contract that broke.

Stretch assignment: design redirect revalidation that treats each hop as a new proposal, with a hop limit and a log of each hop's origin. The reference design is in the textbook, §12, Q4.

## Links

- Full textbook chapter: [TEXTBOOK.md](TEXTBOOK.md) · [完整教材](TEXTBOOK.zh-CN.md)
- Hands-on lab: [exercise.py](exercise.py)
- Reference solution: [solution.py](solution.py)
- Acceptance tests: [test_lab.py](test_lab.py)
- Advanced reading: [DEEP_DIVE.md](DEEP_DIVE.md) · [进阶研读](DEEP_DIVE.zh-CN.md)
