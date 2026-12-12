# Hysteresis, endpoint latency and barge-in

[中文](DEEP_DIVE.zh-CN.md) · [Core lesson](README.md) · [Course home](../../README.md)

**Advanced reading · 2–4 additional hours**

## 1. First principles and complexity

A hysteretic turn detector requires N consecutive speech frames to start and M quiet frames to end. For frame duration Δ, onset confirmation delays by roughly (N−1)Δ relative to first frame timestamp, and endpoint confirmation incurs M quiet-frame periods after speech. Preserve pre-roll and trim trailing silence as a separate output policy. VAD is acoustic activity, not proof of semantic turn completion; ASR partials and dialogue state matter.

## 2. Worked counterexample

20ms frames, onset3, offset10: confirmation spans about 40ms from first active-frame timestamp and 200ms quiet before endpoint. A natural 120ms pause should not close turn, but 240ms may; an interruption during TTS needs echo-aware handling.

## 3. Layered experiment and research

Generate ground-truth speech flags with short noises, long pauses, false negatives and overlap with synthetic playback. Sweep onset/offset; report false starts, split/merge errors, missed turns and endpoint delay, not ASR word error rate. Design state machine for barge-in cancellation and preserve user audio boundaries; actual audio models require separate evaluation.

Complete the original [exercise](exercise.py) with `python scripts/check.py 100-vad-turns --exercise`, then implement the extension independently and compare [reference](solution.py). Record data, revision, seeds, baseline, changed variables and per-case outcomes.

## 4. Design review and mastery

Derive the mechanism and worked example without code; identify the violated assumption. Submit an original failing test, extension implementation and experiment results. Explain when not to use the technique, time/space costs, production gaps and recovery strategy. Simulated results are not production measurements.
