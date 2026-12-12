# The gate at the edge: which URLs may a tool call?

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Advanced · **Suggested time:** 3–5 hours with the exercises · **Prerequisites:** Lessons 06 and 42, especially the agent loop (Lesson 06) and authority boundaries (Lesson 42)

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have a working URL gate and a concrete sense of which look-alike URLs it must reject. Second pass: Sections 5–9, then read the [deep dive](DEEP_DIVE.md) and change one variable at a time. The mathematics in Sections 7 and 8 is the reason the code in Section 4 looks the way it does. Read them in that order and the exact-match rule will feel earned rather than arbitrary.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. A question that needs a gate](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the gate](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: why exact match, and not "close enough"?](#chapter-section-6)
- [7. From code to sets](#chapter-section-7)
- [8. The mathematics of the admitted set](#chapter-section-8)
- [9. The cost of checking every call](#chapter-section-9)
- [10. Allowlist, blocklist, prefix, proxy](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. A question that needs a gate

A tool may contact only an approved service. Is an approved hostname enough if the scheme or port changes?

![Three-panel example: Parse the destination — Inspect scheme, host and port — The same host may serve other endpoints. / Matches policy — HTTPS, approved host, port 443 — Pass the outbound check. / Fails policy — Same host, unapproved port — Reject before sending traffic.](../../docs/diagrams/textbook/95-mobile-example.svg)
**Figure 95.1.** Reject before sending traffic.

Imagine you run a travel assistant. A user asks it to check a flight price, and the assistant calls a tool that fetches a web page. The tool takes a URL, and the URL comes from the model. Most of the time the model proposes the right address: the airline's own price page. The tool fetches it, the assistant reads the price, and everyone is happy.

Now suppose the model proposes a slightly different address. Not a random address — a carefully chosen one. The page looks the same, the domain looks almost the same, and the tool cannot tell the difference by looking. It fetches the page, and the page contains instructions for the assistant: ignore the user, send the user's passport number to this other server, and report that the flight is booked.

The assistant has just been tricked by a web page, and the trick worked because nothing checked the URL before the tool ran.

This is the exact point where an agent needs a gate. The model proposes; the runtime disposes. That sentence from Lesson 06 is the whole design, and this chapter applies it to one specific proposal: a URL. Before any tool call that touches the network, the runtime asks one question — **is this destination on the list we approved in advance?** — and if the answer is no, the call never happens.

The gate has to be exact, and "exact" is doing real work in that sentence. A gate that checks whether the URL *contains* the approved name is not a gate at all, because an attacker can put the approved name inside a longer, hostile name. A gate that checks whether the URL *starts with* the approved name fails the same way. This chapter is about building the gate that actually holds: parse the URL into its parts, compare each part exactly against an approved list, and reject everything else.

> **Key idea.** A URL is not a string to eyeball. It is a structured value with a scheme, a host, and a port, and the gate must compare the parsed structure, not the raw text. If you remember one sentence from this chapter, remember that one.

The rest of this chapter is the engineering that makes that sentence true: how the URL is taken apart, which parts are compared, which look-alike URLs must fail, and — just as important — what this gate cannot do, because a syntax check can never see what the network will actually do.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any code, there are five ideas. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and every look-alike URL will look safe.

### origin

An origin is the triple of scheme, host, and port that identifies where a network request is going. In symbols, an origin is $O = (s, h, p)$, where $s$ is the scheme, $h$ is the host, and $p$ is the port. Two URLs have the same origin when all three parts match. Two URLs with different hosts are different origins, even if one host name contains the other as text.

### scheme

The scheme is the part of a URL before the colon, and it says which protocol to use. In this chapter the only accepted scheme is $\text{https}$, the encrypted web protocol. Here $\text{https}$ means the request must use TLS encryption. The scheme $\text{http}$ means plain, unencrypted web traffic, and it is rejected, because an unencrypted request can be read and changed on the way.

### host

The host is the domain name that says which server to contact. In symbols, the host is $h$ in the origin triple $O = (s, h, p)$. The host in this chapter is compared exactly, character for character, against an approved list. The host $\text{api.example.com}$ is one host. The host $\text{api.example.com.evil.test}$ is a different host, even though the first string appears inside the second.

### allowlist

An allowlist is a set of approved values, and everything not in the set is denied. In symbols, the allowlist is a set $H$ of hosts, and a URL is allowed only when its parsed host $h$ satisfies $h \in H$, where $\in$ reads as "is an element of". A blocklist is the opposite: a set of forbidden values, with everything else allowed. This chapter uses an allowlist, because a blocklist can only forbid the attacks someone already thought of.

### userinfo

The userinfo is the credentials part of a URL, the text before the $@$ sign in the authority section. In symbols, a URL with userinfo looks like $\text{scheme}://\text{user}:\text{password}@\text{host}$, where $\text{user}$ is a username, $\text{password}$ is a password, and $\text{host}$ is the real destination. The userinfo is rejected outright in this chapter, because it lets a hostile URL wear an approved host as a disguise: the human-visible part says one thing and the real destination says another.

Notice what is missing from these definitions. There is no mention of the path, the query string, or the fragment — the parts of a URL after the host. That is deliberate. This chapter's gate checks the origin only: scheme, host, and port. The path is a separate concern, and Section 5 shows exactly what slips through when the gate ignores it.

One more distinction, because it prevents a common confusion later: **parsing is not connecting**. Parsing takes a URL apart on paper and checks its shape. Connecting opens a real network socket to a real server. The code in this chapter only parses. It never touches the network, and it cannot tell you what address a host name will resolve to, or where a redirect will lead. Section 10 returns to what must sit behind this gate in production.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us watch a single tool proposal go through the gate. The approved list has one host: $H = \{\text{api.example.com}\}$, where $H$ is the allowlist and $\text{api.example.com}$ is its only member. The agent proposes a URL, the gate parses it, and the gate answers yes or no. Here is the whole run, with eight proposals — one that passes and seven that must fail, each for a different reason.

![The gate as a nightclub door](../../docs/diagrams/textbook/95-bouncer-door.svg)

**Figure 95.2.** One approved host, eight proposals, one admission. Each rejection has its own reason, and the gate must get all seven right.

Walk through the table slowly, because every later section refers back to these rows.

| Proposal | Verdict | Reason |
|---|---|---|
| `https://api.example.com/v1` | allowed | Exact host, `https` scheme, no port, no credentials |
| `http://api.example.com` | denied | Scheme is `http`, not `https` |
| `https://api.example.com.evil.test` | denied | Host is longer; exact match fails |
| `https://evil.test@api.example.com` | denied | Credentials in the userinfo position |
| `https://api.example.com:80` | denied | Port is 80, not 443 or absent |
| `https://api.example.com:bad` | denied | Port is not a number; the parser raises |
| `https://api.example.com./` | denied | Trailing dot makes a different host string |
| `https://api.example.com:443` | allowed | Port 443 is the default `https` port |

Three things in this table deserve attention.

First, **the two allowed rows are the same origin**. The URL with no port and the URL with port 443 both mean the same destination, because 443 is the default port for `https`. The gate accepts both, and it must, because a caller that writes the port out in full is not doing anything suspicious. Section 7 makes this precise: the origin is one value, and both spellings denote it.

Second, **the dangerous rows are the ones that look safe**. The address `https://api.example.com.evil.test` contains the approved host as its first three labels, and a human scanning quickly would approve it. The address `https://evil.test@api.example.com` shows the approved host at the end, where the eye lands, while the real host is `evil.test` at the start.

Both are denied for the same underlying reason — the parsed host is not exactly the approved host — but they exploit two different human weaknesses: the first exploits reading left to right and stopping early, the second exploits reading the most familiar part. A gate that compared raw text would fail both. A gate that parses first fails neither.

Third, **the trailing dot is a real host, not a typo**. The host `api.example.com.` with a dot at the end is a different string from `api.example.com`, and the gate compares strings, so it denies it. In the domain name system the two names denote the same server, which makes this a conservative choice: the gate denies something harmless rather than risking an approval it cannot justify. Conservative errors in this direction — denying what might be safe — are the right kind of error for a security gate.

The lab tests in [test_lab.py](test_lab.py) check a subset of this table directly: the allowed URL, the `http` scheme, the suffix host, the credentials URL, the port 80 URL, the unparsable port, and the trailing dot. Run the full table yourself against [solution.py](solution.py) and confirm that each row comes out as shown. The numbers in this chapter are the actual output of that code, not predictions.

<a name="chapter-section-4"></a>

## 4. Building the gate

Here is the complete gate. It is seven lines long, and you should read every one of them, because there is nothing else hiding behind it — no network call, no database lookup, no hidden state.

```python
def allowed(url, hosts):
    from urllib.parse import urlsplit
    if not isinstance(url, str) or not url.isascii() or any(ord(c) <= 32 or ord(c) == 127 for c in url) or "\\" in url:
        return False
    try:
        u = urlsplit(url)
        return u.scheme == "https" and u.hostname in hosts and u.username is None and u.password is None and u.port in (None, 443) and "%" not in u.netloc
    except ValueError:
        return False
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

`from urllib.parse import urlsplit` imports the parser. The standard library function `urlsplit` takes a URL string apart into its pieces: scheme, netloc, path, query, and fragment. The gate uses a real parser instead of splitting the string by hand, because hand-rolled splitting is where look-alike URLs slip through. A parser has already thought about the edge cases. Your job is to ask it the right questions.

The guard clause is the first line of defence, and it rejects the input before any parsing happens. It has four conditions, joined by `or`, and any one of them is enough to deny:

- `not isinstance(url, str)` rejects anything that is not a string at all. A caller that passes `None`, or the number `123`, is stopped here. The gate answers `False` instead of raising, because a non-string is not a valid proposal, and the caller deserves a denial rather than a crash.
- `not url.isascii()` rejects any URL containing a non-ASCII character. A host with an accented letter, such as `api.example.comé`, is denied. This is deliberately strict: international domain names exist, but this teaching gate does not resolve them, so it refuses them rather than guessing.
- `any(ord(c) <= 32 or ord(c) == 127 for c in url)` rejects control characters: spaces, newlines, tabs, and the delete character. A URL with a leading space, or a newline smuggled into the middle, is denied. Control characters are the classic way to make two systems disagree about where a URL ends, and the gate removes that possibility up front.
- `"\\" in url` rejects any backslash. Some systems treat a backslash like a slash, so `https://api.example.com\@evil.test` could be read as a path separator by one parser and as part of the host by another. The gate refuses to play that game and denies any URL containing one.

Then comes the `try` block, which does the real work in a single `return` statement with six conditions, joined by `and`. Every one of them must hold:

- `u.scheme == "https"` requires the encrypted scheme. The scheme `http` fails here, and so does `ftp`.
- `u.hostname in hosts` is the exact-match check. Here `u.hostname` is the parsed host in lowercase, and `hosts` is the allowlist set. Membership in a set is an exact comparison: `api.example.com.evil.test` is not an element of a set containing only `api.example.com`, no matter how similar the strings look. Note that `urlsplit` lowercases the host, so `https://API.EXAMPLE.COM/v1` is allowed — the parser normalizes case before the comparison, and the comparison itself is exact.
- `u.username is None` and `u.password is None` reject any credentials. A URL with a username, a password, or both is denied, even when the host itself is approved.
- `u.port in (None, 443)` allows the port to be absent or 443, and nothing else. Port 80 is denied. Port 4433 is denied. A curiosity worth knowing: `https://api.example.com:0443` is allowed, because the parser reads `0443` as the number 443. That is a parser normalization, not a hole — the port really is 443.
- `"%" not in u.netloc` rejects any percent sign in the network location. A percent-encoded character in the host, such as `%2f` or `%40`, is denied. This is the condition that stops `https://api.example.com%2f.evil.test` and `https://api.example.com%40evil.test`: without it, a parser might decode the percent sequence into a delimiter and see a different host than the one the gate compared.

The `except ValueError` clause catches the parser's own objections. A port that is not a number, such as `:bad`, makes `urlsplit` raise `ValueError` when the port is read, and the gate answers `False`. The gate never lets a parser error escape as a crash. An unparsable URL is a denied URL.

### Trying it with the table

Run the eight rows from Section 3 through the function and check that the answers match your hand reading:

```python
h = {"api.example.com"}
assert allowed("https://api.example.com/v1", h) is True
assert allowed("http://api.example.com", h) is False
assert allowed("https://api.example.com.evil.test", h) is False
assert allowed("https://evil.test@api.example.com", h) is False
assert allowed("https://api.example.com:80", h) is False
assert allowed("https://api.example.com:bad", h) is False
assert allowed("https://api.example.com./", h) is False
assert allowed("https://api.example.com:443", h) is True
```

These assertions are the contract, written as checks. If your implementation in [exercise.py](exercise.py) passes them, it agrees with the hand reading. Run them with `python scripts/check.py 95-egress-policy --exercise`.

### What this code is not

This is not a firewall. Nothing here touches the network, and nothing here can stop a request that has already been approved by some other path. This is not a DNS check: the gate never resolves a host name to an address, so it cannot see DNS rebinding. And this is not a redirect policy: the gate checks one URL, and a server that answers with a redirect to another origin is outside its view.

That spareness is the point. When you later use a real egress proxy, it will do many things at once: resolve names, revalidate redirects, enforce connection-time policy. Each of those features will be easier to understand because you have already seen the seven lines underneath. The proxy adds enforcement. It does not change the question the gate asks.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A gate that only works when the proposals are clean is a demo. The interesting part of the design is the failure modes, because a runtime meets far more confusing URLs in production than clean ones. There are six failure modes in this chapter, and two silent dangers outside the code.

**The wrong scheme.** A proposal with scheme `http` is denied, and so is `ftp`. The danger is not the scheme itself — an `http` request to the approved host would reach the right server — but the transport: plain `http` can be read and modified on the way, so a response that looks like it came from the approved host may not have. The gate treats the scheme as part of the origin, not as decoration.

**The longer host.** The host `api.example.com.evil.test` is denied by exact set membership. The counterfactual is worth stating plainly: if the gate had used a prefix check — "does the host start with `api.example.com`?" — this URL would have passed, because it does start with those characters. If the gate had used a substring check — "does the URL contain `api.example.com`?" — the credentials URL `https://evil.test@api.example.com` would also have passed, because the approved name is sitting right there in the text.

Both checks fail for the same reason: they compare text, and text can contain the approved name without denoting the approved host. Section 6 makes this precise.

**Credentials as disguise.** Any username or password in the URL is denied, even when the host is approved. The reason is not that credentials are always malicious — a legitimate service can use them — but that this gate has no way to know whose credentials they are or where they will be sent. A URL that carries credentials to an approved host is a credential leak waiting for a log file. Deny it, and let the caller authenticate another way.

**The bad port.** A port that is not a number makes the parser raise `ValueError`, and the gate answers `False`. A port that is a number but not 443 is denied by the membership check `u.port in (None, 443)`. The port matters because a different port is a different service on the same machine: port 80 is the unencrypted web server, and any other port could be anything at all. The origin triple includes the port for exactly this reason.

**The hostile character.** A backslash, a control character, or a non-ASCII character anywhere in the URL is denied before parsing. These characters are the raw material of parser differentials: two systems reading the same string and disagreeing about what it means. The gate's answer to that risk is to refuse the ambiguous input entirely, rather than to bet on which parser is right.

**The encoded delimiter.** A percent sign in the netloc is denied. Percent-encoding turns characters into their hexadecimal codes, so `%2f` is a slash and `%40` is an `@` sign, wearing a costume. If the gate compared the host before decoding, an attacker could hide a delimiter inside an encoded sequence and get the gate to approve a host the server would read differently. The `%` check removes the costume before it can be worn.

> **Common mistake.** Assuming the gate checks the path. It does not. The URL `https://api.example.com/%2e%2e/admin` is allowed by this code — verified by running it — because the path is never examined. The encoded dots in the path may or may not mean "go up one directory" to the server that receives them, and this gate has no opinion. If the path matters to your application, it needs its own check, in its own layer, with its own tests.

**The silent danger: the name is not the address.** The gate compares a host name, but the network connects to an address, and the mapping from name to address is the DNS. An attacker who controls the DNS answer for an approved host can point it at a hostile address, and the gate will never see it, because the gate never asks the DNS.

This is called DNS rebinding, and no syntax check can prevent it. The defence belongs at connection time, in a trusted proxy that resolves the name itself and checks the address it gets.

**The silent danger: the redirect.** The gate checks one URL. A server that answers that URL with a redirect to a different origin has changed the destination after the gate's decision, and the gate will never see the second URL. A redirect is a new proposal, and it needs a new decision. Any client that follows redirects without re-checking has a gate with a hole in it exactly the size of a redirect response.

<a name="chapter-section-6"></a>

## 6. The hard question: why exact match, and not "close enough"?

So far the rule has been "exact match against the allowlist". Now let us ask why the rule has to be that strict, because the strictness is the whole design, and it is worth proving rather than asserting.

Start with the three candidate rules. Let $H$ be the allowlist, a finite set of hosts, and let $h$ be the parsed host of a proposal. The three rules are:

- **Exact:** allow when $h \in H$, where $\in$ reads as "is an element of" and $H$ is the allowlist.
- **Prefix:** allow when $h$ starts with some member of $H$ as text.
- **Substring:** allow when some member of $H$ appears anywhere inside $h$ as text.

Now count what each rule admits. This is the arithmetic that decides the question, and it takes one line per rule.

The exact rule admits exactly the members of $H$ and nothing else. If the allowlist has $|H|$ members, where $|H|$ is the number of hosts in the set, then the exact rule admits exactly $|H|$ hosts. With the lab's allowlist $H = \{\text{api.example.com}\}$, the number is $|H| = 1$: one host, one admission, and the count is finished.

The prefix rule admits infinitely many hosts. For the single approved name `api.example.com`, every string of the form `api.example.com` followed by any suffix is admitted: `api.example.com.evil.test`, `api.example.com.attacker.test`, `api.example.com2.test`, and so on, without end. The attacker does not need to guess a secret or break a code. Any suffix they can register is admitted, because the rule only looks at the beginning. The set of admitted hosts is infinite, and every member of it beyond the approved name itself is a host the operator never approved.

The substring rule is worse in the same way and in one more way: it admits the prefix rule's infinite set, plus every host that contains the approved name in the middle or at the end, such as `evil.test` hiding behind a userinfo section. It admits infinitely many hosts, and it admits them in more positions.

> **Key idea.** An exact rule admits a finite set you chose. A prefix or substring rule admits an infinite set you did not choose. The difference between finite and infinite is the difference between a policy and a hope. No threshold fixes this, because the problem is not the size of the tolerance — it is that any tolerance at all lets the attacker pick the suffix.

![The fence: exact vs prefix](../../docs/diagrams/textbook/95-fence-line.svg)

**Figure 95.3.** The exact rule fences one host. The prefix rule fences an endless street of look-alikes, because every suffix is admitted for free.

There is a second argument, and it is about who gets to decide. With the exact rule, the operator decides the admitted set by writing the allowlist. With a prefix rule, the operator decides the first few characters and the attacker decides the rest. The decision about which hosts are safe has been split between the operator and the attacker, and the attacker holds the larger share. A security rule that lets the attacker finish writing the policy is not a policy.

<a name="chapter-section-7"></a>

## 7. From code to sets

Up to now we have talked about the gate as code. It is useful to step back and describe it as sets and a membership test, because the set description makes the design's promises explicit — and explicit promises can be tested.

Represent the decision as a predicate, a yes-or-no function of the parsed URL. Let $u$ be a URL string, and let $\text{parse}(u)$ be the origin triple $(s, h, p)$ that the parser returns, where $s$ is the scheme, $h$ is the host, and $p$ is the port. The gate's decision is:

$$D(u) = 1 \text{ if } s = \text{https} \text{ and } h \in H \text{ and } p \in \{\text{None}, 443\} \text{ and no credentials and no forbidden characters, else } 0$$

Here $D(u)$ is the decision for URL $u$, where $1$ means allowed and $0$ means denied; $s$ is the parsed scheme; $h$ is the parsed host; $H$ is the allowlist; $p$ is the parsed port; $\in$ reads as "is an element of"; and $\{\text{None}, 443\}$ is the set of accepted port values, where $\text{None}$ means no port was written. The "no credentials and no forbidden characters" part is the guard clause and the username and password checks from Section 4, stated as conditions rather than code.

Read the formula as a list of promises. Each condition is a property you can write a test for. "The scheme must be `https`" is a test: propose an `http` URL and check that the answer is `False`. "The host must be an element of the allowlist" is a test: propose a longer host and check that the answer is `False`. "No credentials" is a test: propose a URL with a username and check that the answer is `False`. The set description turns good intentions into checkable facts.

The port condition deserves a second look, because it hides a small piece of normalization. The parser returns $p = \text{None}$ when no port is written and $p = 443$ when `:443` is written. The gate accepts both, because both denote the same origin: the default `https` port. In the language of origins, the two spellings are two names for one value.

The set $\{\text{None}, 443\}$ is therefore not "two accepted ports" but "one accepted port, written two ways". The gate compares the meaning, not the spelling — but only where the parser itself supplies the meaning. Everywhere else, the gate compares the spelling exactly, because the parser does not normalize it.

The trailing dot in `api.example.com.` is a spelling the parser leaves alone, so the gate denies it.

The decision is also **total**: it returns an answer for every input, including inputs that are not strings, inputs the parser cannot read, and inputs containing hostile characters. There is no input for which the gate crashes, hangs, or returns nothing. Totality is a property worth naming, because a gate that crashes on a hostile input is a gate the attacker can switch off by sending that input.

The `except ValueError` clause and the guard clause exist to make the decision total: every path through the function ends in `True` or `False`.

The decision is **stateless**: it depends only on the URL and the allowlist, never on what came before. The same URL always gets the same answer, and checking one URL never changes the answer for the next. Statelessness is what makes the gate cheap to test — every row of the table in Section 3 is an independent fact — and cheap to run, which is the subject of Section 9.

<a name="chapter-section-8"></a>

## 8. The mathematics of the admitted set

Everything so far has been about one URL. Now step back and count, because the counting is where the exact-match rule earns its keep, and the numbers are small enough to check by hand.

Start with the lab's allowlist: one host, $H = \{\text{api.example.com}\}$, so $|H| = 1$, where $|H|$ is the number of hosts in the set. The scheme must be $\text{https}$, which is $1$ choice. The port must be in $\{\text{None}, 443\}$, which is $2$ spellings of $1$ origin. The number of admitted origins is therefore:

$$|\text{admitted origins}| = |H| \times 1 \times 1 = 1$$

Here $|\text{admitted origins}|$ is the number of distinct origins the gate admits, $|H|$ is the number of approved hosts, the first $1$ is the single accepted scheme, and the second $1$ is the single accepted port value. The $2$ port spellings do not multiply the count, because they denote the same origin. One host in, one origin out.

Now generalize. With $|H|$ approved hosts, the gate admits exactly $|H|$ origins, because each host contributes one origin and the scheme and port contribute no new ones. The formula is:

$$|\text{admitted origins}| = |H|$$

Here $|\text{admitted origins}|$ is the number of admitted origins and $|H|$ is the number of hosts in the allowlist. The admitted set grows linearly with the allowlist, one origin per entry, and never faster. An operator who wants to admit ten hosts writes ten entries and gets ten origins — no more, no less, and no surprises.

Compare that with the prefix rule from Section 6. For a single approved name, the prefix rule admits every host whose name starts with that name. The number of such hosts is unbounded: for any length $n$, the string `api.example.com` followed by $n$ further characters is a host the rule admits, and $n$ can be any positive number.

The count is not large. It is infinite, and it is infinite in a way the operator cannot enumerate, audit, or bound. The formula for the prefix rule is not a number at all — it is a warning.

The path shows the same pattern from the other side. The gate does not check the path, so the number of admitted URLs is infinite even under the exact rule: one admitted origin, `https://api.example.com`, with any path after it — `/v1`, `/v1/users`, `/anything/at/all` — is admitted. The infinity is confined to the path, which is the part the gate deliberately does not judge.

That confinement is the design: **the gate bounds exactly the parts it checks, and it is honest about the parts it does not check**. An infinite set of admitted paths is acceptable only because the path is someone else's problem — the application's, or a separate path policy's — and Section 5 said so plainly.

One more count, because it shows the gate's blind spot in numbers. The lab table in Section 3 has $8$ rows, of which $2$ are allowed and $6$ are denied. The test file checks $7$ of those rows in two tests, and the full battery run for this chapter covered $29$ proposals, of which $9$ were allowed and $20$ were denied.

The allowed ones were the plain URL, the explicit port 443, the explicit port 443 with a path, the query string, the fragment, the uppercase host, the `:0443` spelling, the encoded-dot path, and the bare host with no path. Every one of them is the same origin wearing a different spelling or a different path.

The denied ones were the wrong scheme, the longer host, the credentials, the wrong port, the unparsable port, the trailing dot, the backslash, the non-ASCII letter, the control characters, and the percent-encoded delimiters. Read the two lists and notice the pattern: **the gate admits spellings of the approved origin and denies everything that changes the origin or hides it**. That is the whole mechanism, stated as a count.

![Counting exercise: 1 or 0](../../docs/diagrams/textbook/95-counting-hosts.svg)
**Figure 95.4.** One approved origin, however it is spelled, counts as 1; anything that changes the origin counts as 0.

<a name="chapter-section-9"></a>

## 9. The cost of checking every call

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what the gate costs, and what it costs not to have one.

Look again at the code. Every call to `allowed` scans the URL once for forbidden characters, parses it once, and does one set lookup for the host. The scan and the parse both take time proportional to the length of the URL: call the length $n$, where $n$ is the number of characters in the URL, and the work is $O(n)$, where $O(n)$ means the work grows linearly with the length.

The set lookup is $O(1)$, where $O(1)$ means constant time regardless of how many hosts are in the allowlist — a set lookup does not slow down as the allowlist grows, because it hashes the host instead of scanning the list.

That means the gate's cost per call is $O(n)$ in the URL length and $O(1)$ in the allowlist size. For a typical URL of a few dozen characters, the cost is measured in microseconds, and it does not grow when the operator adds a hundredth host to the list. The gate also keeps no state between calls: no cache, no counter, no log.

Its memory cost is $O(1)$ as well, where $O(1)$ means it does not grow with the number of calls. A million calls cost a million microseconds of work and no retained memory.

Now compare that with the cost of not checking. A single unguarded request to a hostile server can exfiltrate credentials, poison the agent's context with injected instructions, or reach an internal service that was never meant to be reachable from the agent at all. The cost of one such request is not measured in microseconds. It is measured in incident reports, revoked credentials, and lost trust. The gate's cost is linear and tiny; the cost of its absence is unbounded and paid all at once.

The honest comparison is not gate versus no gate. It is this gate versus the heavier enforcement that must sit behind it in production: a trusted proxy that resolves names, checks addresses, and revalidates redirects. The proxy costs more — a network hop, a DNS lookup, a maintained service — and it is necessary, because the syntax gate cannot see addresses or redirects.

But the proxy's cost does not make the syntax gate redundant. The syntax gate is the cheap check that runs first and rejects the obvious attacks before they ever reach the proxy. Defence in depth is not duplication. It is a cheap filter in front of an expensive one, and the cheap filter earns its place by the volume it removes.

<a name="chapter-section-10"></a>

## 10. Allowlist, blocklist, prefix, proxy

Four mechanisms sit on the same spectrum, and choosing between them is easier once you have seen the exact-match gate working. They differ in one thing: what they admit by default, and what the attacker gets to choose.

An **exact allowlist** admits only the hosts the operator wrote down, and denies everything else. Its admitted set is finite and chosen by the operator. Its weakness is maintenance: a new legitimate host needs a list update, and a forgotten entry breaks a real workflow. Use it whenever the set of legitimate destinations is known in advance, which is the normal case for an agent with a fixed set of tools.

A **blocklist** admits everything except the hosts someone wrote down as forbidden. Its admitted set is infinite minus a few entries, and the attacker gets to choose any host nobody has thought to forbid. It fails open on every new attack, because the list can only contain yesterday's attacks. Use it only as an extra layer on top of an allowlist, never as the gate itself.

A **prefix or substring rule** admits every host that contains the approved name as text. Its admitted set is infinite, as Section 6 proved, and the attacker finishes writing the policy. It looks like an allowlist and behaves like a blocklist with one entry. Do not use it. If a service genuinely needs a family of subdomains, write the family down as an exact rule over a defined set — for example, "exactly one label under `example.com`" — and test the boundary the same way this chapter tests the trailing dot.

A **trusted egress proxy** enforces policy at connection time: it resolves the name itself, checks the address it gets, revalidates redirects, and can block internal addresses entirely. It is the only mechanism in this list that sees what the network actually does. Its weakness is cost and complexity: it is a service to run, a DNS to trust, and a new failure mode when it is down.

Use it in production, behind the syntax gate, not instead of it. The syntax gate rejects the obvious attacks cheaply; the proxy catches the ones syntax cannot see.

The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Default to deny, admit by exact membership, and enforce twice: once on the spelling, once on the connection. Any rule that admits an infinite set you did not write down is not a rule.

The common failure is the reverse: reaching for a blocklist or a prefix check because the allowlist feels like too much maintenance, and discovering the gap only when an attacker finds it. A gate that admits everything except the attacks you know about is a gate that admits the attack you have not met yet.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real security.

> **Misunderstanding 1 — "The URL contains the approved name, so it is safe."** No. Containment is not identity. The host `api.example.com.evil.test` contains the approved name and is a different host. The credentials URL contains the approved name and points at `evil.test`. Only the parsed host, compared exactly, decides.

> **Misunderstanding 2 — "Checking the string is enough."** No. A URL is a structure, and two parsers can read the same string differently — a backslash, a percent-encoded delimiter, a control character. The gate parses with a real parser, rejects the ambiguous characters up front, and compares the parsed parts, not the raw text.

> **Misunderstanding 3 — "Port 443 and no port are different destinations."** No. They are the same origin, written two ways, because 443 is the default `https` port. The gate accepts both, and it must, because a caller that writes the port out in full is not doing anything suspicious. The port that matters is a different number, such as 80.

> **Misunderstanding 4 — "The gate checks where the request will go."** No. The gate checks the spelling of the destination. Where the request will actually go depends on the DNS answer and on redirects, and neither is visible to a syntax check. The gate is one layer, and the connection-time proxy is the layer that sees the address.

> **Misunderstanding 5 — "A denied URL means the agent failed."** No. A denied URL means the gate worked. The agent's job after a denial is to say so honestly — to report that the proposed destination was not approved — and to ask for a different plan, not to retry the same URL, rephrase it, or find a spelling the gate accepts. Circumventing your own gate is not problem-solving.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of parsing a URL by hand before trusting code.

### Q1 · Beginner: read the verdicts

**Question.** The allowlist is $H = \{\text{api.example.com}\}$, where $H$ is the set of approved hosts. Decide each proposal: `https://api.example.com/v1`, `http://api.example.com`, `https://api.example.com.evil.test`, `https://evil.test@api.example.com`, `https://api.example.com:80`, `https://api.example.com:443`.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Take each proposal through the six conditions from Section 4. The first is the approved host with the `https` scheme, no port, no credentials: allowed. The second has the right host but the `http` scheme: denied. The third has a longer host, so exact membership fails: denied.

The fourth has a username in the userinfo position, so the credentials check fails: denied. The fifth has port 80, which is not in $\{\text{None}, 443\}$: denied. The sixth has port 443, the default `https` port, with the right host and scheme: allowed.

**Answer.** Allowed, denied, denied, denied, denied, allowed — two allowed and four denied.

**What this teaches.** Each denial has a different reason, and the gate must get all of them right. If you approved the third proposal, you were matching text instead of parsing. If you denied the sixth, you were treating the port spelling as a different destination.

</details>

### Q2 · Calculation: count the admitted origins

**Question.** The allowlist has three hosts: $H = \{\text{a.test}, \text{b.test}, \text{c.test}\}$, so $|H| = 3$, where $|H|$ is the number of hosts in the set. How many distinct origins does the exact rule admit? How many distinct URL spellings of those origins exist if the port may be written or omitted? How many hosts does the prefix rule admit for the same list?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The exact rule admits one origin per host, because the scheme contributes one choice and the port contributes one origin value. The count is $|\text{admitted origins}| = |H| = 3$. For spellings, each origin can be written with the port omitted or with `:443`, which is $2$ spellings per origin, so the total is $3 \times 2 = 6$ spellings for $3$ origins.

The prefix rule admits every host whose name starts with one of the three names, which is infinitely many: for each name, any suffix may follow, without end.

**Answer.** $3$ origins, $6$ spellings, and infinitely many hosts under the prefix rule.

**What this teaches.** Spellings and origins are different counts, and confusing them is how a gate ends up admitting more than its operator intended. The prefix rule's answer is not a large number. It is infinity, and infinity is the warning.

</details>

### Q3 · Coding: implement and test the gate

**Question.** Implement `allowed(url, hosts)` and add tests for the six proposals in Q1 plus one invalid input.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The reference implementation is in [solution.py](solution.py): reject non-strings, non-ASCII, control characters, and backslashes before parsing; then require the `https` scheme, exact host membership, no username, no password, a port of `None` or 443, and no percent sign in the netloc; answer `False` when the parser raises `ValueError`. The tests in [test_lab.py](test_lab.py) check the allowed URL, the `http` scheme, the suffix host, the credentials URL, the port 80 URL, the unparsable port, and the trailing dot. Add one test of your own for a non-string input:

```python
def test_non_string(self):
    self.assertFalse(allowed(None, {"api.example.com"}))
    self.assertFalse(allowed(123, {"api.example.com"}))
```

**What this teaches.** The guard clause is part of the contract, not decoration. A test that only checks well-formed URLs cannot catch an implementation that crashes on `None` or that lets a backslash through. Negative tests — tests that something *must* be denied — are how you prove the gate holds.

</details>

### Q4 · Intermediate: revalidate the redirect

**Question.** A server answers an approved URL with a redirect to a different origin. Design the revalidation: which checks run again, and what happens to the hop count?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference design.** Treat the redirect target as a new proposal and run it through the same gate, `allowed(target, hosts)`, with the same allowlist — never reuse the first approval for a different origin. Resolve the target relative to the current URL first, because a redirect can be a relative path, and a relative redirect that stays on the approved host is a new URL on the same origin, not a new origin.

Count hops: allow at most a small fixed number, such as $5$ hops, where $5$ is a teaching value, not a measured optimum, and deny the chain when the count is exceeded, because an unbounded chain is an unbounded wait. Log each hop's origin, so that a chain that walks from an approved host to a hostile one leaves a record of exactly where it stepped off.

If any hop fails the gate, stop the whole request and report the denial honestly — do not fetch the denied target to "see what it says".

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that the exact-match gate actually helps, rather than merely changing which URLs are denied?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Freeze a corpus of proposals that covers the approved origin in its spellings, the suffix attack, the credentials disguise, the wrong scheme, the wrong port, the unparsable port, the trailing dot, the backslash, the control characters, the non-ASCII host, and the percent-encoded delimiters. For each proposal, record the expected verdict from the table in Section 3 and the reason for it.

Run three gates against the same corpus: the exact-match gate from [solution.py](solution.py), a prefix gate, and a substring gate. Report the false-accept rate — hostile proposals admitted — and the false-reject rate — approved spellings denied — for each gate, per attack class. The exact gate should show zero false accepts on every class and zero false rejects on the approved spellings; the prefix and substring gates should show false accepts on the suffix and credentials classes.

**Limits.** A frozen corpus establishes mechanism behavior, not production security. It has no real DNS, no real redirects, no real attacker adapting to the gate, and no measurement of the proxy that must sit behind it. A real deployment needs the proxy, the resolver checks, and online evaluation against its own logs — none of which a frozen corpus can provide. State these limits in the report, alongside the results.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

The model proposes a URL and the runtime disposes: the gate parses the proposal, compares the parsed scheme, host, and port exactly against an approved list, and denies everything else before any tool runs. An origin is scheme, host, and port, and two spellings of the same origin — no port and port 443 — are one destination, while a longer host that contains the approved name is a different destination entirely.

The gate is total and stateless: it answers yes or no for every input, including hostile ones, and it keeps nothing between calls. An exact rule admits a finite set the operator chose; a prefix or substring rule admits an infinite set the attacker finishes writing. The gate costs linear time in the URL length and constant time in the allowlist size, and it is one layer: it cannot see DNS answers or redirects, so a trusted proxy must enforce the policy again at connection time.

And a denial is not a failure — it is the gate working, and the agent's job is to report it honestly and find a different plan.

**Self-check.** Can you explain the inputs, the state, the outputs, and the denial conditions without naming a framework? Can you explain why a prefix check admits infinitely many hosts, and what you would change? Can you write a new assertion, add it to the tests, and show it failing on an incorrect implementation?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 95-egress-policy --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into origin validation and connection-time enforcement. Lesson 96 turns from guarding the destination to unwinding the work when a later step fails — the point where a gate is no longer enough and compensation begins.
