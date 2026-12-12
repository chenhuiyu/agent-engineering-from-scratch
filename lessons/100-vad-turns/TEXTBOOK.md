# When is the user done speaking? Voice turns with hysteresis

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**Level:** Advanced · **Suggested time:** 2–4 hours with the exercises · **Prerequisites:** Lessons 98 and 99, especially stream latency (Lesson 98) and temporal alignment (Lesson 99)

**Jump to:** [Run the code](#chapter-section-4) · [Failure cases](#chapter-section-5) · [Exercises](#chapter-section-12)

<!-- book-navigation:start -->
<details>
<summary>Show chapter contents and reading guide</summary>

**How to read this chapter.** First pass: Sections 1–4, then do the lab in [exercise.py](exercise.py). By the end of that pass you will have segmented a stream of speech and silence into turns by hand and in code, and you will know exactly why one quiet frame never ends a turn.

Second pass: Sections 5–9, then rerun the lab with your own frame patterns and watch which turns split and which merge when you change the thresholds by one. The mathematics in Sections 7 and 8 is the reason the engineering in Sections 5 and 6 exists. Read them in that order and the formulas will feel earned rather than imposed.

New to the topic? Read the first pass and try the coding exercise. Already familiar? Jump to the second pass and revisit concepts as needed.

**First pass · intuition and implementation**

- [1. The pause that ended the conversation](#chapter-section-1)
- [2. Five words that do all the work](#chapter-section-2)
- [3. One complete run, step by step](#chapter-section-3)
- [4. Building the detector](#chapter-section-4)

**Second pass · mechanisms, mathematics and trade-offs**

- [5. Everything that can go wrong](#chapter-section-5)
- [6. The hard question: how long is too long to wait?](#chapter-section-6)
- [7. From code to a state machine](#chapter-section-7)
- [8. The mathematics of waiting](#chapter-section-8)
- [9. The cost of remembering the turn](#chapter-section-9)
- [10. Thresholds, recognition, dialogue](#chapter-section-10)
- [11. Five misunderstandings](#chapter-section-11)

**Practice and mastery**

- [12. Worked exercises with full solutions](#chapter-section-12)
- [13. Summary and next step](#chapter-section-13)

</details>
<!-- book-navigation:end -->

<a name="chapter-section-1"></a>

## 1. The pause that ended the conversation

One false positive should not start a turn, and one silent frame should not cut it off. How do two thresholds help?

![Three-panel example: Ignore an isolated positive — Frame 0: 1; frame 1: 0 — Two voiced frames are required to start. / Confirm the start — Frames 2 and 3 are both voiced — Backdate the start to frame 2. / Wait for enough silence — Frames 4 and 5 are both quiet — Last voiced frame is 3; return (2,4).](../../docs/diagrams/textbook/100-mobile-example.svg)
**Figure 100.1.** Last voiced frame is 3; return [2,4).

Imagine you are talking to a voice agent. You say "Book a flight to—" and you pause, half a second, while you remember the date. The agent jumps in: "Sorry, I didn't catch that. Could you repeat?" You were not done. You were thinking. The agent ended your turn because it heard silence and mistook it for completion.

Now imagine the opposite agent. You finish your sentence, clearly and completely, and you wait. And wait. The agent says nothing, because it is still waiting for more silence to be sure you are done.

Both agents heard the same thing — speech, then silence — and both got the turn boundary wrong. The first ended the turn too early. The second ended it too late. This chapter is about the mechanism that gets it right, and the mechanism is smaller than the problem suggests: two thresholds, one for starting and one for stopping, and the discipline never to trust a single frame.

> **Key idea.** A turn is not a silence. A turn is speech confirmed by enough consecutive frames to start, and silence confirmed by enough consecutive frames to end. One frame proves nothing in either direction. If you remember one sentence from this chapter, remember that one.

This is the last chapter of the course, and it is deliberately a reunion. The loop from Lesson 06 decides what to do next. The streaming from Lesson 19 delivers the words. The latency from Lesson 98 measures how long the user waited. The alignment from Lesson 99 puts the evidence on one clock. This chapter adds the last piece: the moment the agent decides the user has finished, and the answer can begin.

<a name="chapter-section-2"></a>

## 2. Five words that do all the work

Before any formula, there are five ideas. Learn them properly and the rest of the chapter is bookkeeping. Rush past them and every endpoint you ever tune will feel like superstition.

### frame

A frame is one fixed-length slice of audio, classified already as speech or silence. Here the frame duration, written $\Delta$, is the length of one slice in seconds, and each frame carries one flag: $1$ for speech, $0$ for silence. This chapter never sees raw audio. The input is a list of flags, and the classification is someone else's problem.

### onset threshold

The onset threshold, written $N$, is the number of consecutive speech frames required before a turn starts. Here $N$ is a count of frames, and consecutive means unbroken: a single silence frame resets the count to zero. A turn does not start at the first speech frame. It starts when the $N$-th consecutive speech frame arrives.

### offset threshold

The offset threshold, written $M$, is the number of consecutive silence frames required before a turn ends. Here $M$ is a count of frames, and consecutive means unbroken in the same way: a single speech frame resets the count to zero. A turn does not end at the first silence frame. It ends when the $M$-th consecutive silence frame arrives.

### hysteresis

Hysteresis is the gap between the threshold for starting and the threshold for stopping: a turn needs $N$ frames of speech to begin and $M$ frames of silence to end, and the two thresholds are independent. Here hysteresis is what stops the detector from flickering: without it, one noisy frame would start a turn and one quiet frame would end it.

### segment

A segment, written $[s, e)$, is a half-open interval of frame indices from the first speech frame $s$ to one past the last speech frame $e$. Here $s$ is the index of the first frame of the confirmed turn and $e$ is one past the index of its last speech frame. The segment preserves the first active frame of the turn, and it excludes the trailing silence that confirmed the ending.

Notice what is missing from these definitions. There is no speech recognizer, no language model, no dialogue state. That is deliberate. This chapter isolates one component — the turn detector — and studies it until it is boring. A real voice agent adds recognition, understanding, and dialogue management around it, and Section 9 says exactly which pieces those are.

One more distinction, because it prevents the most common confusion in this chapter: **the detector's output is a segment of frames, not a transcript**. The segment says "the user spoke during frames $s$ through $e - 1$". It says nothing about what was said, whether the sentence was complete, or whether the user meant to stop.

<a name="chapter-section-3"></a>

## 3. One complete run, step by step

Let us segment one stream by hand. Seven frames arrive, with flags $[0, 1, 1, 0, 1, 0, 0]$, and the thresholds are onset $N = 2$ and offset $M = 2$. Here a flag of $1$ means speech and $0$ means silence, and the thresholds mean two consecutive speech frames to start and two consecutive silence frames to end. Trace it frame by frame, because every later section refers back to this trace.

![Seven frames with flags 0, 1, 1, 0, 1, 0, 0; the turn runs frames 1 to 4](../../docs/diagrams/textbook/100-turn-frames.svg)
**Figure 100.2.** Seven frames with flags [0,1,1,0,1,0,0]: the turn runs frames 1–4, backdated to the first speech frame, and closes only after two quiet frames.

Frame 0 is silence. Nothing is active, so nothing happens. Frame 1 is speech: the active count rises to $1$, which is below the onset threshold of $2$, so the turn has not started yet. Frame 2 is speech: the active count rises to $2$, which meets the threshold, so the turn starts — and it starts at frame $1$, the first speech frame, not at frame $2$.

The start is backdated to the beginning of the run. Frame 3 is silence: the active count resets to $0$, but the turn is already open, so the quiet count rises to $1$, below the offset threshold of $2$. The turn stays open. Frame 4 is speech: the quiet count resets to $0$, and the last speech frame moves to $4$.

Frame 5 is silence: the quiet count rises to $1$. Frame 6 is silence: the quiet count rises to $2$, which meets the offset threshold, so the turn closes at frame $5$ — one past the last speech frame, frame $4$.

| Frame | Flag | Active run | Quiet run | State |
|---|---|---|---|---|
| 0 | 0 | 0 | — | idle |
| 1 | 1 | 1 | 0 | arming |
| 2 | 1 | 2 | 0 | turn starts at 1 |
| 3 | 0 | 0 | 1 | turn open |
| 4 | 1 | 1 | 0 | turn open, last speech 4 |
| 5 | 0 | 0 | 1 | turn open |
| 6 | 0 | 0 | 2 | turn closes, segment $[1, 5)$ |

The result is `[(1, 5)]`: one turn, from frame $1$ to frame $5$, half-open. The single silence at frame $3$ did not split the turn, because one quiet frame is below the offset threshold of $2$. The turn's end, $5$, is one past the last speech frame, $4$: the trailing silence confirmed the ending and is not part of the segment.

Now run the same function on more cases, all computed by the reference code. Each row is a real run of `segments`, not a prediction.

| Frames, onset, offset | Result | What it means |
|---|---|---|
| `segments([0, 1, 1, 0, 1, 0, 0], 2, 2)` | `[(1, 5)]` | One silence inside a turn does not split it |
| `segments([1, 1, 0], 2, 2)` | `[(0, 2)]` | A turn still open at the end of the stream is closed there |
| `segments([1, 0, 1], 2, 2)` | `[]` | Two isolated blips never reach the onset threshold |
| `segments([1, 1, 1, 0, 0, 1, 1, 0, 0], 2, 2)` | `[(0, 3), (5, 7)]` | Two quiet frames close the first turn; a second turn follows |
| `segments([0, 0, 1, 1, 1, 0, 1, 1, 0, 0, 0], 2, 2)` | `[(2, 8)]` | A single silence between speech runs is bridged, not split |
| `segments([1, 1, 0, 1, 1], 3, 2)` | `[]` | Raising the onset to 3 loses a turn that 2 would have caught |
| `segments([1, 0, 1], 1, 1)` | `[(0, 1), (2, 3)]` | Thresholds of 1 remove the hysteresis entirely: every blip is a turn |
| `segments([0, 0, 1, 1, 0, 0, 0], 2, 3)` | `[(2, 4)]` | Three quiet frames close the turn, and the end is still the last speech frame |

Three things in this table deserve attention.

First, **the start is backdated and the end is not**. The turn starts at the first speech frame of the confirming run, not at the frame where the threshold was met. Frame $2$ confirmed the turn, but the segment starts at frame $1$. The end, by contrast, is one past the last speech frame: the silence that confirmed the ending is excluded.

The segment is the speech, not the evidence about the speech. Losing the first frame would clip the first sound of the turn; including the trailing silence would pad it with nothing.

Second, **an unclosed turn at the end of the stream is still a turn**. `segments([1, 1, 0], 2, 2)` returns `[(0, 2)]` even though only one quiet frame arrived — below the offset threshold. The stream ended, so the detector closes what it has rather than discarding it. Discarding it would lose the user's words entirely. The closing rule is: the offset threshold closes a turn mid-stream, and the end of the stream closes whatever is open.

Third, **the thresholds are the whole behavior**. With onset $3$, the pattern $[1, 1, 0, 1, 1]$ produces nothing: no run of speech ever reaches three. With thresholds of $1$, the pattern $[1, 0, 1]$ produces two one-frame turns: there is no hysteresis left, and every blip is a turn.

<a name="chapter-section-4"></a>

## 4. Building the detector

Here is the complete teaching implementation. It is twenty lines long, and you should read every one of them, because there is nothing else hiding behind it — no audio, no model, no hidden state.

```python
def segments(frames, onset, offset):
    if type(onset) is not int or type(offset) is not int or onset < 1 or offset < 1:
        raise ValueError("invalid thresholds")
    out = []
    start = None
    active = quiet = 0
    last = -1
    for i, flag in enumerate(frames):
        if flag not in (0, 1):
            raise ValueError("invalid flag")
        if flag:
            active += 1
            quiet = 0
            last = i
            if start is None and active >= onset:
                start = i - onset + 1
        else:
            active = 0
            if start is not None:
                quiet += 1
                if quiet >= offset:
                    out.append((start, last + 1))
                    start = None
                    quiet = 0
    if start is not None:
        out.append((start, last + 1))
    return out
```

This is the reference implementation in [solution.py](solution.py), and it is also the contract your lab implementation in [exercise.py](exercise.py) must satisfy. Let us take it apart line by line.

The guard clause checks the thresholds before any frame is examined. `type(onset) is not int` rejects non-integers, including booleans: in Python, `True` is an instance of `int`, so an `isinstance` check would wrongly accept it, and the strict `type(...) is not int` check is what keeps it out. `onset < 1` and `offset < 1` reject zero and negative thresholds, because a threshold of zero would start or end a turn with no evidence at all. Anything failing these checks raises `ValueError("invalid thresholds")` before a frame is ever read.

Four variables hold the detector's state. `out = []` is the result list. `start = None` is the start index of the open turn, or `None` when no turn is open. `active = quiet = 0` are the two run counters: `active` counts consecutive speech frames, `quiet` counts consecutive silence frames inside an open turn. `last = -1` is the index of the most recent speech frame, or $-1$ when none has arrived yet.

The loop examines one frame at a time. `for i, flag in enumerate(frames)` gives each frame its index `i` and its flag. Each flag gets its own guard: `if flag not in (0, 1)` raises `ValueError("invalid flag")`, because the input is already classified speech or silence, and any other value means the classifier's output is corrupt. The per-frame guard matters: one bad flag must not silently corrupt the segmentation of all the frames around it.

On a speech frame, three things happen. `active += 1` extends the speech run, `quiet = 0` resets the silence run, and `last = i` records this frame as the most recent speech. Then the start check: `if start is None and active >= onset` means no turn is open and the run has reached the threshold, so `start = i - onset + 1` backdates the start to the first frame of the run.

With onset $2$ and the confirming frame at $i = 2$, the start is $2 - 2 + 1 = 1$. That arithmetic is the backdating from Section 3, expressed as code.

On a silence frame, two things happen. `active = 0` resets the speech run, because the run is broken. Then, only if a turn is open — `if start is not None` — the quiet count rises: `quiet += 1`. Silence before any turn starts is ignored entirely, which is why leading zeros never produce a segment.

When `quiet >= offset`, the turn closes: `out.append((start, last + 1))` records the segment from the backdated start to one past the last speech frame, and `start = None; quiet = 0` resets the detector to idle.

After the loop, one closing rule remains. `if start is not None: out.append((start, last + 1))` closes whatever turn is still open at the end of the stream. Without this line, a turn that never accumulated enough trailing silence would be lost. With it, the detector's promise holds: speech that started a turn is always reported, even if the stream ends mid-turn.

### Trying it with the worked cases

Run the cases from Section 3 through the function and check that the answers match your hand computation:

```python
assert segments([0, 1, 1, 0, 1, 0, 0], 2, 2) == [(1, 5)]
assert segments([1, 1, 0], 2, 2) == [(0, 2)]
assert segments([1, 0, 1], 2, 2) == []
```

These assertions are the contract, written as checks. If your implementation in [exercise.py](exercise.py) passes them, it agrees with the hand computation. Run them with `python scripts/check.py 100-vad-turns --exercise`.

### What this code is not

This is not voice activity detection. It does not listen to audio, and it does not decide whether a frame is speech: the flags arrive already classified. It is not speech recognition: it segments frames, and what was said inside a segment is a later step. The function is a turn boundary detector. What the agent does with a turn, and when it answers, is the subject of the rest of the chapter.

<a name="chapter-section-5"></a>

## 5. Everything that can go wrong

A detector that only works when the flags are clean is a demo. The interesting part of the design is the failure modes, because a real classifier meets far more confusing frames than clean ones. There are five failure modes in this chapter, and one silent danger outside the code.

**Invalid thresholds.** An onset or offset below $1$, or not an integer, raises `ValueError`. A threshold of zero would start a turn with no speech frames at all, which is not a turn but a timer. The test in [test_lab.py](test_lab.py) checks one of these: `segments([], 0, 1)` must raise `ValueError`, because an onset of $0$ is invalid. The strict type check also rejects booleans, which Python would otherwise accept as integers: `True` is `1` in disguise, and a threshold of `True` is a caller error wearing a valid-looking value.

**Invalid flags.** A flag that is not $0$ or $1$ raises `ValueError`. This happens when the classifier emits something else — a probability, a `None`, a string — and the detector is the first code that notices. The guard exists so that a broken classifier fails loudly at the segmentation, instead of quietly producing segments from flags that meant something else. If your classifier emits probabilities, threshold them before this function, not inside it: the detector's contract is flags in, segments out.

**A single blip never starts a turn.** The pattern $[1, 0, 1]$ with onset $2$ returns `[]`. Each speech frame is isolated, the active count never reaches $2$, and no turn starts. That is correct behavior, and it is also a failure mode in disguise: a genuine one-frame word — a short "yes" — is indistinguishable from noise at this level. The detector cannot tell them apart, because it sees only flags. Short utterances need a lower onset or a different signal, and Section 6 prices that choice.

**A turn lost to the end of the stream.** Without the closing rule after the loop, a turn still open when the frames run out would vanish. The reference implementation closes it, so `segments([1, 1, 0], 2, 2)` returns `[(0, 2)]`. But notice what the closing rule cannot do: it cannot know whether the user was actually finished. It closes the turn because the stream ended, not because the silence confirmed anything.

**Thresholds of 1 remove the hysteresis.** With onset $1$ and offset $1$, the pattern $[1, 0, 1]$ returns `[(0, 1), (2, 3)]`: two one-frame turns, split by a single silence. The detector still runs, and every number it returns is formally correct. But the hysteresis is gone, and with it the protection against flicker.

A threshold of $1$ is not a stricter detector. It is a detector that believes every frame, and a classifier that is right 90 percent of the time will produce a false turn boundary 10 percent of the time.

> **Common mistake.** Treating the segment end as the moment the user finished speaking. The segment end is one past the last speech frame. The detector only knew the turn was over $M$ frames later, when the quiet count reached the offset threshold. The user finished at the last speech frame; the system found out $M$ frames after that. Confusing the two understates the endpoint latency by the whole confirmation delay, and Section 8 measures exactly that delay.

**The silent danger: the flags are already wrong.** The detector trusts its input completely, and it cannot check that trust. If the classifier marks background music as speech, the detector will faithfully segment the music into turns. If it marks soft speech as silence, the detector will faithfully split one sentence into three turns. Every failure of the classifier becomes a failure of the segmentation, and no threshold can fix a classifier that is wrong about the frames themselves. The detector is only as good as the flags behind it.

<a name="chapter-section-6"></a>

## 6. The hard question: how long is too long to wait?

So far the thresholds have been small numbers on toy patterns. Now put real time behind them and watch the trade-off appear. Take frames of $\Delta = 20$ milliseconds — a standard frame duration — with onset $N = 3$ and offset $M = 10$. Here $\Delta = 20$ ms is one frame, $N = 3$ is the onset threshold, and $M = 10$ is the offset threshold.

The question is: how long does the system wait before it knows a turn started, and how long before it knows a turn ended?

Start with a natural pause. A speaker says three speech frames, pauses for six frames — $6 \times 20 = 120$ milliseconds — then speaks three more frames, then stays silent for ten frames. In flags: $[1, 1, 1, 0, 0, 0, 0, 0, 0, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]$. Run the function:

```python
segments([1, 1, 1] + [0] * 6 + [1, 1, 1] + [0] * 10, 3, 10)
# [(0, 12)]
```

One turn, frames $0$ to $12$. The six-frame pause did not split it, because six quiet frames are below the offset threshold of $10$. The speaker paused for $120$ milliseconds to think, and the detector correctly treated it as one turn.

Now make the pause twice as long: twelve frames, $12 \times 20 = 240$ milliseconds, with the same speech on both sides.

```python
segments([1, 1, 1] + [0] * 12 + [1, 1, 1] + [0] * 10, 3, 10)
# [(0, 3), (15, 18)]
```

Two turns. The twelve-frame pause reached the offset threshold, so the first turn closed at frame $3$ and the second opened at frame $15$. Somewhere between $120$ and $240$ milliseconds of silence, the detector changes its mind about whether the user was thinking or finished — and that boundary is the offset threshold, expressed in milliseconds.

![A 120 ms pause is bridged into one turn; a 240 ms pause splits into two](../../docs/diagrams/textbook/100-pause-threshold.svg)
**Figure 100.3.** A 120 ms pause is bridged into one turn; a 240 ms pause crosses the offset threshold of 10 frames and splits into two.

The trade-off is now visible. A larger offset bridges longer pauses, so a thinking user is never cut off — but it also delays every answer, because the system must wait the full $M$ frames of silence before it knows the turn is over. A smaller offset answers faster, but it splits turns at every natural pause, and the agent interrupts the user mid-thought.

There is no threshold that is right in general, because the threshold is a bet about how humans pause, and the two distributions overlap: wherever you draw the line, some thinking pauses will look finished and some finished pauses will look like thinking.

> **Key idea.** Endpoint latency is the price of certainty. Every frame of offset buys confidence that the user is done, and charges the same frame in waiting time before the answer begins. The offset threshold is not a tuning knob. It is the exchange rate between cutting someone off and keeping them waiting.

This is also where Lesson 98 returns. The endpoint delay is latency the user feels: with $M = 10$ frames at $20$ ms, the system waits $200$ milliseconds after the last speech frame before it even starts answering, and that $200$ milliseconds adds to the TTFT of the response. A voice agent's first-token latency is the endpoint delay plus the model's TTFT, and no amount of model speed can remove the endpoint half. Section 8 measures both halves.

<a name="chapter-section-7"></a>

## 7. From code to a state machine

Up to now we have talked about the detector as code. It is useful to step back and describe it as a state machine, because the state machine makes the design's promises explicit — and explicit promises can be tested. This is the same move Lesson 06 made for the agent loop, and the detector is small enough to hold the whole machine in your head.

The detector has four states. **IDLE** means no turn is open and no speech run is being counted. **ARMING** means speech frames are arriving but the onset threshold has not been met yet. **ACTIVE** means a turn is open. **CLOSING** means a turn is open and silence frames are arriving, but the offset threshold has not been met yet. Four states, and every frame moves the machine by exactly one transition:

| Event | Transition | Invariant |
|---|---|---|
| Speech frame in IDLE | IDLE → ARMING | Count the run; do not emit yet |
| Speech run reaches $N$ | ARMING → ACTIVE | Backdate the start to the run's first frame |
| Silence frame in ACTIVE | ACTIVE → CLOSING | Count the quiet; keep the turn open |
| Speech frame in CLOSING | CLOSING → ACTIVE | Reset the quiet count; the turn continues |
| Quiet run reaches $M$ | CLOSING → IDLE | Emit the segment; exclude trailing silence |
| Stream ends with a turn open | ACTIVE or CLOSING → IDLE | Emit the segment; mark it stream-closed |

Read the invariant column as a list of promises. Each one is a property you can write a test for. "Do not emit yet" is a test: feed one speech frame with onset $2$ and check that nothing is returned. "Backdate the start" is a test: feed $[0, 1, 1, 0, 1, 0, 0]$ and check that the segment starts at $1$, not $2$. "Reset the quiet count" is a test: feed a silence, then a speech frame, then two silences, and check that the turn survives. The state machine turns good intentions into checkable facts.

![Turn detector state machine: IDLE, ARMING, ACTIVE, CLOSING](../../docs/diagrams/textbook/100-state-machine.svg)
**Figure 100.4.** Four states: speech arms the detector, N frames confirm the turn, silence starts the close, and M quiet frames emit the segment.

Production needs a few more states than this chapter's detector. A turn can be interrupted by the user speaking over the agent's own voice — **barge-in** — and the detector must cancel the agent's output rather than queueing behind it. And the stream-closed ending needs its own state, because a turn closed by the end of the stream was not confirmed by silence, and downstream code should treat it differently from a turn closed by $M$ quiet frames.

<a name="chapter-section-8"></a>

## 8. The mathematics of waiting

Everything so far has been about frames. Now convert the thresholds into time, because time is what the user feels, and the conversion is where the design's costs become visible.

Start with the onset. The first speech frame arrives at some time $t$. The second arrives at $t + \Delta$, the third at $t + 2\Delta$, where $\Delta$ is the frame duration. The turn is confirmed when the $N$-th consecutive speech frame arrives, at $t + (N - 1)\Delta$. The onset confirmation delay — the time between the first speech frame and the detector knowing a turn started — is therefore:

$$D_{\text{onset}} = (N - 1)\Delta$$

Here $D_{\text{onset}}$ is the onset confirmation delay, $N$ is the onset threshold, and $\Delta$ is the frame duration. With $N = 3$ and $\Delta = 20$ ms, that is $(3 - 1) \times 20 = 40$ milliseconds. The detector knows the user started speaking $40$ milliseconds after the first speech frame, and the segment it eventually emits still starts at the first frame: the delay is in knowing, not in the segment.

Now the offset. The last speech frame arrives at some time $u$. The turn is confirmed over when the $M$-th consecutive silence frame arrives, at $u + M\Delta$. The endpoint confirmation delay is therefore:

$$D_{\text{offset}} = M\Delta$$

Here $D_{\text{offset}}$ is the endpoint confirmation delay, $M$ is the offset threshold, and $\Delta$ is the frame duration. With $M = 10$ and $\Delta = 20$ ms, that is $10 \times 20 = 200$ milliseconds. The detector knows the user finished $200$ milliseconds after the last speech frame, and the answer cannot begin before that knowing. A turn ending at $u$ is not actionable until $u + M\Delta$.

The two delays pull in opposite directions when you tune them, and the arithmetic shows why. Raising $N$ from $2$ to $3$ adds one frame of onset delay — $20$ ms — and buys one frame of protection against false starts. Raising $M$ from $2$ to $10$ adds eight frames of endpoint delay — $160$ ms — and buys eight frames of protection against false splits.

Onset protection is cheap, because it costs only the confirmation of the start. Offset protection is expensive, because it is paid on every single turn, in waiting time, before every answer. Suppose each silence frame is independently misclassified as speech with probability $p$ — a teaching assumption, not a measurement — so a false start needs $N$ consecutive misclassified frames:

$$P_{\text{false start}} = p^N$$

Here $P_{\text{false start}}$ is the probability that a run of silence falsely starts a turn, $p$ is the per-frame false-active probability, and $N$ is the onset threshold. With $p = 0.1$ and $N = 2$, that is $0.1^2 = 0.01$: one in a hundred silence runs falsely starts a turn.

With $N = 3$, it is $0.1^3 = 0.001$: one in a thousand. With a better classifier at $p = 0.05$ and $N = 2$, it is $0.05^2 = 0.0025$. Each additional onset frame divides the false-start probability by $1/p$ — by ten, when $p = 0.1$ — and costs one frame of delay.

That is the exchange rate for the onset side, and it is why raising $N$ is the cheapest reliability in the whole detector.

The same reasoning does not apply cleanly to the offset side, and the asymmetry is worth stating. A false split needs $M$ consecutive speech frames misclassified as silence, which has probability $p^M$ under the same independence assumption — but real misclassifications are not independent: a cough, a breath, or a quiet syllable produces a run of misclassified frames, not isolated ones. Correlated errors defeat the $p^M$ arithmetic, which is why offset tuning is done by measuring split rates on real recordings, not by computing powers of $p$.

![Onset delay 40 ms and endpoint delay 200 ms on a speech timeline](../../docs/diagrams/textbook/100-endpoint-delay.svg)
**Figure 100.5.** Onset costs one confirmation (40 ms); the endpoint wait (200 ms) is paid on every turn before the answer can begin.

<a name="chapter-section-9"></a>

## 9. The cost of remembering the turn

There is a second piece of arithmetic in this chapter, quieter than the first but just as load-bearing. It concerns what the detector must remember while a turn is open, because a voice agent cannot answer from frames alone: it must keep the audio, and the audio is the expensive part.

The detector itself remembers almost nothing: four variables — `start`, `active`, `quiet`, `last` — and the output list. Its memory is $O(1)$ in the number of frames, plus $O(K)$ for $K$ emitted segments.

The audio buffer is a different story. To answer from a turn, the agent must keep the audio from the turn's first frame — and, in practice, a little before it, called **pre-roll**: a short buffer of audio from before the confirmed start, kept so the first sound is never clipped.

With pre-roll, the buffered audio for a turn of length $L$ frames is $(L + \text{pre-roll})$ frames, and the memory grows linearly with the turn length. A ten-second turn at $20$ ms frames is $500$ frames of audio; a one-minute monologue is $3,000$.

That decision is where the detector meets the rest of the course. Cutting a long turn off is a budget decision, from Lesson 32: a turn that never ends consumes the same budget as an agent that never stops. Summarizing and discarding is a context decision, from Lesson 08: keep the evidence the next decision needs, not everything. And the audio itself must live in durable state, from Lesson 13: a crash mid-turn must not lose the user's words.

There is one more cost, and it is measured in the user's patience rather than in memory. Every turn pays the endpoint delay $M\Delta$ before the answer begins, and the answer itself then pays the model's TTFT from Lesson 98. The total first-token latency of a voice answer is the sum of the two: $D_{\text{offset}} + F$, where $D_{\text{offset}}$ is the endpoint confirmation delay and $F$ is the time to first token.

With $M = 10$ at $20$ ms and a model TTFT of $0.5$ seconds, that is $0.2 + 0.5 = 0.7$ seconds from the user's last word to the first word of the answer. Both levers matter: optimize the half you have not optimized yet, and measure the sum, not either part alone.

<a name="chapter-section-10"></a>

## 10. Thresholds, recognition, dialogue

Three endpointing strategies sit on the same spectrum, and choosing between them is easier once you have seen the hysteretic detector working. They differ in one thing: what evidence they use to decide the user is done.

**Fixed threshold endpointing** is this chapter's method: $N$ consecutive speech frames to start, $M$ consecutive silence frames to end. It uses only the flags, it is deterministic, and it is testable frame by frame. Its weakness is the one from Section 6: it cannot tell a thinking pause from a finished pause, because it cannot hear what was said.

**ASR-based endpointing** watches the recognizer's partial transcripts instead of the flags: it ends the turn when the transcript looks complete — a finished sentence, a completed phrase — even if the silence is short. Its weakness is that it trusts the recognizer: a misrecognized word can end a turn early, and a slow recognizer adds its own latency on top of the endpoint delay.

**Dialogue-state endpointing** watches the conversation, not the audio: it ends the turn when the dialogue manager has enough to act — a complete request, a filled slot — regardless of silence or transcript shape. Its weakness is that it needs the dialogue state to be right, and a wrong state ends turns for the wrong reasons.

These three compose in practice: the fixed threshold runs underneath as a safety net, ASR endpointing shortens the wait when the sentence is clearly complete, and dialogue state decides whether the turn was enough to act on. The rule for choosing is simple, and it is worth memorizing:

> **Key idea.** Start with the fixed thresholds, because they are the only endpointing you can test frame by frame. Add ASR evidence when the silence alone cannot distinguish thinking from finishing. Add dialogue state only when the task's completeness condition is sharper than any acoustic signal.

The common failure is the reverse: skipping the thresholds and building endpointing on the recognizer alone, then discovering that a slow recognizer plus a fast talker produces turns that end a second late, with no deterministic layer underneath to bound the damage. The thresholds are the floor. Everything else is an optimization on top of them.

<a name="chapter-section-11"></a>

## 11. Five misunderstandings

If you take only one section of this chapter into an interview or a design review, take this one. Each of these sentences sounds plausible, and each is wrong in a way that costs real conversations.

> **Misunderstanding 1 — "One quiet frame ends a turn."** No. One quiet frame is below any offset threshold worth using. A turn ends after $M$ consecutive quiet frames, not after one.

> **Misunderstanding 2 — "The segment end is when the user finished."** No. The segment end is one past the last speech frame. The system only knew the turn was over $M$ frames later, when the quiet count reached the threshold. The user finished at the last speech frame; the system found out $200$ milliseconds later, with $M = 10$ at $20$ ms frames.

> **Misunderstanding 3 — "A higher onset threshold only makes detection slower."** No. A higher onset also divides the false-start probability by $1/p$ per frame — by ten per frame when $p = 0.1$ — which is the cheapest reliability in the detector. Slowness and reliability are the same knob, priced in Section 8.

> **Misunderstanding 4 — "VAD is the same as understanding."** No. Voice activity detection says speech happened. It says nothing about what was said, whether the sentence was complete, or whether the user meant to stop. Acoustic activity is not semantic completion, and a detector that confuses them will answer unfinished sentences.

> **Misunderstanding 5 — "Endpointing is a solved problem."** No. Endpointing is a bet about how humans pause, and human pauses overlap: thinking pauses and finished pauses share the same durations. No threshold separates them perfectly, and every production system tunes its thresholds on real recordings and still gets some turns wrong.

<a name="chapter-section-12"></a>

## 12. Worked exercises with full solutions

The core lesson's exercises are reproduced here with the reasoning spelled out. Do each one before reading its solution. The point is not the answer; it is the habit of tracing frames by hand before trusting a turn boundary.

### Q1 · Beginner: trace a turn with a bridged pause

**Question.** Segment the flags $[0, 0, 1, 1, 0, 1, 1, 1, 0, 0]$ with onset $N = 2$ and offset $M = 2$. List the active and quiet counts at each frame and give the result. Here a flag of $1$ means speech and $0$ means silence.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** Frames 0 and 1 are silence with no turn open, so nothing happens. Frame 2 is speech: active $1$. Frame 3 is speech: active $2$, which meets the onset, so the turn starts at frame $2$. Frame 4 is silence: active $0$, quiet $1$, below the offset, so the turn stays open.

Frames 5, 6, and 7 are speech: quiet resets to $0$ and the last speech frame moves to $7$. Frame 8 is silence: quiet $1$. Frame 9 is silence: quiet $2$, which meets the offset, so the turn closes at one past the last speech frame, $8$. The single silence at frame 4 never split the turn.

**Answer.** `[(2, 8)]`.

**What this teaches.** One quiet frame inside a turn is bridged, not split, and the segment end is the last speech frame plus one, not the frame where the threshold was met. Verify with code: `segments([0, 0, 1, 1, 0, 1, 1, 1, 0, 0], 2, 2)` returns exactly `[(2, 8)]`.

</details>

### Q2 · Calculation: delays and false starts

**Question.** Frames are $\Delta = 10$ milliseconds long. The onset threshold is $N = 4$ and the offset threshold is $M = 15$. Compute the onset confirmation delay and the endpoint confirmation delay. Then, under the teaching assumption that each silence frame is independently misclassified as speech with probability $p = 0.2$, compute the false-start probability for $N = 3$. Here $\Delta$ is the frame duration, $N$ is the onset threshold, $M$ is the offset threshold, and $p$ is the per-frame false-active probability.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The onset delay is $D_{\text{onset}} = (N - 1)\Delta = (4 - 1) \times 10 = 30$ milliseconds. The endpoint delay is $D_{\text{offset}} = M\Delta = 15 \times 10 = 150$ milliseconds. The false-start probability is $P_{\text{false start}} = p^N = 0.2^3 = 0.008$: about eight in a thousand silence runs falsely start a turn. Raising $N$ from $3$ to $4$ would divide that by five, to $0.2^4 = 0.0016$, at the cost of one more frame — $10$ milliseconds — of onset delay.

**Answer.** Onset delay $30$ ms, endpoint delay $150$ ms, false-start probability $0.008$ for $N = 3$.

**What this teaches.** The two delays have different prices: onset delay is paid once per turn start and buys false-start protection at a factor of $1/p$ per frame, while endpoint delay is paid before every answer.

</details>

### Q3 · Coding: implement and test the detector

**Question.** Implement `segments(frames, onset, offset)` and add tests for the worked case, a stream-closed turn, an isolated blip, and one invalid input.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** The reference implementation is in [solution.py](solution.py): validate the thresholds with a strict type check, track `start`, `active`, `quiet`, and `last`, backdate the start on confirmation, close on the offset threshold, and close whatever is open at the end of the stream. The tests in [test_lab.py](test_lab.py) check the worked case, the stream-closed case, the isolated blip, and the invalid threshold. Add a test of your own for the bridged pause — the case that catches an implementation that closes on the first silence:

```python
def test_bridged_pause(self):
    self.assertEqual(segments([0, 0, 1, 1, 0, 1, 1, 1, 0, 0], 2, 2), [(2, 8)])
```

**What this teaches.** The bridged-pause test is the most valuable test in this chapter, because it is the only one that distinguishes "close on $M$ quiet frames" from "close on the first quiet frame". A test suite without it would pass an implementation with no hysteresis at all, and the bug would surface later as interrupted users. Write the test that distinguishes the one-line change.

</details>

### Q4 · Intermediate: choose thresholds for two products

**Question.** Two voice products share the detector with $20$ ms frames. A quiz game needs fast answers: users speak in short bursts and wait for the score. A dictation app needs unbroken turns: users pause to think and must never be cut off. Choose onset and offset thresholds for each, compute the endpoint delay for each, and defend the difference.

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Work it through.** For the quiz game, choose onset $N = 2$ and offset $M = 5$. The onset delay is $(2 - 1) \times 20 = 20$ ms and the endpoint delay is $5 \times 20 = 100$ ms: the answer begins a tenth of a second after the last word.

Short bursts are caught, and a $100$ ms pause ends a turn, which is right for a game where a pause means the answer is in. For dictation, choose onset $N = 3$ and offset $M = 15$. The onset delay is $(3 - 1) \times 20 = 40$ ms and the endpoint delay is $15 \times 20 = 300$ ms: a thinking pause of $240$ ms is bridged, as Section 6 showed, because twelve quiet frames are below the offset of fifteen.

The dictation user waits $200$ ms longer per turn than the quiz user, and that is the price of never being cut off mid-thought.

**Reference design.** Set the offset from measured pause distributions, not from habit: record how long thinking pauses and finished pauses last for your users, and place the threshold where the two distributions cross. Report the split rate — turns wrongly divided — and the merge rate — turns wrongly joined — separately, because lowering the offset trades one for the other.

</details>

### Q5 · Expert: evaluation and design

**Question.** How would you establish that one pair of thresholds is better than another, rather than merely different?

<!-- book-answer -->
<details>
<summary>Reveal full solution and code</summary>

**Reference experiment.** Record or synthesize labeled audio flags with known turn boundaries, including short noises, long thinking pauses, false-negative frames inside speech, and overlapping speech with synthetic playback. Sweep the onset over $2, 3, 4$ and the offset over $5, 10, 15$ on the same recordings. For each pair, report false starts, split errors, merge errors, missed turns, and the mean endpoint delay — not ASR word error rate, which measures the recognizer, not the detector.

Plot split errors against merge errors as the offset grows: the curve is the trade-off, and the operating point is where the product's cost of an interruption equals its cost of a wait. Then add barge-in: play agent audio while the user speaks, and measure whether the detector cancels the agent's output instead of queueing behind it.

**Limits.** Labeled flags establish mechanism behavior, not production performance. Real classifiers have correlated errors — a cough produces a run of misclassified frames, not isolated ones — so the independence arithmetic of Section 8 underestimates false starts on real audio. Real users vary: pause distributions differ by language, age, and task, so thresholds tuned on one population misfire on another. State these limits in the report, alongside the results, and do not present sweep numbers as evidence about live users.

</details>

<a name="chapter-section-13"></a>

## 13. Summary and next step

The chapter in six sentences.

A turn starts after $N$ consecutive speech frames and ends after $M$ consecutive silence frames, and the segment $[s, e)$ runs from the first speech frame to one past the last, with the trailing silence excluded and the start backdated to the run's beginning. One frame proves nothing in either direction: a single silence inside a turn is bridged, a single speech frame never starts a turn, and thresholds of $1$ remove the hysteresis entirely.

The detector is a four-state machine — IDLE, ARMING, ACTIVE, CLOSING — and its invariants are testable promises: do not emit before the onset, backdate the start, reset the quiet count on speech, and close whatever is open when the stream ends. The thresholds convert to time as $D_{\text{onset}} = (N - 1)\Delta$ and $D_{\text{offset}} = M\Delta$, where $\Delta$ is the frame duration, so with $20$ ms frames, onset $3$, and offset $10$, the system knows a turn started $40$ ms after the first speech frame and knows it ended $200$ ms after the last.

Endpoint delay is the price of certainty, and it adds to the model's TTFT: the user's total wait for the first word of an answer is $D_{\text{offset}} + F$, where $F$ is the time to first token. And the detector is only as good as its flags: acoustic activity is not semantic completion, and no threshold can fix a classifier that is wrong about the frames themselves.

The course in six sentences, because this is the last chapter and the arc deserves to be said once, whole. Lesson 06 gave the agent its loop: the model proposes, the runtime disposes, and the loop ends by rule rather than by feeling. Lessons 07 through 13 built the workflow, the context, the memory, and the harness around that loop, so the loop could survive a crash and a budget, and the middle of the course taught the agent to learn, to measure itself, and to spend its budgets with the arithmetic to say why.

Lessons 98 and 99 taught it to measure time and to put evidence on one clock, so a latency number means something and a citation points at the right minute. And this chapter taught it the last skill: to listen for the silence that means the user is done, and to answer before the silence gets awkward.

An agent is a loop that hears, measures, aligns, decides, and acts — and every chapter of this course was one of those verbs, made precise enough to test.

**Self-check.** Can you trace $[0, 1, 1, 0, 1, 0, 0]$ with onset $2$ and offset $2$ without looking at the table, and say why the segment is $[1, 5)$? Can you compute the onset and endpoint delays for $20$ ms frames with onset $3$ and offset $10$, and explain why a $120$ ms pause merges and a $240$ ms pause splits? Can you state the four states and the invariant of each transition, and say which half of the total first-token latency the model cannot fix?

**Next step.** Complete the original lab in [exercise.py](exercise.py) and run `python scripts/check.py 100-vad-turns --exercise`. Then read the [deep dive](DEEP_DIVE.md), which extends this chapter into hysteresis, endpoint latency, and barge-in. Then build the [capstone](../../capstone/README.md), where the loop from Lesson 06, the streaming from Lesson 19, the latency from Lesson 98, the alignment from Lesson 99, and the turns from this chapter come together in one agent. That is the course: not a hundred separate tricks, but one system, assembled piece by piece, each piece tested before the next was added.
