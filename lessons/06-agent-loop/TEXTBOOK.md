# Build an agent before learning an agent framework

[中文](TEXTBOOK.zh-CN.md) · [Core lesson](README.md) · [Deep dive](DEEP_DIVE.md) · [Zero-experience start](../../textbook/START.md)

**First pass: sections 1–4 and one small change. Second pass: sections 5–7 and a full research experiment.**

## 1. Start with the problem

A normal program follows instructions you wrote. An agent runtime repeatedly asks a policy what to do next, validates the proposal, executes a permitted operation, records its observation and either continues or stops. A policy can be a five-line Python function during learning; replacing it with a model does not change the safety boundary.

![Six-step order lookup trace](../../docs/diagrams/textbook/06-loop-trace.svg)

**Figure 6.1.** Read steps 1–6: order lookup uses two model decisions and one tool invocation. Purple denotes model, blue tool, teal task/observation, green successful termination.

## 2. Predict on paper

The toy service returns pending, pending, ready. A naive repeated-action detector stops after the second call. A progress-aware detector tolerates two identical observations but stops an indefinitely stuck service after three identical pairs. The fake service is deterministic; real tool errors and ambiguous effects require explicit recovery, not hidden retries.

![Aligned polling timelines](../../docs/diagrams/textbook/06-failure.svg)

**Figure 6.2.** Align three polls: A changes to ready; B stays pending. Outcomes assume the progress detector and enough remaining decisions; a slower legitimate task can still be stopped falsely.

## 3. Run from scratch

No API key or GPU is needed. From the repository root:

```bash
python lessons/06-agent-loop/research.py
```

Or [run the notebook in Colab](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/06-agent-loop/research.ipynb). Run the original, save output, change one variable and compare. Here is the complete teaching code:

```python
def run(observations, detector="progress", limit=8):
    history=[]
    previous=None
    repeated=0
    for step in range(limit):
        if history and history[-1][1]=="ready":
            return {"status":"success","calls":len(history)}
        action="poll"
        result=observations[min(step,len(observations)-1)]
        pair=(action,result) if detector=="progress" else action
        repeated=repeated+1 if pair==previous else 1
        history.append((action,result))
        previous=pair
        if (detector=="action" and repeated>=2) or (detector=="progress" and repeated>=3):
            return {"status":"stuck","calls":len(history)}
    return {"status":"budget","calls":len(history)}

def experiment():
    return {d:{case:run(obs,d) for case,obs in {
        "eventually_ready":["pending","pending","ready"],
        "never_ready":["pending"]}.items()}
        for d in ("none","action","progress")}

def verify():
    r=experiment()
    assert r["none"]["never_ready"]["calls"]==8
    assert r["action"]["eventually_ready"]["status"]=="stuck"
    assert r["progress"]["eventually_ready"]["status"]=="success"
    assert r["progress"]["never_ready"]["calls"]==3
verify()
print(experiment())
```

![Measured toy results for three detectors](../../docs/diagrams/textbook/06-detectors.svg)

**Figure 6.3.** Actual tool-call counts and outcomes from research.py on two deterministic fixtures. A eventually becomes ready; B never does. Budget-only is still bounded at eight; action-only falsely stops A; progress-aware preserves A and stops B earlier. Bar length is call count, not live-model latency or benchmark accuracy.

## 4. Walk through the code

history is a list of (action,result) tuples. The for loop counts decisions, including the decision to finish. min keeps the fake service at its last observation. repeated counts consecutive identical keys, not all prior appearances. The runtime stops by returning a structured status, not by printing a success string.

## 5. Mathematics and engineering depth

Formalize a state s=(goal,history,budget). The policy π proposes an action from s; the runtime implements a checked transition to s'. A final action terminates without executing a tool. A step budget H bounds policy calls even when a policy never finishes. A repeated-action detector alone is insufficient: polling the same operation can be valid if observations change. Detect a repeated pair of normalized action and observation, optionally after a configurable threshold; this still may prematurely stop genuinely useful retries.

### 5.1 Multi-step reliability

If every required step is independently correct with probability p, the probability that all H steps are correct is p^H. At p=.95 and H=20 this is about 35.8%. Real errors can correlate and be recoverable, so this is not measured agent success.

![Reliability versus step count](../../docs/diagrams/textbook/06-reliability.svg)

**Figure 6.4.** Analytical curves p^H for p=.90, .95 and .99. The horizontal axis is steps, the vertical axis all-step correctness. Independence and necessity of every step are teaching assumptions.

### 5.2 History copy cost

Appending one event of size b per step and copying prior history before each decision gives cumulative copy work b·H(H−1)/2 versus roughly bH retained at the end. H=20 gives 190 event copies and 20 stored events. The chart counts events, not elapsed time.

![Cumulative history copies and retained events](../../docs/diagrams/textbook/06-copy-cost.svg)

**Figure 6.5.** Analytical quadratic cumulative copies versus linear retained events. Assumes fixed event size and one append per step; it is not measured memory peak or API cost.

## 6. Three levels of practice

**Beginner:** Calculate the example before looking at output, then explain every output field in your own words.

**Intermediate:** Add observations pending,pending,pending,ready and demonstrate the false stop. Change threshold and compare task success, call counts and false-stop rate across a fixture suite. Extend the core lab with explicit deadline and unknown tool handling, ensuring no action runs after terminal. Draw the state machine before coding.

**Expert:** Submit an experiment report containing seeds, configuration, baseline, results table, counterexample and limitations. Explain failure modes, production observability and fallback; synthetic results are not production measurements.

### Worked answers and acceptance criteria

On pending,pending,ready the progress detector succeeds after three calls, action-only stops incorrectly after two; three pending results before ready falsely stop at threshold three. Raising it trades fewer false stops for more wasted calls. Compare success, false stops and calls on frozen fixtures; enforce a shared deadline and terminal-state guards.

See the five fully worked questions in the [main lesson](README.md) and executable baseline [research.py](research.py). Review open designs against invariants, failure tests, metrics and limitations.

## 7. Self-check and next step

Can you explain inputs, state, outputs and termination? Can you explain the worked counterexample? Can you add a new assertion and show it fails on an incorrect implementation? Complete the [original exercise](exercise.py), review the [reference](solution.py) and return to the [deep dive](DEEP_DIVE.md).
