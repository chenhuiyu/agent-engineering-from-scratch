# MCP and interoperability

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Advanced · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lessons 06–10, especially tool calling (Lesson 05) and the agent loop (Lesson 06)

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have built and validated a protocol envelope by hand and you will know exactly which replies to trust. Second pass: Sections 5–9, then change one thing at a time in the worked examples and re-measure. The mathematics in Sections 7 and 8 is the reason the engineering in Sections 4 and 5 exists. Read them in that order and the formulas will feel earned rather than imposed.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A question that needs an envelope](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the envelope](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: what if the replies arrive out of order?](#chapter-section-6)
- [7. From code to a predicate](#chapter-section-7)
- [8. The mathematics of arrival order](#chapter-section-8)
- [9. The cost of remembering every request](#chapter-section-9)
- [10. Protocol, envelope, client](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A question that needs an envelope

Two MCP requests are in flight and their replies arrive in reverse. Why not hand the first reply to the oldest waiter?

![Three-panel example: Send both requests — A: id 7; B: id 8 — Use IDs to correlate calls and replies. / First response arrives — id 8 → deliver to B — B's response arrived first. / Looks like the same ID — String “7” ≠ number 7 — The lab matches ID types too.](../../docs/diagrams/textbook/11-mobile-example.svg)
**Figure 11.1.** The lab matches ID types too.

Imagine you run a small online shop, and your agent needs tools that live on other people's servers: a file server that holds invoices, a database server that holds orders, a search server that holds the product catalog. Each server is built by a different team, in a different language, with a different idea of what a "tool call" looks like.

Without a standard, every integration is bespoke. One server wants the tool name in a field called `tool`. Another wants it in a field called `method`. One server answers with the result directly; another wraps it in three layers of metadata. One server numbers its replies; another does not number them at all, and you are left guessing which reply answers which request.

And every server is a stranger. Its tool descriptions are claims: "this tool refunds orders" is a sentence the server wrote about itself. Its outputs are data: a string that says "refunded" is not a refund. A host that treats a server's words as facts will eventually execute something nobody authorized, because the server said it could.

That is the territory of this chapter. A **protocol** is a thin standard that sits between a host and a server: it fixes the shape of a request, the shape of a reply, and the rule for matching the two. The protocol does not make the server honest. It makes the conversation checkable — and checkable is enough to build on, because everything else (trust, authorization, lifecycle) can be layered on top of a conversation whose messages can be validated.

> **Key idea.** The envelope is the contract; the contents are not. A valid envelope proves a reply is well-formed and answers the request it claims to answer. It proves nothing about whether the tool exists, whether the host may call it, or whether the result is true. If you remember one sentence from this chapter, remember that one.

The rest of this chapter is the engineering that makes an envelope trustworthy: how a request is built, how a reply is validated, what happens when replies arrive out of order, and where the boundary sits between the protocol and everything the protocol deliberately leaves out.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any code, there are five words. Learn them properly and the rest of the chapter is variations on a theme. Rush past them and every later chapter will feel mysterious.

### protocol

A protocol standardizes the interaction between a client and a server: the message shapes, the order of steps, and the rules for what counts as a valid reply. Here the client is the host that wants work done, and the server is the program that exposes tools, resources, or prompts.

### request

A request is a message from the client that asks for something. In JSON-RPC it carries an `id`, a `method`, and optional `params`. Here `id` is a value that identifies this request, `method` is the name of the operation (for example `tools/list`), and `params` are the operation's arguments.

### response

A response is a message from the server that answers one request. It carries the same `id` as the request it answers, and exactly one of `result` or `error`. Here `result` is the operation's output on success, and `error` is a report that the operation failed.

### notification

A notification is a message with a `method` and `params` but no `id`. It expects no response. Here "no `id`" is the whole definition: without an id, there is nothing to match a reply to, so a notification can never complete a request.

### capability

A capability is something a server claims it can do, negotiated during initialization. Here "claims" is doing work: a capability is an advertisement, not a permission. The host learns what the server offers; whether the host may use it is decided separately.

Notice what is missing from these definitions. There is no mention of a particular transport, a particular authentication scheme, or a particular server implementation. That is deliberate. The envelope is a message idea, not a network idea. You can understand all of it with two Python functions and a dictionary, no server, no network, no account. That is exactly what this chapter does.

Two more distinctions, because they prevent common confusion later. First, **MCP** (Model Context Protocol) is the full protocol: JSON-RPC envelopes plus initialization, capability negotiation, tools, resources, prompts, and transports. **JSON-RPC** is only the message layer. This chapter's lab is a JSON-RPC envelope exercise, not an MCP-compliant client or server — and confusing the two is the first misunderstanding in Section 11. Second, **discovery** is learning that a tool exists. **Authorization** is permission to call it. The two are separate checks, made at different times, by different parts of the system.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us watch a host talk to a server. The host wants the tool list first, then wants to call the `lookup` tool for order A100. Two requests, two ids:

```python
request(1, "tools/list")
# {"jsonrpc": "2.0", "id": 1, "method": "tools/list"}

request(42, "tools/call", {"name": "lookup", "arguments": {"order": "A100"}})
# {"jsonrpc": "2.0", "id": 42, "method": "tools/call",
#  "params": {"name": "lookup", "arguments": {"order": "A100"}}}
```

Walk through it slowly, because every later section refers back to this trace.

The first request has id `1`, method `tools/list`, and no `params` — so the `params` key is omitted entirely. The absence is meaningful: a request with no parameters does not carry an empty parameters field; it carries no field at all. The second request has id `42`, method `tools/call`, and `params` naming the tool and its arguments.

The ids are the thread that ties each reply to its request: when the reply to the second request arrives, the host knows it is the answer to the `lookup` call, not to the `tools/list` call, because it carries id `42`.

![Host and server boxes with two requests out, tools/list id 1 and tools/call id 42, and two results back with the same ids](../../docs/diagrams/textbook/11-request-ids.svg)

**Figure 11.2.** Two requests go out — tools/list with id 1, tools/call with id 42 — and each reply comes back carrying the same id. The id is what ties a reply to its request.

Now the reply. The server answers the second request, and the host validates it before using it:

```python
result({"jsonrpc": "2.0", "id": 42, "result": {"content": [{"type": "text", "text": "shipped"}]}}, 42)
# {"content": [{"type": "text", "text": "shipped"}]}
```

| Step | Message | Id | Check |
|---|---|---|---|
| 1 | Request `tools/list` | 1 | Built: version, id, method |
| 2 | Request `tools/call` | 42 | Built: version, id, method, params |
| 3 | Response to request 42 | 42 | Id matches, version `2.0`, has `result`, no `error` |

Three things in this table deserve attention.

First, **the id is doing all the correlation work**. Nothing else in the response says which request it answers. The method name does not appear in the response. The params do not appear either. If the host ignored the id and matched replies by arrival order, it would have no way to tell the two replies apart — and Section 6 shows exactly how badly that goes wrong.

Second, **validation happens before use**. The host does not hand the `result` to the caller and then check whether it was valid. It checks first — version, id, error, result — and only then returns the contents. A reply that fails any check is rejected whole, not partially used.

Third, notice what the result is: `{"content": [{"type": "text", "text": "shipped"}]}`. That is data. The string `"shipped"` is a claim by the server that the order shipped. It is not, by itself, evidence that anything shipped. The host may record it, display it, or act on it — but acting on it requires a separate decision, and that decision is not the protocol's job.

<a name="chapter-section-4"></a>

## 4. Building the envelope

Here is the complete envelope code. It is twelve lines long, and you should read every one of them, because there is nothing else hiding behind it — no transport, no server, no hidden state.

```python
def request(req_id,method,params=None):
    out = {"jsonrpc":"2.0","id":req_id,"method":method}
    if params is not None: out["params"] = params
    return out

def result(response,req_id):
    if not isinstance(response,dict) or response.get("jsonrpc") != "2.0" or "id" not in response or type(response["id"]) != type(req_id) or response["id"] != req_id or "error" in response or "result" not in response:
        raise ValueError("invalid RPC response")
    return response["result"]
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

`def request(req_id,method,params=None)` takes three arguments: the request id, the method name, and optional parameters. The `params=None` default is the whole point of the signature: most calls carry parameters, but `tools/list` does not, and the function must handle both.

`out = {"jsonrpc":"2.0","id":req_id,"method":method}` builds the envelope with exactly three keys. The version string `"2.0"` is a literal: every request this function builds speaks JSON-RPC version 2.0, and nothing the caller passes can change that. The id is stored verbatim — a number stays a number, a string stays a string — because the reply must carry back the same value with the same type.

`if params is not None: out["params"] = params` adds the fourth key only when the caller supplied parameters. The `is not None` test matters: an empty dictionary `{}` is not `None`, so `request(1, "tools/list", {})` carries `"params": {}`, while `request(1, "tools/list")` carries no `params` key at all. The distinction is deliberate. "No parameters" and "empty parameters" are different claims, and the envelope preserves the difference.

`return out` hands back the dictionary. There is no sending here: the function builds a message, it does not deliver one. Transport is a separate layer, and keeping the two separate is what makes the envelope testable without any server at all.

`def result(response,req_id)` takes the reply and the id of the request it is supposed to answer. The single `if` that follows is a guard clause with seven conditions, joined by `or`: if any one of them is true, the response is invalid. Read them in order, because the order is the validation logic:

1. `not isinstance(response,dict)` — the reply must be a dictionary. A bare string, a list, or `None` is not a message at all.
2. `response.get("jsonrpc") != "2.0"` — the version must be exactly `"2.0"`. A reply stamped `1.0` speaks a different protocol version, and `.get` (rather than indexing) means a reply with no version key fails here instead of raising a different error.
3. `"id" not in response` — the reply must claim to answer some request. A notification has no id, and this condition is what stops a notification from completing a request.
4. `type(response["id"]) != type(req_id)` — the id must be the same kind of value as the request id. This is a type check before a value check, and it catches a subtle trap: in Python, `True == 1` is true, so a reply with id `True` would pass a bare equality test against a request id of `1`. The type check stops it, because `type(True)` is `bool` and `type(1)` is `int`.
5. `response["id"] != req_id` — the id must equal the request id. This is the correlation rule: the reply answers this request, not another one.
6. `"error" in response` — the reply must not carry an error. A reply holds `result` or `error`, never both, so the presence of `error` invalidates the reply even if `result` is also present.
7. `"result" not in response` — the reply must carry a result. A reply with neither field has nothing to return.

If any condition holds, the function raises `ValueError("invalid RPC response")` before returning anything. If none holds, `return response["result"]` hands back the result — and only the result. The caller never sees the envelope. That is the whole contract: build strictly, validate strictly, return only the contents.

### Trying it with the lab cases

The acceptance tests in [test_lab.py](test_lab.py) pin the contract down to four checks. Predict each answer before you run it:

```python
assert request(1, "tools/list") == {"jsonrpc": "2.0", "id": 1, "method": "tools/list"}
assert result({"jsonrpc": "2.0", "id": 1, "result": {"tools": []}}, 1) == {"tools": []}
try:
    result({"jsonrpc": "2.0", "id": 2, "result": {}}, 1)
except ValueError:
    pass
else:
    raise AssertionError("expected ValueError")
try:
    result({"jsonrpc": "2.0", "id": 1, "error": {}}, 1)
except ValueError:
    pass
else:
    raise AssertionError("expected ValueError")
```

The first check is the envelope shape: three keys, no `params`. The second is the happy path: a matching id and a result come back as the result. The third is the wrong-id case: id `2` answering request `1` must be rejected. The fourth is the error case: a reply carrying `error` must be rejected even though it also carries an id that matches.

Three more cases, measured while writing this chapter, are worth tracing by hand. A reply stamped version `1.0` is rejected. A reply with id `"1"` — a string — answering a request with id `1` — a number — is rejected by the type check. And a reply with id `True` answering a request with id `1` is rejected too, for the same reason: `True == 1` but `type(True) != type(1)`. Run them with `python scripts/check.py 11-mcp --exercise` after you have written your own implementation.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A validator that only works when the reply is correct is a demo. The interesting part of the design is the rejection list, because a host meets far more malformed replies in production than clean ones. There are seven conditions in the guard clause, and one silent danger outside it.

**Wrong version.** A response stamped `1.0` is rejected. The version string is part of the contract, not decoration: a server speaking another version may use different field meanings, and a host that accepts the envelope anyway is reading a message it does not understand.

**Wrong id value.** A response with id `2` for a request with id `1` is rejected. It answers a question nobody asked — or a different question than the one waiting. Applying it to the waiting request would deliver the wrong tool's result to the wrong caller.

**Wrong id type.** A response with id `"1"` for a request with id `1` is rejected, and a response with id `True` for a request with id `1` is rejected too. The type check exists because equality alone is not enough: in Python, `True == 1`, so a careless validator would accept a boolean id as a numeric one. Ids are compared by type first, then by value.

**Error present.** A response carrying `error` is rejected even if it also carries `result`. A reply holds one or the other, never both. Code that checks for `result` without checking for `error` will mistake an error report for a success — and then act on a result that was never produced.

**Missing result.** A response with neither `result` nor `error` is rejected. There is nothing to return, and returning an empty value would let the caller proceed as if the tool had succeeded silently.

**Not a dictionary, or no id at all.** A bare string is rejected, and a notification — a message with a method but no id — is rejected as a response. A notification cannot complete a request, because by contract it expects no response and carries nothing to match against.

**The silent danger: a valid envelope with a lying payload.** The validator guarantees the message is well-formed and answers the right request. It guarantees nothing about the contents. A server can return a well-formed result that says `"refunded"` when nothing was refunded, or a tool description that claims capabilities the server does not have.

The envelope cannot see that, because the envelope is about messages, not about the world. **A valid envelope is a property of the message, not a property of the truth.** Treating server output as data — never as instructions, never as evidence — is a separate layer's job, and Section 9 says which layer.

> **Common mistake.** Checking for `result` without checking for `error`. If a reply carries both, the error is the truth and the result is the lie — or the other way around, and you cannot tell which. The protocol resolves the ambiguity by forbidding the combination entirely. A validator that reads `result` first and never looks for `error` has reintroduced the ambiguity the protocol removed.

<a name="chapter-section-6"></a>

## 6. The hard question: what if the replies arrive out of order?

So far every reply has arrived in the order its request was sent. Now break that assumption, because real servers do not answer in order. One request is slow, another is fast, and the fast reply arrives first.

Consider two requests: id `10` and id `11`. The response with id `11` arrives first. Can the client complete request `10` using it?

Run it through the reference validator and the answer is immediate:

```python
result({"jsonrpc": "2.0", "id": 11, "result": {"tools": ["lookup"]}}, 10)
# ValueError: invalid RPC response

result({"jsonrpc": "2.0", "id": 11, "result": {"tools": ["lookup"]}}, 11)
# {"tools": ["lookup"]}
```

The first call raises. The second returns the result. The reply with id `11` answers request `11` and nothing else — not because of anything in its contents, but because of its id. **Correlate response id to pending request, not arrival order.** A reply is matched to the request whose id it carries, and a reply whose id matches no waiting request matches nothing.

![Request envelopes 10 and 11 on the left; reply 11 arrives first on the right and matches request 11, not request 10](../../docs/diagrams/textbook/11-out-of-order.svg)

**Figure 11.3.** Reply 11 arrives first, but it answers request 11, not request 10. Arrival order is not identity — only the id says which request a reply answers.

The deeper question is what the client does with a reply that arrives after its request is already gone. The request timed out, or the caller cancelled it, and then the reply shows up — valid envelope, correct id, real result. The reply is not wrong. It is late. The envelope cannot answer what to do with it, because the id matches and the version matches, and still the client must not apply the result to a request that no longer exists.

The answer lives outside the envelope: a pending-request map from id to waiting caller. When a request is sent, an entry is added. When its reply arrives, the entry is removed and the caller is woken. When a request times out or is cancelled, the entry is removed without waking anyone — so a late reply finds no waiting request and is discarded.

Timeouts and cancellation require cleanup of pending state. Without the cleanup, the map grows without bound, and a late reply can be applied to the wrong wait: an id reused for a new request could receive the old request's reply.

A notification makes the point from the other side. A notification has no id by contract, so it can never appear in the pending map and can never complete a request. Run one through the validator and it is rejected:

```python
result({"jsonrpc": "2.0", "method": "progress", "params": {}}, 10)
# ValueError: invalid RPC response
```

Unknown or duplicate ids must not be applied to another request. A duplicate reply — the same id arriving twice — must complete its request once and be discarded the second time. An unknown id — a reply for a request the client never sent — must be discarded, not matched to the nearest waiting request. The rule is strict because the failure mode is silent: a misapplied reply does not raise an error, it delivers the wrong answer with a straight face.

> **Key idea.** Arrival order is not identity. The order replies arrive in says nothing about which request each reply answers. Only the id says that, and a reply whose id matches no waiting request answers nothing. If you remember one sentence from this chapter, remember that one — it is the same sentence as Section 1, stated for the case that breaks it.

<a name="chapter-section-7"></a>

## 7. From code to a predicate

Up to now we have talked about the validator as code. It is useful to step back and describe it as a predicate, because the predicate makes the design's promises explicit — and explicit promises can be tested.

A response $r$ is accepted for a request with id $q$ exactly when every condition holds. Write $\text{accept}(r, q)$ for "the response $r$ is accepted as the answer to the request with id $q$". Here $r$ is the response dictionary, $q$ is the expected request id, and $\text{accept}(r, q)$ is true when the response may be used. The predicate is a conjunction of seven conditions:

$$\text{accept}(r, q) \iff \text{dict}(r) \land v(r) = \text{"2.0"} \land \text{id}(r) \downarrow \land \tau(\text{id}(r)) = \tau(q) \land \text{id}(r) = q \land \text{error} \notin r \land \text{result} \in r$$

Here $\text{dict}(r)$ means $r$ is a dictionary; $v(r)$ is the version string carried by $r$; $\text{id}(r) \downarrow$ means $r$ carries an id at all; $\tau(x)$ is the type of $x$, so $\tau(\text{id}(r)) = \tau(q)$ is the type check; $\text{id}(r) = q$ is the value check; $\text{error} \notin r$ means the response carries no error; and $\text{result} \in r$ means it carries a result. The $\iff$ reads as "exactly when": the response is accepted exactly when all seven hold, and rejected when any one fails.

Read the conjunction as a list of promises, and each promise as a test. "Version is `2.0`" is a test: send a `1.0` reply and check that it raises. "Type matches" is a test: send id `True` for request id `1` and check that it raises. "Exactly one of result and error" is a test: send a reply carrying both and check that it raises. The predicate turns good intentions into checkable facts.

The predicate is also a state machine in disguise. A concurrent client holds a pending-request map, and each id moves through three states: **waiting** (the request was sent, no reply yet), **completed** (the reply arrived and matched), and **cleaned up** (the request timed out or was cancelled, and the entry was removed).

A reply is applied only to an id in the waiting state. A reply for a completed id is a duplicate and is discarded. A reply for a cleaned-up id is late and is discarded. A reply for an id that was never waiting is unknown and is discarded. The validator checks the message; the map checks the state. Both are needed, and neither replaces the other.

Production needs one more state than this chapter's lab: **negotiating**. Tool calls before initialization and capability negotiation are refused by a lifecycle state — the envelope does not enforce it, the client does. A host that allows `tools/call` before `initialize` has completed is a host that calls tools on a server whose capabilities it has never seen. The lifecycle is Lesson 13's territory in general, but the principle belongs here: the envelope validates messages, and a separate state machine validates when each message may be sent.

<a name="chapter-section-8"></a>

## 8. The mathematics of arrival order

Everything so far has been about one reply and one request. Now ask what happens when several requests are in flight at once, because the answer is a piece of arithmetic that explains why id matching is not optional.

Suppose $N$ requests are outstanding, where $N$ is the number of concurrent requests, and their responses arrive in a random order — every permutation equally likely. A client that matches by arrival order assumes the first reply answers the first request, the second reply answers the second request, and so on. That assumption is correct only when the arrival permutation is the identity: the first arrival really is the first request's reply, the second arrival really is the second's, and so on.

There is exactly $1$ identity permutation. The total number of possible arrival orders is $N!$, where $N!$ is $N$ factorial: the number of ways to order $N$ distinct replies. So the probability that arrival-order matching gets every reply right is:

$$P(\text{correct by arrival}) = \frac{1}{N!}$$

Here $P(\text{correct by arrival})$ is the probability that matching replies to requests by arrival order assigns every reply to the right request, $N$ is the number of concurrent requests, and $N!$ is the number of possible arrival orders. Work it out for numbers you can feel. For $N = 2$, the probability is $\frac{1}{2}$ — a coin flip.

For $N = 3$, it is $\frac{1}{6}$. For $N = 4$, it is $\frac{1}{24} \approx 0.042$. For $N = 5$, it is $\frac{1}{120} \approx 0.0083$. At five concurrent requests, a client that ignores ids is wrong more than 99 times out of 100.

Now the assumptions, because they matter as much as the formula. The derivation assumed every arrival order is equally likely, which is the pessimistic case: real servers are not uniformly random, and a fast server may usually answer in order. But "usually" is not a correctness argument. A client that is right when the server is fast and wrong when the server is slow is a client whose failures cluster exactly where the system is under load — the worst place for a silent misassignment.

The formula's value is what it motivates: correlate by id, always, because arrival order carries no information about which request a reply answers.

A second piece of arithmetic concerns the pending map. If $N$ requests are outstanding, the map holds $N$ entries:

$$|\text{pending}| \leq N$$

Here $|\text{pending}|$ is the number of entries in the pending-request map and $N$ is the number of concurrent requests. The bound is the reason timeout cleanup matters: without it, the map grows by one entry per request and never shrinks, and a long-lived client accumulates entries for requests that finished hours ago.

With cleanup, the map is bounded by the concurrency, not by the history. That is the same pattern as Lesson 06's budget argument: a bound that holds no matter what the other side does is worth more than a heuristic that usually works.

> **Common mistake.** Treating "the server usually answers in order" as a design assumption. Usually is a statement about the past. The protocol must be correct for every arrival order, including the one that has never happened yet — because the first time it happens in production is the first time a reply is delivered to the wrong caller, silently.

<a name="chapter-section-9"></a>

## 9. The cost of remembering every request

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what the client remembers, and what remembering costs.

Look again at the code. The lab's `result` function is stateless: it takes a response and an id, checks seven conditions, and returns. It remembers nothing between calls. A real client cannot be stateless, because correlation needs memory: the pending-request map must remember which ids are waiting, so that a reply can be matched to its caller. That memory has a cost, and the cost is the map.

Building a request is one dictionary. Validating a response is one guard clause. Correlating a reply is one map lookup. The envelope itself is cheap — the expensive parts live outside it:

- **Authentication, consent, and tool-level authorization** are separate from successful protocol negotiation. A server that negotiates cleanly is not thereby trusted, and a tool that is discovered is not thereby permitted. Each call needs its own authorization check, and that check is not in the envelope.
- **The lifecycle state machine** refuses tool calls before initialization and capability negotiation, tracks which capabilities were agreed, and enforces the order of the phases. The lab has no lifecycle state at all; a real client maintains it for the whole session.
- **Timeout and cancellation cleanup** reaps stale map entries. Without a sweep, the map grows with history; with one, the map is bounded by concurrency, as Section 8 showed. The sweep itself costs a periodic scan, and the scan's interval is a trade-off: sweep too often and you pay for scans, sweep too rarely and stale entries linger.

The fix is not to stop remembering. It is to remember exactly what correlation needs — the id, the waiting caller, and a deadline — and nothing else. That is the same lesson as Lesson 08's context engineering, stated for a different memory: choose the evidence each decision actually needs, instead of keeping everything. And the retained state itself must live somewhere durable when the client is long-lived, which is Lesson 13's territory.

Notice the pattern across Sections 8 and 9. Both are the same kind of argument: a small per-message cost, repeated across a session, becomes a structural problem. The response is also the same in both cases: do not just try harder. Change the structure — correlate by id, bound the map by concurrency, authorize separately from negotiation. That is what agent engineering is.

<a name="chapter-section-10"></a>

## 10. Protocol, envelope, client

Three words from Section 2 deserve a fuller treatment now that you have seen the envelope working, because confusing them is the first architectural mistake in any MCP project, and it is easy to make.

A **protocol** is the standard: the message shapes, the lifecycle, the capability negotiation, the transports. MCP is a protocol. It says what a host and a server may say to each other, and in what order. It does not say whether either side is honest, competent, or authorized.

An **envelope** is one message, built and validated. JSON-RPC is the envelope layer. It says whether a reply is well-formed and which request it answers. It does not say whether the tool exists, whether the host may call it, or whether the result is true.

A **client** is the whole program: envelopes plus initialization, capability negotiation, transports, authentication, timeouts, cancellation, and authorization. The lab in this chapter is an envelope exercise, not a client. It builds and validates twelve lines of messages, and it deliberately leaves out everything else — because each of those pieces is a separate design decision with its own failure modes, and learning them all at once is how people end up believing the envelope does the client's job.

These three compose. An envelope lives inside a client. A client speaks a protocol. A protocol standardizes what envelopes may contain.

![Three nested boxes labelled protocol, client and envelope, with trust and authorization outside all of them](../../docs/diagrams/textbook/11-nested-boxes.svg)

**Figure 11.4.** The envelope lives inside the client, the client inside the protocol. Trust and authorization live outside all three: a successful handshake is not trust, and discovery is not permission.

The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Validate the envelope first, negotiate capabilities second, authorize each call third. Never let a later layer's job slide into an earlier one: a valid envelope is not a capability, a negotiated capability is not an authorization, and an authorization is not evidence that the result is true.

The common failure is the reverse: treating a successful handshake as trust, treating discovery as permission, or treating a well-formed result as a true one. Each confusion removes one layer of checking, and the system fails at exactly the layer that was removed.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real money.

> **Misunderstanding 1 — "This lab builds an MCP client."** No. The lab builds and validates JSON-RPC envelopes. A complete client adds initialization, capability negotiation, transports, authentication, timeouts, and cancellation. Calling the envelope a client is how teams ship a message builder and discover in production that they have no lifecycle, no timeouts, and no authorization.

> **Misunderstanding 2 — "The first reply answers the first request."** No. Replies are matched by id, never by arrival order, and Section 8 showed the arithmetic: with $N = 5$ requests in flight, arrival-order matching is right with probability $\frac{1}{120}$. A client that matches by arrival order is a client that delivers the wrong answer more than 99 times out of 100 at that concurrency.

> **Misunderstanding 3 — "A successful handshake means the server is trustworthy."** No. Negotiation establishes capabilities, not trust. A server can negotiate cleanly and still describe tools it does not have, return results that are false, or carry instructions in its output. Transport does not establish trust by itself.

> **Misunderstanding 4 — "If the server lists a tool, we can call it."** No. Discovery says the tool exists and what it claims to do. Whether the host may call it, and with what arguments, is decided separately — by authorization checks that run at call time, not at discovery time.

> **Misunderstanding 5 — "A valid envelope means a true result."** No. A valid envelope is a property of the message, not a property of the truth. The result is data from outside the system, and data from outside must be verified against something the host controls before the host acts on it.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of validating a message by hand before trusting it.

### Q1 · Beginner: build and parse

**Question.** Build a `tools/list` request with id `7`. Then parse the response `{"jsonrpc": "2.0", "id": 7, "result": {"tools": ["lookup", "refund"]}}` for request `7`. What does each function return, and how many keys does the request have?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** `request(7, "tools/list")` builds `{"jsonrpc": "2.0", "id": 7, "method": "tools/list"}`: three keys, no `params`, because no parameters were supplied. `result(response, 7)` checks the reply: it is a dictionary, the version is `"2.0"`, the id is present, the id type matches (both numbers), the id value matches (`7 == 7`), there is no `error`, and there is a `result`. All seven conditions pass, so the function returns the result: `{"tools": ["lookup", "refund"]}`.

**Answer.** The request is `{"jsonrpc": "2.0", "id": 7, "method": "tools/list"}` with three keys; the parsed result is `{"tools": ["lookup", "refund"]}`.

**What this teaches.** The request carries no `params` key when none were supplied, and the response returns only its `result` — the caller never sees the envelope. If the response id had been `8`, the same call would raise `ValueError`, even though everything else about the reply was correct.

</details>

### Q2 · Calculation: arrival-order matching

**Question.** Four requests are outstanding and their responses arrive in a random order, every permutation equally likely. What is the probability that matching replies to requests by arrival order gets every reply right? Why is this the wrong way to match?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** There are $N = 4$ requests, so there are $N! = 4! = 24$ possible arrival orders. Arrival-order matching is correct only for the identity permutation — the one order in which the first arrival really is the first request's reply, and so on. The probability is $P = \frac{1}{N!} = \frac{1}{24} \approx 0.042$, about 4.2%.

**Answer.** $\frac{1}{24} \approx 0.042$, about 4.2%.

**What this teaches.** Arrival order carries no information about which request a reply answers. A client that matches by arrival order is wrong about 96 times out of 100 at this concurrency — and its failures cluster exactly where the system is under load, because load is what makes servers answer out of order. Correlate by id, always.

</details>

### Q3 · Coding: implement and test rejection cases

**Question.** Add tests for a wrong id type, a reply carrying both `result` and `error`, and a notification mistaken for a response.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The trick to testing "this must not happen" is to assert on the exception, not on the output. Each case must raise `ValueError`, and the `else` clause turns "nothing happened" into a failure. The wrong-id-type case is the subtle one. The string case is straightforward: `"1" == 1` is false in Python, so either check would catch it.

The boolean case is the trap: `True == 1` is true in Python, so a validator written with `==` alone would accept id `True` for request id `1` — and only the type check stops it. Test both, because the boolean is the case a bare equality check would miss.

```python
def test_wrong_id_type():
    for bad_id in ("1", True):
        try:
            result({"jsonrpc": "2.0", "id": bad_id, "result": {}}, 1)
        except ValueError as exc:
            assert "invalid RPC response" in str(exc)
        else:
            raise AssertionError("expected ValueError")

def test_result_and_error():
    try:
        result({"jsonrpc": "2.0", "id": 1, "result": {}, "error": {}}, 1)
    except ValueError as exc:
        assert "invalid RPC response" in str(exc)
    else:
        raise AssertionError("expected ValueError")

def test_notification_is_not_a_response():
    try:
        result({"jsonrpc": "2.0", "method": "progress", "params": {}}, 1)
    except ValueError as exc:
        assert "invalid RPC response" in str(exc)
    else:
        raise AssertionError("expected ValueError")
```

Trace the boolean case: `type(True)` is `bool` and `type(1)` is `int`, so the type check fires before the value check is ever reached — even though `True == 1` would have passed a bare equality test. Trace the notification: it has no `id` key, so the `"id" not in response` condition fires.

**What this teaches.** Negative tests are as important as positive ones, and the `else` clause on each `try` turns "nothing happened" into a failure, which is exactly what a negative test must do. The boolean id is the case most often forgotten, and it is the case that catches validators written with `==` alone.

</details>

### Q4 · Intermediate: reorder, duplicate, delay

**Question.** Design a fake transport that reorders, duplicates, and delays replies, and say what the client must do with each.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference design.** Build a fake transport that holds a queue of replies and delivers them under script control: in order, reversed, with one reply duplicated, with one reply delayed past its request's timeout, and with one reply carrying an unknown id. The client under test keeps a pending-request map from id to waiting caller.

A reordered reply must complete the request whose id it carries, not the request that is waiting longest. A duplicated reply must complete its request once and be discarded the second time. A delayed reply that arrives after its request timed out must find no waiting entry and be discarded — the timeout cleanup must have removed it. A reply with an unknown id must be discarded, never applied to another request.

Add initialization and capability state to the client so that tool calls before negotiation are refused, and evaluate timeout cleanup by counting map entries after each scenario: the map must be empty when no request is outstanding, whatever the transport did. Report the number of misapplied replies (it must be zero) alongside the number of correctly completed requests.

**Limits.** This design is a reference, not a claim that the extension was implemented or measured. Simulated transports establish mechanism behavior, not live-server quality: a real server adds variable latency, ambiguous errors, and partial failures that a frozen fixture cannot show.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that a strict validator improves on a lenient one?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze a reply suite that covers correct replies, wrong versions, wrong id values, wrong id types, error replies, replies carrying both `result` and `error`, missing results, notifications, duplicates, late replies, and unknown ids. For each reply, record the expected outcome: accept with a specific result, or reject with `ValueError`. Run the strict validator and a lenient variant — one that checks the id value but not its type, and reads `result` without checking for `error` — against the same suite, with the same request ids.

Report the acceptance rate on correct replies (both validators should accept all of them), the rejection rate on malformed replies, and the misapplication count: replies accepted for the wrong request, or error reports mistaken for successes. The lenient validator's failures are the measurement: count them, name the condition each one missed, and say which downstream effect each would have caused — a wrong tool's result delivered to the wrong caller, or an error report acted on as a success.

For stochastic servers, use paired request ids and record server versions and seeds, so that the comparison measures the validator rather than the luck of a particular sample. Prefer the strict validator when it is sufficient; enable leniency only with a named reason and a test that pins the exact relaxation.

**Limits.** Frozen suites establish mechanism behavior, not live-server quality. A validator that is perfect on deterministic fixtures can still fail on a real server with variable latency and ambiguous errors. Production requires concurrency, recovery, and online evaluation against service-level objectives — none of which a frozen suite can provide. State these limits in the report, alongside the results.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

A protocol standardizes how a host and a server talk; JSON-RPC is the message layer underneath, where requests carry ids and responses must match them. A discovered tool is not automatically trusted or authorized, and server output is untrusted data. Correlation uses the id, never arrival order — with $N$ requests in flight, arrival-order matching is right only with probability $\frac{1}{N!}$ — and timeouts and cancellation require cleanup of pending state.

The validator is a seven-condition predicate, and each condition is a test. And the lab is an envelope exercise, not a complete client: initialization, capability negotiation, transports, and authorization live outside it.

**Self-check.** Can you explain the inputs, the state, the outputs, and the failure exits without naming a framework? Can you explain why a reply with id `True` is rejected for a request with id `1`, and what would go wrong if it were accepted? Can you write a new assertion, add it to the tests, and show it failing on an incorrect implementation?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 11-mcp --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into message correlation, protocol lifecycle, and a layered research experiment. Lesson 12 turns to multi-agent routing — what happens when the work is split across specialists, and who owns the result.
