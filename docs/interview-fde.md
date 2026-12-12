# Interview drills: D. FDE-style scenarios

[中文](interview-fde.zh-CN.md)

10 questions with answer outlines. [← Interview bank](INTERVIEW.md)

## D. FDE-style scenarios

![FDE scenarios map: 10 questions by theme](diagrams/mermaid/interview-fde-1.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    A["FDE scenarios: 10 questions"] --> S["Scoping"]
    A --> X["Expectations"]
    A --> T["Trust and data"]
    A --> C["Communication"]
    A --> P["Prioritization and incidents"]
    S --> S1["Q51 refunds with no policy doc"]
    S --> S2["Q54 two-week pilot, unclear criteria"]
    X --> X1["Q52 client wants 100 percent accuracy"]
    X --> X2["Q58 real-time on a 30s pipeline"]
    T --> T1["Q53 act on email instructions"]
    T --> T2["Q57 privacy blocks the design"]
    T --> T3["Q56 legacy system with no API"]
    C --> C1["Q55 explain a refusal"]
    C --> C2["Q60 incident on a client call"]
    P --> P1["Q59 prioritize 5 requests, 1 engineer"]
```
</details>

### 51. A client wants the agent to "just handle refunds" with no policy doc. How do you scope it?

- Do not build on a verbal policy: extract the rules from past refund decisions, tickets, and the support team before writing code.
- Define the boundary in writing: which refunds are auto-approved, which need a human, and the maximum amount.
- Start with a read-only pilot: the agent drafts the decision and a human approves it, so the policy is learned from real cases.
- Make the missing policy a deliverable: a one-page decision table the client signs off on is part of the engagement.
- If the client will not define the policy, the scope is a policy-discovery phase, not a build.

### 52. A client insists on 100% accuracy. How do you respond?

- State plainly that no agent, human or model, achieves 100% on open-ended work; the honest target is a measured error rate.
- Reframe the requirement: which errors are unacceptable (wrong refund, wrong data disclosed) and which are tolerable (a clumsy sentence)?
- Propose a design that matches the risk: human approval for irreversible actions, verification steps, and evals that measure the error rate.
- Put the number in the contract as an SLO with a measurement method, not as a guarantee.
- If the client cannot accept any error, the scope is a human-in-the-loop tool, not an autonomous agent.

![Strong vs weak client responses](diagrams/mermaid/interview-fde-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart LR
    subgraph Strong["Strong response"]
        G1["State the limit plainly"]
        G2["Name which errors are unacceptable"]
        G3["Offer design plus SLO with measurement"]
        G4["Written scope, signed off"]
    end
    subgraph Weak["Weak response"]
        W1["Promise 100 percent accuracy"]
        W2["Blame the model"]
        W3["Build on a verbal policy"]
        W4["Start without a definition of done"]
    end
    G1 --> G2 --> G3 --> G4
    W1 --> W2 --> W3 --> W4
```
</details>

### 53. A client wants the agent to act on email instructions. What do you do?

- Treat email as untrusted input: anyone can send an email, and forwarding chains make the author ambiguous.
- Require authentication: the instruction must come from a verified sender, through a channel tied to the client's identity.
- Scope the actions: read-only operations first, and irreversible actions only with an explicit approval step.
- Log the source email, the sender, and the exact instruction for every action taken, so any dispute is traceable.
- Offer the safer alternative: an approved instruction queue or a dashboard where the client reviews and confirms.

### 54. Scope a 2-week pilot with unclear success criteria.

- Refuse to start without a written definition of done, even if it is one paragraph: what the pilot must prove and how it is measured.
- Pick one narrow workflow and one user group; a pilot that tries to prove everything proves nothing.
- Define the baseline: how the work is done today, and what improvement would justify continuing.
- Agree on the decision point: who decides go/no-go, on which date, using which numbers.
- Instrument from day one so the decision is made from data, not from impressions at the final meeting.

![How to handle a client scenario](diagrams/mermaid/interview-fde-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
flowchart TD
    L["Listen: what does the client actually want?"] --> R["Restate the constraint in writing"]
    R --> F["Reframe: a measured target, not a guarantee"]
    F --> D["Propose design: guardrails, approval, evals"]
    D --> S["Get written sign-off on scope and SLO"]
    S --> P["Pilot narrow: one workflow, one group, metrics from day one"]
    P --> V["Decide go or no-go from data"]
    F -->|client accepts no error| H["Scope is a human-in-the-loop tool"]
```
</details>

### 55. Explain to a non-technical stakeholder why the agent refused a request.

- Lead with the outcome, not the mechanism: what the user asked for, what the agent did, and why that was the right call.
- Name the rule in plain language: "company policy allows refunds within 30 days; this order is 45 days old."
- Show the evidence: the policy clause and the order details the agent relied on.
- Offer the next step: who can override it, and how the user reaches them.
- Never blame the model or hide behind "the AI decided"; the refusal is a product decision with an owner.

### 56. A client asks to connect the agent to a legacy system with no API. How do you proceed?

- First map what actually exists: database access, file exports, a UI, or batch jobs, and who owns each.
- Prefer the least fragile integration: a read replica or scheduled export over screen-scraping or RPA.
- For writes, require a sanctioned path: a stored procedure, a queue, or a human confirmation step, not direct table writes.
- Price the risk honestly: undocumented integrations break silently, so the quote includes monitoring and a fallback.
- If no reliable path exists, say so and scope the pilot to the systems that do have one.

### 57. Data-privacy constraints block the obvious design. How do you adapt?

- Restate the constraint precisely: which data cannot leave which boundary, and under which regulation or policy.
- Redesign around it: process sensitive data in-region, redact before sending to the model, or use a smaller model on-prem.
- Separate identifiers from content: the agent can reason over de-identified records and re-identify only at the final step.
- Document the residual risk and the controls, and get the client's data owner to sign off, not just the project sponsor.
- If the constraint makes the use case infeasible, say so early rather than building a design that cannot ship.

### 58. The client wants real-time answers on a 30-second-latency pipeline. How do you handle it?

- Show the latency budget honestly: where the 30 seconds go, and which stages are reducible.
- Split the answer: return a fast acknowledgement with partial results, then stream the full answer as it arrives.
- Reduce the critical path: cache common answers, parallelize independent retrieval, and cut the model call count.
- Reset the expectation: define what "real-time" means for this use case, and agree on an SLO the pipeline can meet.
- If the latency is inherent to the data source, the answer is a redesign of the source, not a faster prompt.

### 59. Prioritize 5 feature requests with one engineer.

- Score each request on user impact, revenue or risk, effort, and reversibility; do the scoring with the client, not for them.
- Kill one request outright: with one engineer, saying no to the weakest request is what makes the other four feasible.
- Sequence for learning: build the request that answers the biggest open question first, so later work is better informed.
- Make the trade-off visible: a one-page roadmap showing what ships when, and what is deferred and why.
- Revisit the priority weekly; a two-week-old ranking is stale the moment new information arrives.

### 60. Handle a production incident on a client call.

- Stay calm and state what you know, what you do not know, and what you are doing next; never guess in front of a client.
- Triage live: is it a full outage or a degraded slice, and who is affected?
- Offer the immediate mitigation: roll back, disable the agent, or route to humans while you investigate.
- Commit to a timeline for the next update, not to a root cause; "we will update you in 30 minutes" is a promise you can keep.
- After the call, write the incident down: timeline, impact, root cause, and the fix, and share it with the client.

---

← [C. Troubleshooting](interview-troubleshooting.md) · [Interview bank](INTERVIEW.md)
