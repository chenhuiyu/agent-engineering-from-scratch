# Multi-agent routing and handoffs

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Advanced · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lessons 06–11, especially the agent loop (Lesson 06) and workflows (Lesson 07)

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have routed a task through specialists by hand and you will know exactly what a handoff carries. Second pass: Sections 5–9, then change one thing at a time in the worked examples and re-measure. The mathematics in Sections 7 and 8 is the reason the engineering in Sections 4 and 5 exists. Read them in that order and the formulas will feel earned rather than imposed.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A team that needs a router](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the handoff](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: does a handoff grant permission?](#chapter-section-6)
- [7. From code to a contract](#chapter-section-7)
- [8. The mathematics of splitting work](#chapter-section-8)
- [9. The cost of coordination](#chapter-section-9)
- [10. Router, orchestrator, fan-out, supervisor](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A team that needs a router

A router hands a question to billing, then billing hands it back. Should the system continue if hop budget remains?

![Three-panel example: First handoff — Router → Billing — Record Router as visited. / Billing sends it back — Billing → Router — Router has already handled this task. / Cycle guard — Fail immediately — Don't wait for the hop budget to run out.](../../docs/diagrams/textbook/12-mobile-example.svg)
**Figure 12.1.** Don't wait for the hop budget to run out.

Imagine you run the support team for a small online shop. One agent handles everything: billing questions, shipping questions, refund questions, angry customers, patient ones. It works, until it does not. The agent's prompt carries the knowledge for every domain and the tools for every domain, and it gets longer with every new product line.

It confuses a billing policy with a shipping policy. It is slow, because every question pays for the whole prompt. And when it makes a mistake, nobody can tell which part of its knowledge was wrong, because everything lives in one place.

So you split the team. A router reads each request and picks one specialist: billing, shipping, or support. Each specialist knows one domain, carries one set of tools, and answers one kind of question. When a task crosses a boundary — a billing question that turns out to be a shipping problem — the specialist hands it off to the next specialist, with the state the next one needs.

That is the territory of this chapter. Splitting work across specialists is easy to propose and hard to make safe. The questions are: who decides, what travels with a handoff, who owns the side effects, and when the whole arrangement is worse than one agent doing the job. The answers are smaller than the hype suggests, and they are all about boundaries: explicit communication, bounded handoffs, and one owner per effect.

> **Key idea.** A handoff transfers a task, not authority. The next agent receives work to do and the state it needs to do it. It does not receive permission to do anything the user never authorized. If you remember one sentence from this chapter, remember that one.

The rest of this chapter is the engineering that makes splitting work trustworthy: how a handoff is routed, how cycles and runaway chains are stopped, what coordination costs, and how to tell whether the routed design actually beats one agent doing the job.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any code, there are five words. Learn them properly and the rest of the chapter is variations on a theme. Rush past them and every later chapter will feel mysterious.

### router

A router assigns work. It reads a task and picks one specialist to handle it. Here "picks" means a decision: the router's output is a name, and the runtime delivers the task to that name.

### handoff

A handoff transfers responsibility from one agent to another. It carries a typed task and the relevant state — the task id, the scoped goal, the evidence the next agent needs, and the owner. Here "typed" means the task has a known shape the receiver can check, and "relevant" means only what the next agent needs, not the whole history.

### specialist

A specialist is an agent with a narrow scope: one domain, one set of tools, one kind of decision. Here "narrow" is the point. A specialist is useful because of what it does not know, not in spite of it: a smaller scope means a shorter prompt, fewer tools, and fewer ways to confuse one domain with another.

### orchestrator

An orchestrator coordinates workers. It splits a task, runs the pieces, collects the results, and combines them. Here the orchestrator is the agent that owns the whole task, while the workers own only their pieces.

### owner

An owner is the one agent responsible for an effect. If two agents can both perform the same irreversible action, the action can happen twice. Here "irreversible" means the effect cannot be undone by running another step: a refund issued, a message sent, a record deleted.

Notice what is missing from these definitions. There is no mention of a particular framework, a particular model, or a particular prompting trick. That is deliberate. Routing is a control-flow idea, not a model idea. You can understand all of it with a dictionary of names and functions, no GPU, no API key, no account. That is exactly what this chapter does.

Two more distinctions, because they prevent common confusion later. First, **fan-out** collects independent proposals from several agents at once; a **supervisor** arbitrates between them. Routing delegates one task to one specialist; fan-out asks many and then decides. The two solve different problems, and Section 10 returns to both. Second, **multiple personas are not multiple agents**. Separate decision components with explicit communication boundaries are a design choice. Several personas sharing one model, one prompt, and one context are decoration — they add cost without adding capability.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us watch a billing question go through the router. The router sends it to the billing specialist, and the billing specialist finishes it:

```python
handoff("router", {"router": lambda: {"next": "billing"},
                   "billing": lambda: {"answer": "ok"}})
# "ok"
```

Walk through it slowly, because every later section refers back to this trace.

The runtime starts with the name `"router"` and an empty visited set. It checks the name: it is a string, it has not been visited, and it has a handler. It marks `"router"` visited and calls its handler. The handler returns `{"next": "billing"}` — not an answer, but a pointer to the next agent. The runtime follows the pointer: it checks `"billing"`, marks it visited, calls its handler. The handler returns `{"answer": "ok"}`. The runtime returns `"ok"` immediately. Two hops, one answer, no further handoff.

![Router hands to billing, which answers ok at once; two hops of four](../../docs/diagrams/textbook/12-handoff-chain.svg)
**Figure 12.2.** Router hands to billing, billing returns `"ok"` at once. Two hops used of the budget of four; the visited set grows by one per hop, and the answer exits immediately with no further handoff.

| Step | Current agent | Visited before | Handler returns | Result |
|---|---|---|---|---|
| 1 | router | {} | `{"next": "billing"}` | Follow |
| 2 | billing | {router} | `{"answer": "ok"}` | Return `"ok"` |

Three things in this table deserve attention.

First, **the handlers are names, not nested model calls**. The lab models a handoff as a string: `"billing"` is a key in a dictionary, and the handler is a function that returns a dictionary. No model is called, no prompt is built, no tokens are spent. The lab isolates the routing logic — the part that decides, bounds, and detects cycles — from the agents themselves. That separation is what makes the routing testable without any model at all.

Second, **the visited set grows by one per hop, and the hop budget bounds the total**. The default budget is `max_hops=4`, which means at most four handlers are visited. A three-hop chain — router to `a` to `b` to an answer — succeeds. A four-hop chain succeeds exactly at the budget. A five-hop chain raises `"hop budget"`: the fourth handler is visited, its `next` is followed, and the loop ends without a fifth visit. The budget is a hard bound, not a suggestion.

Third, notice what travels with the handoff in this lab: nothing but a name. The real handoff carries a task id, a scoped goal, evidence, and an owner — but the lab strips all of that away to study the routing alone. The stripped-down version is honest about what it omits: the routing logic is the same whether the handoff carries a name or a full state bundle, and the state bundle is Section 7's subject.

<a name="chapter-section-4"></a>

## 4. Building the handoff

Here is the complete handoff code. It is twelve lines long, and you should read every one of them, because there is nothing else hiding behind it — no framework, no hidden state, no magic.

```python
def handoff(start, handlers, max_hops=4):
    seen, name = set(), start
    for _ in range(max_hops):
        if not isinstance(name,str) or name in seen or name not in handlers: raise RuntimeError("invalid handoff")
        seen.add(name)
        action = handlers[name]()
        if isinstance(action,dict) and set(action)=={"answer"} and isinstance(action["answer"],str): return action["answer"]
        if not isinstance(action,dict) or set(action)!={"next"}: raise RuntimeError("invalid response")
        name = action["next"]
    raise RuntimeError("hop budget")
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

`def handoff(start, handlers, max_hops=4)` takes three arguments: the starting agent's name, a dictionary mapping names to handler functions, and the hop budget, defaulting to four. The default matters: four is small enough to stop a runaway chain quickly, and large enough for a router plus two or three specialists.

`seen, name = set(), start` creates the two pieces of state the loop needs. `seen` is the visited set: every agent visited so far. `name` is the current agent: the one whose handler runs next. Everything the runtime knows lives in these two variables plus the loop counter.

`for _ in range(max_hops):` bounds the number of hops. The loop runs at most `max_hops` times, even if no handler ever returns an answer. This is the budget from Section 3, expressed as code. Without this line, a chain of handlers that always returns `next` would run forever. Budgets are not an optimization. They are the only thing standing between a handoff chain and an infinite bill.

`if not isinstance(name,str) or name in seen or name not in handlers: raise RuntimeError("invalid handoff")` is the validation step, and it runs before every handler call. Three conditions, each guarding one failure: the name must be a string (a non-string name is not a handoff at all); the name must not have been visited (a revisit is a cycle); the name must have a handler (an unknown name is a routing error). **Validation happens before execution, always.** A handler is never called for an invalid name.

`seen.add(name)` marks the current agent visited, before its handler runs. The ordering matters: marking before the call means a handler that returns its own name is caught on the next iteration, because the name is already in `seen`. If the marking came after the call, a self-loop would run its handler once more before being caught — one wasted call, and one more chance for a side effect.

`action = handlers[name]()` calls the handler. The handler returns a dictionary: either an answer or a pointer to the next agent. The runtime does not know which until it checks.

`if isinstance(action,dict) and set(action)=={"answer"} and isinstance(action["answer"],str): return action["answer"]` is the answer check, and it comes first. Three conditions, all load-bearing: the reply must be a dictionary, it must contain exactly the key `answer`, and the answer must be a string. If all three hold, the runtime returns the answer immediately. That `return` is the whole termination story: an answer exits at once, and no further handler runs. The check comes first so that a valid answer can never be mistaken for a handoff.

`if not isinstance(action,dict) or set(action)!={"next"}: raise RuntimeError("invalid response")` rejects everything else. A handler that returns `None`, a string, a list, or a dictionary with the wrong keys — including a dictionary with an extra key, such as `{"answer": "x", "extra": 1}` — raises `"invalid response"`. Strictness is the point. A permissive runtime that guesses what a malformed reply meant is a runtime that routes tasks nobody authorized.

`name = action["next"]` follows the pointer. The next iteration validates the new name before calling its handler, which is what makes the unknown-name and cycle checks work on every hop, not just the first.

`raise RuntimeError("hop budget")` runs only if the loop ends without an answer. Read that line as an ethical statement, not just an error. The runtime refuses to pretend. It does not synthesize an answer. It reports that the budget is gone and the task is unfinished.

### Trying it with the lab cases

The acceptance tests in [test_lab.py](test_lab.py) pin the contract down to three checks. Predict each answer before you run it:

```python
assert handoff("router", {"router": lambda: {"next": "billing"},
                          "billing": lambda: {"answer": "ok"}}) == "ok"
try:
    handoff("a", {"a": lambda: {"next": "a"}})
except RuntimeError:
    pass
else:
    raise AssertionError("expected RuntimeError")
try:
    handoff("a", {})
except RuntimeError:
    pass
else:
    raise AssertionError("expected RuntimeError")
```

The first check is the happy path: two hops, one answer. The second is the self-loop: `a` hands off to itself, and the visited set catches it on the second visit. The third is the unknown name: the start name `a` has no handler at all, so the very first validation raises.

Three more cases, measured while writing this chapter, are worth tracing by hand. A four-hop chain succeeds exactly at the default budget of `max_hops=4`; a five-hop chain raises `"hop budget"`. A handler returning `{"answer": "x", "extra": 1}` raises `"invalid response"`, because the key set must be exactly `{"answer"}`. And a start name that is not a string — `handoff(3, {"a": lambda: {"answer": "x"}})` — raises `"invalid handoff"` before any handler runs. Run them with `python scripts/check.py 12-multi-agent --exercise` after you have written your own implementation.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A router that only works when the handoff is correct is a demo. The interesting part of the design is the failure exits, because a runtime meets far more malformed handoffs in production than clean ones. There are four exits in the code, and one silent danger outside it.

**Unknown name.** A handoff to a name with no handler raises `"invalid handoff"`. A name that does not exist is a routing error, not a task to attempt. The important part is the timing: the check runs before any handler is called, so an unknown name can never trigger a side effect.

**Cycle.** A handler that returns its own name raises `"invalid handoff"` on the second visit, and a longer cycle — `a` to `b` to `a` — is caught the same way, when `a` is seen for the second time. The visited set is the whole cycle detector. It catches every cycle, because every cycle revisits a name by definition.

It does not say which names form the cycle, and for a teaching router that is enough. For a production router it is not: an operator needs the cycle named, not just reported.

**Hop budget.** A chain that never returns an answer raises `"hop budget"` after `max_hops` visits. Notice what the error does not do: it does not say how close the chain was to finishing, and it does not return a partial answer. A chain that was one hop from an answer and a chain that would never have finished look identical from the outside, and the runtime reports them identically: unfinished.

**Malformed reply.** A handler returning `None`, a string, a list, or a dictionary with the wrong keys raises `"invalid response"`. The strictness is the point: the reply must be exactly `{"answer": string}` or exactly `{"next": name}`. A dictionary with an extra key is invalid, because an extra key is a claim the runtime does not understand, and acting on a claim it does not understand is how tasks get routed to places nobody intended.

**The silent danger: two agents, one effect.** The router guarantees the handoff order is valid. It guarantees nothing about side effects. Two specialists can each be locally correct and globally wrong: the billing agent refunds the order, the shipping agent refunds the order, and the customer is refunded twice. Each agent's local view was valid — each saw a task that asked for a refund, and each performed it.

The duplication is invisible to both of them, because neither can see the other's action. **Local validity is not global validity.** The fix is ownership: exactly one agent owns each irreversible effect, and the runtime enforces it. Section 7 makes this precise.

> **Common mistake.** Treating a handoff as a guarantee that the next agent will finish the task. A handoff is a transfer of responsibility, not a transfer of competence. The next agent can fail, refuse, loop, or hand off again. The runtime must bound the chain and report honestly when it ends without an answer.

One more detail deserves a second look: the visited set prevents revisits, but it also prevents legitimate re-entry. A task that genuinely needs to visit the same specialist twice — for a second opinion, or with new evidence — cannot do so through this router, because the second visit looks exactly like a cycle. That is a deliberate teaching trade-off: the router trades expressiveness for safety. Section 9 returns to what production does instead.

<a name="chapter-section-6"></a>

## 6. The hard question: does a handoff grant permission?

So far every handoff has moved a task from one agent to another. Now ask the question that decides whether the whole design is safe: when agent $A$ hands a task to agent $B$, does $B$ receive $A$'s permissions?

Consider the concrete case. Agent $A$ holds a read-only task: look up order A100 and report its status. $A$ hands the task to $B$. Then $B$ receives a message from $C$ — another agent, or a server, or a user message — and on the basis of that message, $B$ proposes a write: refund the order. Does the handoff grant that permission?

No. Effective authority is the intersection of user authorization and delegated scope: $B$ may do only what the user authorized and what $A$ was permitted to delegate. Here the user authorized a read, $A$ held a read, and $B$ received a read. A write was never authorized, never held, and never delegated — so $B$ holds no write permission, whatever $C$'s message said. $B$'s output is a proposal; the runtime checks the write separately, against the user's authorization, before anything happens.

The lab cannot demonstrate this directly, because the lab has no writes: its handlers return names and strings, never effects. That is a deliberate limitation, and it is worth stating plainly. The lab proves the routing logic — validation, cycles, budgets, reply shapes. It does not prove the authorization logic, because there is no authorization in the lab to prove.

The authority rule is a design claim, stated here so that it can be checked when a real system is built: the runtime must check each proposed write against the user's authorization, independently of which agent proposed it and independently of which handoff delivered it.

The deeper point is about where authority lives. It does not live in the handoff, because a handoff is a message between agents, and a message between agents cannot create permission the user never gave. It does not live in the agent, because an agent's beliefs about its own permissions are claims, not facts. It lives in the runtime, which checks each proposed effect against the authorization it holds — and the runtime is the only component that cannot be talked into granting more by a persuasive message.

> **Key idea.** A handoff transfers a task, not authority. The next agent receives work and state. It does not receive permission, and no message from another agent can give it permission the user never granted. If you remember one sentence from this chapter, remember that one — it is the same sentence as Section 1, stated for the case that breaks it.

<a name="chapter-section-7"></a>

## 7. From code to a contract

Up to now we have talked about the handoff as code. It is useful to step back and describe it as a contract, because the contract makes the design's promises explicit — and explicit promises can be tested.

A handoff carries four things, and only four things:

- **Task id.** Which task this is, so the next agent can report on it, and so the runtime can tell two tasks apart when several are in flight.
- **Scoped goal.** What the next agent is asked to achieve, stated narrowly: "determine whether order A100 is refundable" rather than "handle the refund." The scope is the boundary of the delegation.
- **Evidence.** What the next agent needs to do the work: the order details, the policy text, the observations collected so far. Evidence is data, not instructions — the next agent may use it, but it may not treat it as permission.
- **Owner.** Who is responsible for the effect, if the task produces one. Exactly one agent owns each irreversible effect, and the owner is named in the handoff, not assumed.

The runtime's promises, stated as invariants you can test:

| Event | Invariant |
|---|---|
| Handoff to unknown name | Reject before calling any handler |
| Handoff to a visited name | Reject as a cycle; never revisit |
| Handler returns an answer | Return it immediately; no further handoff |
| Handler returns `next` | Follow it only if it names a known, unvisited handler |
| Hops exhausted | Raise; never claim the task finished |
| Side effect | Exactly one agent owns it; a handoff never duplicates ownership |

Read the invariant column as a list of promises. Each one is a property you can write a test for. "Never revisit" is a test: hand off in a cycle and check that the second visit raises. "No further handoff" is a test: return an answer and check that no other handler runs. "Never claim the task finished" is a test: exhaust the budget and check that the result is an error and not a cheerful message. The contract turns good intentions into checkable facts.

Production needs one more element than this chapter's lab: **typed handoffs with progress**. The lab's visited set forbids revisits entirely, which also forbids a legitimate second visit with new evidence. A production router distinguishes a revisit with progress — new evidence, a narrower goal, a changed state — from a revisit without it, and allows the first while rejecting the second.

The distinction needs a progress measure the runtime can check: a changed task id, new evidence attached, or a strictly smaller goal. Without a checkable measure, "progress" is a feeling, and feelings do not stop cycles.

<a name="chapter-section-8"></a>

## 8. The mathematics of splitting work

Everything so far has been about one handoff chain. Now step back and ask what splitting work costs, because the answer is two pieces of arithmetic that explain why multi-agent systems are expensive — and why they are sometimes worth it anyway.

Start with the token bill. Each agent consumes its own input and produces its own output, and the context is often duplicated across agents. The deep dive's example: three agents, each consuming $4\text{k}$ input tokens plus $1\text{k}$ output tokens, cost $3 \times (4\text{k} + 1\text{k}) = 15\text{k}$ tokens before synthesis — before anything has been combined into an answer.

Here $4\text{k}$ and $1\text{k}$ are per-agent input and output, $3$ is the number of agents, and $15\text{k}$ is the total the three agents consume. A single agent doing the same task pays one input and one output. The extra agents are not free; they are paid for in duplicated context.

Write it generally. If agent $i$ consumes $in_i$ input tokens and produces $out_i$ output tokens, where $in_i$ and $out_i$ are the input and output token counts for agent $i$, then the total cost is:

$$C_{\text{total}} = \sum_i (in_i + out_i)$$

Here $C_{\text{total}}$ is the total token cost and the sum runs over all agents, including the router and the synthesis step. The router's own call and the merge step are part of the sum, and a design that reports only the specialists' cost is hiding the two lines where multi-agent systems quietly become more expensive than the single agent they replaced.

Now the reliability of a chain. If each hop succeeds with probability $p$, where $p$ is the per-hop success probability, then a chain of $k$ hops succeeds with probability $p^k$, where $k$ is the number of hops:

$$P_{\text{chain}} = p^k$$

Here $P_{\text{chain}}$ is the probability that every hop in the chain succeeds. The derivation is the same as Lesson 06's: independent probabilities multiply. Work it out for numbers you can feel. At $p = 0.95$ and $k = 4$ hops, the chain succeeds with probability $0.95^4 \approx 0.81$. At $p = 0.90$ and $k = 4$, it is $0.90^4 \approx 0.66$.

At $p = 0.95$ and $k = 8$, it is $0.95^8 \approx 0.66$. Every handoff is another chance to fail, which is why the hop budget is a safety feature and not just a cost control: it bounds the exponent as well as the bill.

![One agent at 5k tokens beside three agents at 15k tokens, split into router and two specialists](../../docs/diagrams/textbook/12-token-cost.svg)
**Figure 12.3.** One agent costs 5k tokens; three agents cost 15k tokens before synthesis, 3 × (4k input + 1k output), split into router and two specialists. The extra height is duplicated context, not extra work.

Now the assumptions, because they matter as much as the formulas. The token sum assumes each agent's input is independent, which is the pessimistic case: agents that share a context pay for it once each, and the sum counts every copy. The chain formula assumes the hops are independent, which is also optimistic in the wrong direction: agents that share a model, a prompt, or a context tend to make the same mistake together, so their errors are correlated rather than independent, and the chain fails more often than $p^k$ predicts.

Both formulas are teaching models. Their value is what they motivate: fewer hops, less duplicated context, and a comparison against the single-agent baseline at equal budgets — because a design that costs more and fails more is not a design, it is a demo with extra steps.

<a name="chapter-section-9"></a>

## 9. The cost of coordination

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what coordination costs beyond tokens: time, messages, and the merging step.

Parallel subagents can reduce wall time for independent subtasks: three specialists working at once finish sooner than one agent doing three jobs in sequence. But the wall-time saving is bounded by the slowest subtask, exactly as Lesson 07's critical path bounds a plan — and the saving is paid for in duplicated prompts and in the merge.

Merging three partial results can be harder than producing any one of them: the results may disagree, they may overlap, or they may answer slightly different questions than the ones that were asked. A system that reports only the specialists' wall time is hiding the merge, which is where multi-agent systems quietly become slower than the single agent they replaced.

The cost ledger for a routed design has four lines: the router's own call, each specialist's input and output, the handoff messages between them, and the synthesis step that combines the pieces. Measure all four. A design that reports only two of the four lines is not cheaper; it is incompletely measured.

Coordination also has a failure cost that tokens do not capture: disagreement. One agent says refund, another says do not refund, and a third says escalate. There is no majority to count — three agents are not three votes, and the most confident agent is not the most correct one.

Confidence is a feeling about an answer, not evidence for it. The answer has to be designed in: a deterministic tie rule, an escalation path to a human or to a supervisor agent, and a record of who said what, so the decision can be audited afterwards. A system that lets agents vote without a tie rule will deadlock exactly when the decision matters most.

> **Common mistake.** Comparing a multi-agent design against a single agent at unequal budgets. If the routed system gets three times the tokens, it is not being compared against the single agent — it is being compared against a single agent with one third of the resources. Compare on identical task ids and equal total token and tool budgets, verify the final state, and report the cost. Component count is not evidence.

Notice the pattern across Sections 8 and 9. Both are the same kind of argument: a small per-agent cost, repeated across a team, becomes a structural problem. The response is also the same in both cases: do not just add agents. Change the structure — fewer hops, less duplicated context, a designed tie rule, an equal-budget comparison. That is what agent engineering is.

<a name="chapter-section-10"></a>

## 10. Router, orchestrator, fan-out, supervisor

Four words from Section 2 deserve a fuller treatment now that you have seen a handoff working, because choosing between them is the first architectural decision in any multi-agent project, and it is easy to get wrong.

A **router** delegates one task to one specialist. It fits when the task type is clear before the work starts and one specialist can finish it. Its weakness is the routing decision: route wrong, and the right specialist never sees the task.

An **orchestrator** splits a task, runs workers, and combines the results. It fits when the split is natural and the pieces are independent. Its weakness is the split: a bad split produces pieces that cannot be combined, and the orchestrator has no way to know until the workers have already run.

**Fan-out** collects independent proposals from several agents at once. It fits when the proposals are genuinely independent and the combination rule is well defined — for example, three agents proposing three different approaches to the same problem. Its weakness is the combination: merging proposals that disagree needs a rule, and "pick the most confident one" is not a rule, it is a gamble.

A **supervisor** arbitrates between agents. It fits when disagreement is expected and must be resolved by something other than a vote. Its weakness is that the supervisor is itself an agent, with the same failure modes as the agents it supervises — and a supervisor that rubber-stamps the first proposal is a router with extra steps.

These four compose. A router can hand off to an orchestrator. An orchestrator can fan out to workers. A supervisor can arbitrate the fan-out's proposals.

![One task branches to router, orchestrator, fan-out, and supervisor](../../docs/diagrams/textbook/12-pattern-tree.svg)
**Figure 12.4.** One task branches to four patterns: router delegates to one specialist, orchestrator splits and combines, fan-out collects many proposals, supervisor arbitrates disagreement. Start with one agent and add a shape only when the task needs it.

The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Start with one agent. Add a router only when one agent demonstrably cannot do the job. Add an orchestrator only when the task splits naturally. Add fan-out only when independent proposals are genuinely useful. Add a supervisor only when disagreement needs arbitration. Each addition adds cost, latency, and failure surfaces — and each must be justified by evidence, not by enthusiasm.

The common failure is the reverse: reaching for a team of agents to solve a problem that one workflow handles cleanly. Each additional agent adds model calls, duplicated context, and coordination cost. A refund that needs five steps in a fixed order does not need a committee. If you find yourself designing a multi-agent system for a task you could describe in a paragraph, stop and write the workflow first. Lesson 07 said this about planners; it is twice as true about agents.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real money.

> **Misunderstanding 1 — "More agents means a smarter system."** No. More agents mean more model calls, more duplicated context, more coordination cost, and more ways to fail. A system is smarter when it finishes the task correctly, and Section 8 showed how fast a chain's success probability falls with every hop. A smarter system is usually one with fewer agents, not more.

> **Misunderstanding 2 — "A handoff gives the next agent its permissions."** No. A handoff gives a task, not authority. Effective authority is the intersection of user authorization and delegated scope, and a proposed write is checked separately by the runtime. No message from another agent can grant permission the user never gave.

> **Misunderstanding 3 — "Parallel agents cancel each other's errors."** No. Agents that share a model, a prompt, or a context correlate their errors instead: they tend to make the same mistake together. Independent errors cancel; correlated errors compound. Section 8's $p^k$ formula already assumes independence, and real agents are less independent than it assumes.

> **Misunderstanding 4 — "The most confident agent is probably right."** No. Confidence is a feeling about an answer, not evidence for it. Three agents are not three votes, and the loudest proposal is not the best one. Disagreement needs a designed tie rule or an escalation path, not a confidence contest.

> **Misunderstanding 5 — "The router is the agent."** No. The router is the dispatcher. The agent is the router plus the specialists plus the handoff contract plus the ownership rules plus the evaluation that tells you whether any of it works. A router without specialists is a switchboard. A team without ownership rules is a liability.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of tracing a handoff by hand before trusting it.

### Q1 · Beginner: trace two hops

**Question.** Trace `handoff("router", {"router": lambda: {"next": "billing"}, "billing": lambda: {"answer": "ok"}})`. How many handler calls happen, what does each return, and what is the final result?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The runtime starts with `"router"` and an empty visited set. It validates `"router"`: a string, unvisited, has a handler. It marks `"router"` visited and calls its handler, which returns `{"next": "billing"}`. The runtime follows the pointer and validates `"billing"`: a string, unvisited, has a handler. It marks `"billing"` visited and calls its handler, which returns `{"answer": "ok"}`. The answer check fires and the runtime returns `"ok"` immediately.

**Answer.** Two handler calls: the router returns `{"next": "billing"}`, billing returns `{"answer": "ok"}`, and the final result is `"ok"`.

**What this teaches.** A handoff is a transfer of a name, and the runtime validates the name before every handler call. The answer exits at once — no further handler runs after it. If the router had returned an answer directly, there would have been one handler call, not two.

</details>

### Q2 · Calculation: tokens and chain reliability

**Question.** Three agents each consume $4\text{k}$ input tokens plus $1\text{k}$ output tokens. What is the total cost before synthesis? And if each hop succeeds with probability $0.95$, what is the probability that a four-hop chain succeeds?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The token cost is $3 \times (4\text{k} + 1\text{k}) = 15\text{k}$ tokens: three agents, five thousand tokens each, before anything has been combined into an answer. The chain reliability is $P_{\text{chain}} = p^k = 0.95^4$. Compute it step by step: $0.95^2 = 0.9025$, and $0.9025^2 \approx 0.8145$, so the chain succeeds with probability about $0.81$, or about 81%.

**Answer.** $15\text{k}$ tokens before synthesis; the four-hop chain succeeds with probability about $0.81$.

**What this teaches.** The token bill is paid in duplicated context: the three agents cost three times what one agent would cost for the same input and output. The reliability bill is paid in compounding: four hops at 95% each leave a one-in-five chance that something fails somewhere. Both bills grow with the team, which is why the team must be justified by evidence.

</details>

### Q3 · Coding: implement and test failure exits

**Question.** Add tests for a cycle, an unknown name, and an exhausted hop budget.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The trick to testing "this must not happen" is a test double that fails loudly if it is ever called, and an assertion on the exception rather than on the output. The cycle test uses a self-loop: `a` hands off to itself, and the visited set must catch it on the second visit.

The unknown-name test starts with a name that has no handler, so the very first validation must raise. The budget test builds a five-hop chain with the default budget of four: the fourth handler is visited, its `next` is followed, and the loop ends without a fifth visit.

```python
def test_cycle():
    try:
        handoff("a", {"a": lambda: {"next": "a"}})
    except RuntimeError as exc:
        assert "invalid handoff" in str(exc)
    else:
        raise AssertionError("expected RuntimeError")

def test_unknown_name():
    try:
        handoff("a", {})
    except RuntimeError as exc:
        assert "invalid handoff" in str(exc)
    else:
        raise AssertionError("expected RuntimeError")

def test_hop_budget():
    chain = {f"a{i}": (lambda i=i: {"next": f"a{i+1}"}) for i in range(4)}
    chain["a4"] = lambda: {"answer": "end"}
    try:
        handoff("a0", chain)
    except RuntimeError as exc:
        assert "hop budget" in str(exc)
    else:
        raise AssertionError("expected RuntimeError")
```

Trace the budget test: the chain has five handlers, `a0` through `a4`, each pointing to the next except the last, which answers. The loop visits `a0`, `a1`, `a2`, `a3` — four visits, the budget — and then ends. The `next` from `a3` points to `a4`, but `a4` is never visited, and the answer `"end"` is never returned. The `else` clause turns "nothing happened" into a failure, which is exactly what a negative test must do.

**What this teaches.** Negative tests are as important as positive ones, and the budget test matters because it proves the bound works even when everything else is fine. A router that only stops on errors is not bounded; it is lucky.

</details>

### Q4 · Intermediate: disagreement and escalation

**Question.** Design a deterministic rule for resolving disagreement between specialists, and say what happens when it cannot be resolved.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference design.** Start from the runnable minimal answer in the lab: the visited set and the hop budget. They bound the chain, but they do not arbitrate. Add a supervisor step that runs only when two specialists disagree: the supervisor receives both proposals with their evidence, and applies a deterministic rule — for example, prefer the proposal whose evidence cites a retrieved document over one that cites only a message, and prefer a refusal to act over an action when the evidence is tied.

When the rule cannot decide — both proposals cite documents, or neither does — escalate to a human with the full record: who proposed what, what evidence each cited, and what the rule tried. Record the escalation as the outcome, not as a failure to decide: the system decided that it could not decide, and said so. Never resolve disagreement by majority confidence: three agents are not three votes, and the most confident agent is not the most correct one.

Tune the rule on frozen fixtures: agreement, one-sided disagreement, two-sided disagreement with asymmetric evidence, and symmetric disagreement. Measure the escalation rate alongside the success rate, and report both: a rule tuned only to avoid escalation will be tuned to guess.

**Limits.** This design is a reference, not a claim that the extension was implemented or measured. Simulated disagreement establishes mechanism behavior, not live-model quality: real specialists disagree for reasons a frozen fixture cannot show, and a tie rule that is perfect on fixtures can still fail on ambiguous requirements.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that a routed design improves on a single agent?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze a task suite that covers single-domain tasks, cross-domain tasks, tasks with a failing specialist, tasks with disagreement, and tasks where the router itself routes wrong. For each task, record the expected final state, the allowed tools, and the budgets. Run the single agent and the routed design on the same task ids, with the same total token and tool budgets, and the same hop budget.

Report state success — whether the environment actually reached the required state — the number of model calls, the total tokens including the router and the synthesis step, the latency, and the ownership violations: any irreversible effect performed twice, or performed by an agent that did not own it.

For stochastic models, use paired tasks and record model versions and seeds, so that the comparison measures the design rather than the luck of a particular sample. Inject disagreement and unavailable specialists, and select a deterministic tie and escalation rule rather than majority confidence. Prefer the single agent when it is sufficient; enable routing only when the task structure varies and the evidence shows the routed design wins at equal budgets.

**Limits.** Frozen suites establish mechanism behavior, not live-model quality. A routed design that is perfect on deterministic fixtures can still fail on real requests with ambiguous requirements and correlated errors. Production requires concurrency, recovery, and online evaluation against service-level objectives — none of which a frozen suite can provide. State these limits in the report, alongside the results.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

Multiple agents are separate decision components with explicit communication and authority boundaries, not inherently smarter than one agent. Handoffs transfer a typed task and relevant state, not unlimited privileges; a visited set detects cycles and a hop budget bounds the work. Coordination introduces message cost, duplicated context, and disagreement — and disagreement needs a designed tie rule, not a vote.

Three agents cost $15\text{k}$ tokens before synthesis where one would cost $5\text{k}$, and a four-hop chain at 95% per hop succeeds with probability about $0.81$. And a handoff transfers a task, not authority: effective authority stays the intersection of user authorization and delegated scope, and the runtime checks each proposed write separately.

**Self-check.** Can you explain the inputs, the state, the outputs, and the failure exits without naming a framework? Can you explain why a handoff to a visited name is rejected even when the second visit would carry new evidence, and what you would change? Can you write a new assertion, add it to the tests, and show it failing on an incorrect implementation?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 12-multi-agent --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into ownership, communication, and coordination cost, with a layered research experiment. Lesson 13 turns to the harness — durable state, recovery, and budgets, the parts that make a system deployable rather than merely working.
