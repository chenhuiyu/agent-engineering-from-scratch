# Build an agent before learning an agent framework

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Core · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lessons 01–05, especially tool calling (Lesson 05)

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have a working loop and a concrete sense of what can go wrong. Second pass: Sections 5–9, then run the research experiment in [research.py](research.py) and change one variable at a time. The mathematics in Sections 8 and 9 is the reason the engineering in Sections 5 and 6 exists. Read them in that order and the formulas will feel earned rather than imposed.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A question that needs a loop](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the loop](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: how do you know you are stuck?](#chapter-section-6)
- [7. From code to a state machine](#chapter-section-7)
- [8. The mathematics of long horizons](#chapter-section-8)
- [9. The cost of remembering everything](#chapter-section-9)
- [10. Workflow, agent, harness](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A question that needs a loop

Looking up an order takes one tool call, but delivering its status needs a second decision. What if the budget is one?

![Three-panel example: Model proposes a lookup — Decisions left: 0 — The runtime calls the tool. / Tool returns an observation — Order shipped — An observation isn't a final answer. / Budget exhausted — Task incomplete — A second decision would finish it.](../../docs/diagrams/textbook/06-mobile-example.svg)
**Figure 6.1.** A second decision would finish it.

Imagine you run a small online shop. A customer writes in: "Where is my order A100?" That is a straightforward question. A program can answer it: look up the order, return the status. One input, one fixed path, one answer.

Now the customer follows up: "If it has not shipped yet, can I cancel it?" The next step suddenly depends on what you find. If the order shipped, the answer is about delivery dates. If it has not shipped, the answer is about cancellation. The program cannot know which branch to take until it has looked.

Then it gets worse. "If it shipped, when will it arrive — and can I change the delivery address?" Now the path branches on every answer. A third question depends on the second answer, which depends on the first lookup. You could keep adding if-statements. For a while, that works.

It stops working when the branching grows. More tasks, more tools, more context — and the number of possible paths explodes. No programmer can enumerate them all in advance. This is the exact point where a conventional program runs out of road.

An agent is the answer to that problem, and the answer is smaller than the hype suggests. You keep the program. You keep the code that owns state, permission, and stopping. The one thing you change is who picks the next step: instead of the programmer fixing the path in advance, a model proposes the next step, and the runtime decides whether to allow it.

> **Key idea.** The model proposes; the runtime disposes. The model suggests what to do next. The code checks the suggestion, executes it if permitted, records what happened, and decides whether to continue. If you remember one sentence from this chapter, remember that one.

That is the whole idea. The rest of this chapter is the engineering that makes it safe: how the loop is built, how it stops, how it fails, and how you tell a genuinely stuck loop from a merely slow one.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any framework, any acronym, or any code, there are five words. Learn them properly and the rest of the course is variations on a theme. Rush past them and every later chapter will feel mysterious.

### loop

A loop repeats a block of logic until a stopping condition is met. Here, the block is: ask what to do next, check the proposal, do it if allowed, record the result.

### state

State is everything the runtime knows so far: the task, the observations collected, and the budget remaining. The loop reads state to decide, and every iteration updates it.

### policy

A policy proposes an action from state. During learning it can be a five-line Python function. Later it can be a model. The runtime does not care which, because the safety boundary does not live in the policy.

### environment

The environment is the world that actions affect: a database, a web service, a file system. It returns observations, and it is the only source of ground truth about what actually happened.

### observation

An observation is the result returned by the environment: a success, a failure, or something uncertain. It is data, not a verdict. The runtime records it and the next decision can use it.

Notice what is missing from these definitions. There is no mention of a particular model, a particular framework, or a particular prompting trick. That is deliberate. The loop is a runtime idea, not a model idea. You can understand all of it with a toy function standing in for the model, no GPU, no API key, no account. That is exactly what this chapter does.

One more distinction, because it prevents a common confusion later: a **workflow** fixes its major paths in code. An **agent** lets a policy choose the next action dynamically. A **harness** is everything around the loop — state, recovery, budgets, evaluation. They compose. Section 10 returns to when each one is the right tool.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us watch a single task go through the loop. A user asks where order A100 is. The runtime allows at most three model decisions. Here is the whole run:

![Six-step order lookup trace](../../docs/diagrams/textbook/06-loop-trace.svg)
**Figure 6.2.** Read steps 1–6: order lookup uses two model decisions and one tool invocation. Purple denotes model, blue tool, teal task/observation, green successful termination.

Walk through it slowly, because every later section refers back to this trace.

The first decision sees an empty history. It knows the task — find order A100 — and nothing else. It proposes a tool call: `lookup(A100)`. The runtime validates the proposal and calls the tool. The tool returns `shipped`. The runtime appends that observation to the history. One decision is spent; two remain.

The second decision sees the history: one tool call, one observation. The order has shipped, so there is nothing left to do. It returns a final answer. The runtime accepts it and stops. One decision remains unused, and that is fine. An unused budget is not waste; it is headroom.

| Step | History before decision | Proposal | Result | Decisions left |
|---|---|---|---|---:|
| 0 | [] | None | None | 3 |
| 1 | [] | lookup(A100) | shipped | 2 |
| 2 | [lookup, shipped] | final | No further tool call | 1 |

Three things in this table deserve attention.

First, **count decisions and tool calls separately**. They are different numbers. Here there are two decisions and one tool call. A final answer is a decision, but it performs no tool call. Confusing the two counts is the single most common arithmetic mistake in this chapter, and it shows up again in Exercise Q1.

Second, **the observation is appended before the next decision**. That is what makes the loop a loop rather than a repeated guess: each decision sees everything that happened before it. If the runtime forgot to record the observation, the second decision would repeat the first one forever.

Third, notice what does not happen. The runtime never asks the model whether it is done. It never trusts a sentence like "I have finished." **Termination is a structural fact: a valid final proposal, or an exhausted budget.** The loop ends because the rules say so, not because the model feels complete. That distinction is the difference between a demo and a system.

Now consider the unhappy version of the same run. Suppose the tool returns an error, or the model proposes a malformed action, or three decisions pass without a final answer. The loop still has to end, and it has to end honestly. It cannot print "success" when nothing succeeded. Section 5 is entirely about these endings.

<a name="chapter-section-4"></a>

## 4. Building the loop

Here is the complete loop. It is fifteen lines long, and you should read every one of them, because there is nothing else hiding behind it — no framework, no hidden state, no magic.

```python
import copy

def run(model, tool, max_steps=5):
    events = []
    for _ in range(max_steps):
        action = model(copy.deepcopy(events))
        if not isinstance(action, dict):
            raise RuntimeError("invalid action")
        if set(action) == {"final"} and isinstance(action["final"], str):
            return action["final"], events
        if (set(action) != {"tool", "args"}
            or not isinstance(action["tool"], str)
            or not isinstance(action["args"], dict)):
            raise RuntimeError("invalid action")
        result = tool(action["tool"], action["args"])
        events.append({"action": action, "result": result})
    raise RuntimeError("step budget exhausted")
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

`events = []` creates the history. It is a list of actions and their results, in order. Everything the loop knows about the past lives here, and nothing else does. There is no hidden memory.

`for _ in range(max_steps)` bounds the number of decisions. The loop runs at most `max_steps` times, even if the policy never finishes. This is the budget from Section 3, expressed as code. Without this line, a policy that never returns a final answer would run forever. Budgets are not an optimization. They are the only thing standing between a loop and an infinite bill.

`action = model(copy.deepcopy(events))` asks the policy what to do, and hands it a **deep copy** of the history. The copy matters, and it is worth pausing on. If the runtime handed over the real list, a misbehaving policy could mutate it — delete events, rewrite results — and the runtime would never know its own record had been tampered with. The copy prevents that.

But be precise about what the copy does and does not do. It protects the runtime's record. It does not provide a security sandbox. A policy can still return a gigantic action, or a string designed to confuse a downstream system. Those dangers are handled by the validation that comes next, not by the copy. Copying is hygiene, not security.

Then comes the validation, in a deliberate order. First, `if not isinstance(action, dict)` rejects anything that is not a dictionary at all. A model that returns a bare string, a list, or nothing is stopped here, before anything else happens.

Second, the final answer is checked before anything else: `if set(action) == {"final"} and isinstance(action["final"], str)`. Two conditions, both load-bearing. The action must contain exactly the key `final`, and its value must be a string. If both hold, the loop returns immediately. That `return` is the whole termination story: a terminal decision exits at once, and no tool can run after it. The check comes first so that a valid final can never be mistaken for a tool call.

Third, everything else must match the tool shape exactly: `set(action) != {"tool", "args"}` rejects extra or missing keys; the tool name must be a string; the arguments must be a dictionary. An action with three keys is invalid. An action with a missing `args` is invalid. Strictness is the point. A permissive runtime that guesses what a malformed action meant is a runtime that executes things nobody authorized.

Only after all three checks does the tool actually run: `result = tool(action["tool"], action["args"])`. And only after the tool returns does the runtime record the event. If the tool raises an exception, nothing is recorded, and the exception propagates to the caller. The base lab does not catch it. Section 5 explains why that is a deliberate teaching choice and what production must do instead.

If the loop runs out of iterations without a final answer, the last line raises `RuntimeError("step budget exhausted")`. Read that line as an ethical statement, not just an error. The runtime refuses to pretend. It does not synthesize a success message. It reports that the budget is gone and the task is unfinished. A system that fails honestly is worth more than a system that succeeds by lying.

### Trying it with a toy policy

A policy does not have to be a model. During learning, a five-line function is better than a model, because you can see exactly what it will do. Here is the smallest possible one:

```python
def model(history):
    if not history:
        return {"tool": "lookup", "args": {"order": "A100"}}
    return {"final": "Order " + history[-1]["result"]}

def tool(name, args):
    if name != "lookup" or args != {"order": "A100"}:
        raise ValueError("invalid request")
    return "shipped"

answer, events = run(model, tool, 3)
assert answer == "Order shipped"
assert len(events) == 1
```

Trace it by hand before you run it. The first call sees an empty history and proposes the lookup. The tool returns `"shipped"`, and one event is recorded. The second call sees one event and returns a final answer: `"Order " + "shipped"`. The loop returns `"Order shipped"` with one event. Two decisions, one tool call, one unused decision — exactly the trace in Figure 6.2.

The assertions are not decoration. They are the contract, written as checks: the answer is the string you expect, and exactly one tool call happened. When you write your own implementation in [exercise.py](exercise.py), these are the kinds of checks that will tell you whether it works. Run them with `python scripts/check.py 06-agent-loop --exercise`.

### What this code is not

This is not neural model training. Nothing here learns. This is not a live language-model experiment; the "model" is a function you wrote. And this is not a framework — there is no plugin system, no configuration file, no hidden behavior.

That spareness is the point. When you later use a real agent framework, it will do many things at once: manage prompts, retry failures, stream tokens, log traces. Each of those features will be easier to understand because you have already seen the fifteen lines underneath. Frameworks add convenience. They do not change the loop.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A loop that only works when everything goes right is a demo. The interesting part of the design is the failure exits, because a runtime meets far more malformed proposals and exhausted budgets in production than clean runs. There are three exits in the code, and one silent danger outside it.

**Malformed action.** A policy can return anything: a string, a list, a dictionary with the wrong keys, a tool name that is a number. The loop rejects all of them with `RuntimeError("invalid action")`, and — this is the important part — it rejects them before any tool runs. **Validation happens before execution, always.** If the order were reversed, a malformed action could trigger a real-world effect before anyone noticed it was malformed.

**Budget exhausted.** A policy can simply never finish. It can propose tool call after tool call, forever. The `for` loop bounds it, and the final `raise` reports it honestly. Notice the error message: "step budget exhausted." It says what happened. It does not say "task complete."

**A tool call after a final answer.** This cannot happen in this code, and that impossibility is a feature rather than an accident. The final check comes first and returns immediately. There is no code path from a valid final to a tool call. If you ever modify this loop, preserve that property. A system that acts after it has declared itself done is a system that can do damage nobody is watching for.

**The silent danger: tool exceptions.** If the tool raises, the exception propagates and the loop stops. The base lab does not catch it, classify it, or retry it. That is a deliberate teaching choice: the lab isolates the control loop, and error classification is a separate concern. But do not mistake the teaching choice for a production design.

In production, failures have kinds, and the kind decides the response. A transient network error deserves a retry. A permanent authorization error deserves a stop. A timeout after a write is the worst kind of all: the effect may or may not have happened, and the correct response is to reconcile — to check what actually happened — rather than blindly retry and risk doing it twice.

Section 6 returns to this, because an unknown effect is also the reason a "stuck" detector must be careful.

> **Common mistake.** Treating the text of a final answer as proof of success. If a user asked for a change in a database, the words "it is done" do not establish that anything changed. The runtime must verify the final state — and the authorization trace — independently. Text about actions is not actions. Section 7 makes this precise.

One more detail deserves a second look: the deep copy. Section 4 said the copy protects the runtime's record but is not a sandbox. Here is the concrete version of that warning. Suppose a policy returns an action whose `args` dictionary is enormous, or contains a string that will confuse a downstream tool.

The copy does nothing about that. The shape check catches the structure; nothing in this loop limits the size. Output objects and observation sizes still need protection, and that protection belongs in the runtime — a size cap before the tool runs, a truncation rule before the observation is stored.

The loop you have is a teaching loop. It is honest about what it does not do.

<a name="chapter-section-6"></a>

## 6. The hard question: how do you know you are stuck?

So far the loop's failures have been loud: a malformed action raises, an exhausted budget raises. But there is a quieter failure, and it is the hardest one in this chapter. What if the loop keeps running, keeps calling tools, keeps getting answers — and never makes progress? How do you tell that apart from a loop that is merely slow?

Consider a concrete case. Your agent polls an asynchronous job: it asks the service for the status, and the service says `pending`. It asks again: `pending`. A third time: `ready`. The job finished. The loop did exactly the right thing, and it called the same action three times to do it.

Now consider the same first two observations, but the job never finishes: `pending`, `pending`, `pending`, forever. The loop is stuck, and every further call is wasted money.

The actions are identical in both cases. The difference lives entirely in the observations. Any detector that looks only at action names cannot tell them apart — and that is the first lesson of this section.

![Contrast legitimate polling with unchanged observations](../../docs/diagrams/textbook/06-failure.svg)
**Figure 6.3.** Align three polls: the action-only detector stops after two — the third would be ready — while the action-plus-observation detector waits and succeeds. Outcomes assume the progress detector and enough remaining decisions; a slower legitimate task can still be stopped falsely.

### Three detectors, one experiment

The research code in [research.py](research.py) compares three detectors on the same two fixtures. The fixtures are deliberately tiny: one job that eventually becomes ready (`pending`, `pending`, `ready`), and one that never does (`pending` forever). The detectors are:

- **None.** No stuck detection at all. Only the hard step budget, set to 8, can stop the loop.
- **Action-only.** Stop when the same action name repeats twice in a row.
- **Progress.** Stop when the same (action, observation) pair repeats three times in a row.

Read the results as a table before looking at the chart. Each cell is a real run of the code, not a prediction.

| Detector | Eventually ready | Never ready |
|---|---|---|
| None | success, 3 calls | budget, 8 calls |
| Action-only | stuck, 2 calls | stuck, 2 calls |
| Progress | success, 3 calls | stuck, 3 calls |

The action-only detector fails on the easy case. It stops the eventually-ready job after two calls, because it sees `poll` twice and concludes the loop is stuck — before the third observation, `ready`, ever arrives. It confuses repetition with stagnation. That is a false stop, and it is the most expensive kind of mistake a detector can make: it kills a task that was about to succeed.

The progress detector does better. It tolerates two identical observations and stops the permanently pending job after three. The eventually-ready job succeeds in three calls; the never-ready job stops in three instead of burning all eight. On these two fixtures, it is strictly better than the other two options.

![Three detectors on two deterministic fixtures](../../docs/diagrams/textbook/06-detectors.svg)
**Figure 6.4.** Actual tool-call counts and outcomes from research.py on two deterministic fixtures. A eventually becomes ready; B never does. Budget-only is still bounded at eight; action-only falsely stops A; progress-aware preserves A and stops B earlier. Bar length is call count, not live-model latency or benchmark accuracy.

### The counterexample that breaks the progress detector

It would be satisfying to stop here and declare the progress detector the answer. It is not. Run the experiment yourself with one change: three `pending` observations, then `ready`. The job is slow, but it finishes on the fourth poll.

```python
run(["pending", "pending", "pending", "ready"], "progress")
# {'status': 'stuck', 'calls': 3}
```

The progress detector stops it after three calls — one call before success. The same detector that saved the eventually-ready job now kills a slightly slower one. The action-only detector fails even earlier, at two calls. Only the no-detector loop succeeds, in four calls.

> **Key idea.** A stuck detector is a heuristic, not a proof. It encodes a bet about how the world behaves: that three unchanged observations mean the job will never change. Sometimes that bet is wrong. No threshold fixes this, because the threshold is a guess about the future disguised as a number. Raise it and you tolerate more slow jobs but burn more calls on stuck ones. Lower it and the reverse. There is no threshold that is right in general.

This is why the hard budget still matters. The detector is an optimization: it stops obvious waste early. The budget is the guarantee: whatever the detector gets wrong, the loop ends. Both layers are necessary, and neither replaces the other.

A production poller needs more than either. It needs:

- **A suitable polling interval**, so it does not hammer the service.
- **The service's retry hints**, when the service offers them.
- **A shared deadline across the whole task**, so waiting consumes the same budget as acting.
- **Normalization**, so that trivially different observations — a timestamp, a request ID — do not disguise a genuinely unchanged situation.
- **Cancellation**, so that a caller can stop the whole thing.

The three detectors in this chapter are the beginning of that design, not the end of it. Exercise Q4 asks you to build the next step.

<a name="chapter-section-7"></a>

## 7. From code to a state machine

Up to now we have talked about the loop as code. It is useful to step back and describe it as a state machine, because the state machine makes the design's promises explicit — and explicit promises can be tested.

Represent the state as $s = (\text{goal}, \text{history}, \text{remaining budget}, \text{status})$. Four parts, one per component: $\text{goal}$ is what the task asks for; $\text{history}$ is everything observed so far; $\text{remaining budget}$ is how many decisions are left; $\text{status}$ is where the loop stands: running, finished, or failed in a specific way.

A state machine describes categories of state and the transitions allowed between them. The loop has a small set of states, and every event in the code maps to exactly one transition:

| Event | Transition | Invariant |
|---|---|---|
| Tool proposal | RUNNING → RUNNING | Consume budget; authorize before execution |
| Valid final | RUNNING → SUCCESS | No subsequent tool action |
| Malformed proposal | RUNNING → INVALID_ACTION | Do not execute it |
| Budget exhausted | RUNNING → BUDGET_EXHAUSTED | Do not claim task success |
| Timeout after write | RUNNING → UNKNOWN_EFFECT | Reconcile rather than blindly repeat |

Read the invariant column as a list of promises. Each one is a property you can write a test for. "No subsequent tool action" is a test: propose a final answer, then check that the tool was never called. "Do not execute it" is a test: propose a malformed action, then check that nothing happened. "Do not claim task success" is a test: exhaust the budget, then check that the result is an error and not a cheerful message. The state machine turns good intentions into checkable facts.

![Crossroads: four exits from the loop](../../docs/diagrams/textbook/06-crossroads.svg)
**Figure 6.5.** The loop at a crossroads: the finish flag is SUCCESS, the stop sign INVALID_ACTION, the empty gauge BUDGET_EXHAUSTED, the question mark UNKNOWN_EFFECT. Only one of the four exits is success.

A policy $\pi(a|s)$ describes the probability of each action given the state. Here $\pi$ is the policy, $a$ is an action, $s$ is the state, and $|$ reads as "given": $\pi(a|s)$ is the probability of choosing action $a$ when the state is $s$. That notation is worth a moment, because it draws the boundary between the two halves of the system precisely.

The policy lives in probability: it may be stochastic, it may be uncertain, it may change its mind. The runtime lives in guarantees: its transitions are deterministic rules, and its invariants hold no matter what the policy proposes. When something goes wrong, that boundary tells you where to look. If the policy proposed something foolish, fix the policy. If an invariant broke, fix the runtime.

Production needs a few more states than this chapter's loop. A task can be CANCELED by its caller, and the loop must stop promptly rather than finishing one more tool call first. A sensitive action can require WAITING_APPROVAL, where the loop pauses for a human. And the timeout case needs UNKNOWN_EFFECT, which is the most honest state in the whole machine: it says "we do not know whether the write happened."

The correct response to UNKNOWN_EFFECT is reconciliation — ask the environment what actually happened, using a stable receipt or query — and never a blind retry. Retrying a write you cannot see can charge a customer twice, book a flight twice, or send a message twice. The state exists so that the code has somewhere to put its uncertainty instead of hiding it.

> **Common mistake.** Treating a final answer as evidence about the world. Producing the text "the order is canceled" does not cancel the order. The text is a claim; the environment is the fact. If a user requested a change, verify the final state and the authorization trace independently of whatever the model said. This is the same mistake as Section 5's silent danger, stated at the level of the whole system: text about actions is not actions.

<a name="chapter-section-8"></a>

## 8. The mathematics of long horizons

Everything so far has been about one loop, one task, a handful of steps. Now step back and ask what happens when the horizon grows. The answer is a piece of arithmetic that explains why agent engineering cares so much about verification, recovery, and budgets.

Start with one step. Suppose a single step is correct with probability $p$. Write it plainly: $p$ is the chance that this one decision, this one tool call, this one observation does what it should.

Now two steps. For both to be correct, the first must be correct and the second must be correct. If the steps are independent — and hold that assumption in mind, because we will come back to it — the probability of both is $p$ multiplied by $p$, or $p^2$. The multiplication is the whole idea: **independent probabilities multiply**.

Three steps: $p^3$. $H$ steps: $p^H$, where $H$ is the number of steps (the horizon). That is the derivation. It takes one line, but it deserves a slow reading, because the exponent is where the trouble lives.

Work it out for numbers you can feel. Take $p = 0.95$, a step that is right nineteen times out of twenty. That sounds reliable. For four steps, $0.95^4 \approx 0.81$ — still good. For twenty steps, $0.95^{20} \approx 0.358$. The same per-step reliability, the same agent, and the chance that all twenty steps go right has fallen below a coin flip.

At $p = 0.90$ and $H = 20$, it is $0.90^{20} \approx 0.12$. At $p = 0.99$ — a step that fails once in a hundred — twenty steps still leave $0.99^{20} \approx 0.82$.

![All-step correctness against horizon length](../../docs/diagrams/textbook/06-reliability.svg)
**Figure 6.6.** Analytical curves $p^H$ for $p=.90$, $.95$ and $.99$. The horizontal axis is steps, the vertical axis all-step correctness. Independence and necessity of every step are teaching assumptions.

Look at the curves and notice two things. First, they fall fast and then flatten: most of the damage is done in the early steps, which is why cutting a horizon from twenty steps to ten is worth more than improving any single step by a point or two. Second, the gap between the curves is enormous at $H = 20$ — $0.99^{20} \approx 0.82$ against $0.95^{20} \approx 0.358$ against $0.90^{20} \approx 0.12$ — which is why per-step reliability is worth investing in, even though it never removes the exponential.

Now the assumptions, because they matter as much as the formula. The derivation assumed the steps are independent, that every step is necessary, and that no step can recover from an error. Real agents violate all three. Errors are often correlated: a confused model makes the same mistake twice. Many steps are not necessary: a clever agent can skip them or combine them. And errors are often recoverable: a verification step can catch a bad tool call and repair it.

So $p^H$ is not a prediction of a real agent's success rate. Treat anyone who quotes it as one with suspicion. It is a teaching model, and its value is what it motivates: shorter horizons, verification after risky steps, recovery instead of blind continuation, and budgets instead of unbounded calls.

The curve is the reason the engineering exists. It tells you that a twenty-step plan with no verification is a bad plan, whatever the model, and that the fix is structural — fewer steps, checked steps, recoverable steps — not a better prompt.

<a name="chapter-section-9"></a>

## 9. The cost of remembering everything

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what the loop remembers, and what remembering costs.

Look again at the code. Every iteration hands the policy a deep copy of the entire history. At step one, the history is empty, so the copy costs nothing. At step two, it holds one event. At step three, two events. At step $H$, it holds $H-1$ events, where $H$ is the number of steps. The total copying work is the sum $0 + 1 + 2 + \ldots + (H-1)$, multiplied by the average event size $b$, where $b$ is the size of one event.

That sum has a closed form. The numbers 0 through $H-1$ add up to $\frac{H(H-1)}{2}$, so the total copy work is roughly $\frac{bH^2}{2}$, or $O(bH^2)$ in the usual notation. The history retained at the end is only $bH$ — linear. But the work done copying it along the way is quadratic. For $H = 20$, that is $\frac{H(H-1)}{2} = \frac{20 \times 19}{2} = 190$ event-copies to retain 20 events. The loop does almost ten times more copying than storing.

![Cumulative copies against retained events](../../docs/diagrams/textbook/06-copy-cost.svg)
**Figure 6.7.** Analytical quadratic cumulative copies versus linear retained events. Assumes fixed event size and one append per step; it is not measured memory peak or API cost.

The same quadratic growth appears in a second place, and it is more expensive. When the policy is a real model, the runtime typically resends the full history with every decision. The model's input grows with every step, so the total input tokens across a run also grow quadratically in the number of steps. Copying is cheap; model input is not. A long loop with full history is a loop that pays more and more for each decision it makes.

The fix is not to stop remembering. It is to remember selectively. That is the subject of Lesson 08, context engineering: choose the evidence each decision actually needs, instead of resending everything. And the retained state itself must live somewhere durable, which is Lesson 13, harness engineering. The loop in this chapter copies everything because it is a teaching loop, and copying everything is the simplest correct behavior.

Production replaces it with a memory policy — what to keep, what to summarize, what to discard — and that policy is a design decision with its own trade-offs, not an afterthought.

Notice the pattern across Sections 8 and 9. Both are the same kind of argument: a small per-step cost, repeated across a horizon, becomes a structural problem. The response is also the same in both cases: do not just try harder. Change the structure — shorter horizons, verification, selective memory, durable state. That is what agent engineering is.

<a name="chapter-section-10"></a>

## 10. Workflow, agent, harness

Three words from Section 2 deserve a fuller treatment now that you have seen the loop working, because choosing between them is the first architectural decision in any agent project, and it is easy to get wrong.

A **workflow** specifies its major paths in code. If the order shipped, send the tracking link. If it has not shipped, offer cancellation. The programmer writes the branches. Workflows are predictable, testable, and cheap. Their weakness is the one from Section 1: when the branching grows beyond what anyone can enumerate, the code becomes a maze of conditions that nobody can maintain.

An **agent** gives the next-step decision to a policy. The code owns the state, the permissions, and the stopping; the policy owns the choice. Agents handle branching that nobody enumerated, because the branching is decided at run time. Their weakness is everything in Sections 5 through 9: a policy can propose nonsense, loop forever, fail silently, and compound errors across a long horizon. Every agent needs the runtime discipline this chapter builds.

A **harness** is everything around the loop: durable state, recovery from crashes, budgets, evaluation, logging. It is the difference between a loop that works on your laptop and a loop you can deploy. The harness is not glamorous, and it is where most of the real engineering goes.

These three compose. A workflow can call an agent for one step. An agent can run inside a harness. A harness can host many workflows. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Start with the simplest verifiable workflow. Add dynamic choice only when task feedback requires it. Add a second agent only when one agent demonstrably cannot do the job.

The common failure is the reverse: reaching for multiple agents to solve a problem that one workflow handles cleanly. Each additional agent adds cost, latency, and failure surfaces. A simple lookup does not need a committee. If you find yourself designing a multi-agent system for a task you could describe in a paragraph, stop and write the workflow first.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real money.

> **Misunderstanding 1 — "The model runs the agent."** No. The runtime runs the agent. The model proposes one action at a time, and the runtime decides whether to execute it, records the result, and enforces the budget. If the runtime disappeared, there would be no agent — only a model generating text about actions it never takes.

> **Misunderstanding 2 — "More steps means a smarter agent."** No. More steps means more chances to fail, and Section 8 showed how fast those chances compound. A smarter agent is usually one that finishes in fewer steps, because it verified early, chose well, and stopped as soon as the task was done.

> **Misunderstanding 3 — "A final answer means the task succeeded."** No. A final answer is a piece of text. The task succeeded only if the environment is in the state the task required, which must be checked independently. Text about actions is not actions.

> **Misunderstanding 4 — "A repeated action means a stuck loop."** No. Polling repeats an action legitimately, and Section 6 showed a detector that stops it two calls too early. Look at the observations, not just the action names. A loop is stuck when nothing changes, not when something repeats.

> **Misunderstanding 5 — "The loop is the agent."** No. The loop is the engine. The agent is the loop plus the harness: the state that survives a crash, the budgets that bound the cost, the recovery that handles an unknown effect, and the evaluation that tells you whether any of it works. A loop without a harness is a demo. A loop with one is a system.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of tracing a loop by hand before trusting it.

### Q1 · Beginner: count decisions

**Question.** A five-decision budget permits three tool decisions followed by a final answer on decision four. Count model calls, tool calls, and remaining decisions.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** A decision is one call to the policy. There are four of them: three that propose tools and one that returns the final answer. A tool call happens only on the first three decisions, because the final answer performs no tool call. So there are four model calls and three tool calls. The budget allowed five decisions, four were used, and one remains.

**Answer.** Four model calls, three tool calls, one remaining decision.

**What this teaches.** Decisions and tool calls are different counts, and confusing them is the most common arithmetic mistake in this chapter. If the budget were three decisions instead of five, the loop would perform the first three tool actions and then raise "step budget exhausted" — the final answer would never get its turn. That is why the budget must be larger than the number of tool calls you expect, not equal to it.

</details>

### Q2 · Calculation: reliability

**Question.** Under independent per-step correctness of $0.9$, what is the probability that four steps are all correct? Why not apply it directly to production?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Four independent steps, each correct with probability $0.9$. Multiply: $0.9 \times 0.9 \times 0.9 \times 0.9 = 0.6561$, or about 65.6%. Even with four steps, a per-step reliability of 90% leaves a one-in-three chance that something goes wrong somewhere.

**Answer.** $0.9^4 = 0.6561$, about 65.6%.

**What this teaches.** Do not apply the formula directly to production, for the reasons in Section 8: real steps share models and context, so their errors are correlated rather than independent; some errors are recoverable; and not every step is necessary. The product is a teaching model. Its job is to motivate verification and shorter horizons, not to predict a real system's success rate.

</details>

### Q3 · Coding: implement and test failure exits

**Question.** Add tests for a malformed action, an exhausted budget, and no tool call after a final answer.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The trick to testing "this must not happen" is a test double that fails loudly if it is ever called. Define a tool that raises `AssertionError("tool must not run")` on any invocation. If the loop calls it, the test fails with a clear message. If the loop never calls it, the test passes — and the silence is the evidence.

```python
def never_call(*args):
    raise AssertionError("tool must not run")

assert run(lambda h: {"final": "done"}, never_call, 1) == ("done", [])
for policy in (lambda h: None, lambda h: {"tool": "lookup"}):
    try:
        run(policy, never_call, 2)
    except RuntimeError as exc:
        assert "invalid action" in str(exc)
    else:
        raise AssertionError("expected invalid action")
try:
    run(lambda h: {"tool": "poll", "args": {}}, lambda n, a: "pending", 2)
except RuntimeError as exc:
    assert "step budget exhausted" in str(exc)
else:
    raise AssertionError("expected budget error")
```

Trace the first assertion: the policy returns a final answer on the first decision, the loop returns `("done", [])`, and the tool is never called. The empty events list is itself a check — it proves no tool call happened.

The second block tests two malformed policies. One returns `None`, which is not a dictionary. The other returns `{"tool": "lookup"}` — a dictionary, but missing the `args` key, so its key set is not exactly `{"tool", "args"}`. Both must raise `RuntimeError` containing "invalid action", and in both cases the tool must never run.

The last block tests the budget. The policy always proposes a valid tool call, and the tool always returns normally. Nothing is malformed. The loop must still stop after two decisions — because the budget is two — and raise "step budget exhausted". This test matters because it proves the budget works even when everything else is fine. A loop that only stops on errors is not bounded; it is lucky.

**What this teaches.** Negative tests are as important as positive ones, and the test double that raises on invocation is the standard technique for proving that something did not happen. Notice the `else` clause on each `try`: without it, a test that never raises would pass silently. The `else` turns "nothing happened" into a failure, which is exactly what a negative test must do.

</details>

### Q4 · Intermediate: polling and budgets

**Question.** Avoid falsely rejecting legitimate polling while limiting elapsed time, tokens, cost, and tool invocations.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference design.** Start from the runnable minimal answer in [research.py](research.py): the progress detector. `pending`, `pending`, `ready` must not stop on the second call, while an indefinitely pending job stops at the third unchanged pair. That much the chapter already proves.

A production design adds a ledger around the loop. Before each call, check and reserve: remaining decisions, remaining tool calls, a token ceiling, a cost reservation, and a monotonic deadline — one clock that no part of the system can rewind. After each call, settle the actual usage against the reservation. Waiting consumes deadline too, so a slow poll is not free.

A timeout after a write enters the unknown-effect state from Section 7: do not retry blindly. Query a stable operation receipt, reconcile, and only then decide. Propagate cancellation from the caller, so that stopping the task stops the polling rather than leaving it running in the background.

Tune the progress threshold on frozen fixtures — fast success, slow success, permanently pending, recovery — and measure false stops as well as call counts. A detector tuned only to save calls will be tuned to kill slow jobs. Report both numbers, and let the task owner decide the trade-off.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that the new loop improves on the old one?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze a task suite that covers immediate success, multi-step work, malformed proposals, slow polling, permanently pending jobs, and tool exceptions. For each task, record the expected environment state, the allowed tools, and the budgets. Run the hard-budget-only loop and the progress-aware loop against the same models, the same tools, and the same budgets. Report state success — whether the environment actually reached the required state — the false-stop rate, mean tool calls, deadline behavior, and unauthorized effects.

For stochastic models, use paired tasks and record model versions and seeds, so that the comparison measures the loop rather than the luck of a particular sample. Prefer a simple workflow when it is sufficient. Enable bounded dynamic decisions when the task requires them. Pause for reconciliation after uncertain effects.

**Limits.** Fake environments establish mechanism behavior, not live-model quality. A detector that is perfect on deterministic fixtures can still fail on a real service with variable latency and ambiguous errors. Production requires concurrency, recovery, and online evaluation against service-level objectives — none of which a frozen suite can provide. State these limits in the report, alongside the results.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

The model proposes and the runtime disposes: the loop asks what to do, checks the proposal, executes it if permitted, records the observation, and stops by rule rather than by feeling. State is task, history, budget, and status, and every decision reads it and updates it. Failure has exits — malformed actions, exhausted budgets, and unknown effects — and each exit must be honest about what happened.

A repeated action is not evidence of a stuck loop; only unchanged observations are, and even then the detector is a heuristic that can falsely stop a slow job. Long horizons compound error exponentially and copy costs quadratically, which is why the engineering answer is structural: shorter horizons, verification, selective memory, durable state.

And the loop is the engine, not the agent — the harness around it is what makes it deployable.

**Self-check.** Can you explain the inputs, the state, the outputs, and the termination conditions without naming a framework? Can you explain why the progress detector falsely stops a three-pending-then-ready job, and what you would change? Can you write a new assertion, add it to the tests, and show it failing on an incorrect implementation?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 06-agent-loop --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into bounded state transitions and a layered research experiment. Lesson 07 turns the loop into workflows and planning — the point where the loop stops being the whole story and becomes one component among several.
