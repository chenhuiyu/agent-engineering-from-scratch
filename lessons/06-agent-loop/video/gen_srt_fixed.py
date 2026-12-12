#!/usr/bin/env python3
"""Split v2 subtitles (1 cue per segment, ~300 chars) into short cues.

Reads subtitles.srt (24 cues, one per segment, times = measured audio
segment boundaries). Splits each cue at sentence boundaries into 2-3
chunks, each at most ~110 chars so it renders as 1-2 lines at FontSize=8
(measured: ~74 CJK chars per line at 1920px). Times are subdivided
proportionally to character count, chained with no gaps/overlaps.

Writes subtitles-fixed.srt. Original subtitles.srt is not touched.
"""
import os
import re

OUT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(OUT, "subtitles.srt")
DST = os.path.join(OUT, "subtitles-fixed.srt")

MAX_CHARS = 68         # hard cap per cue: 1 line (~70-74 CJK chars/line at 1920px)
TARGET_CHARS = 68       # = MAX: fill each 1-line cue as much as possible (floor ~105 cues)
# Why 1 line, not 2: the slide footer sits at y 1001-1022, only 58px above
# the video bottom. With MarginV=0 a 2-line box is ~65px tall (top ~1015)
# and still grazes the bottom tips of the footer descenders (measured).
# A 1-line box is ~34px tall (top ~1046) and clears the footer by ~24px.
# (A 2-line + MarginV=0 test burn at t=620 confirmed the graze.)

SENT_END = "。！？；"   # sentence-ending punctuation (kept with the sentence)
SOFT_SPLIT = "，、：；"  # fallback split points inside a long sentence


def srt_ts_to_ms(ts):
    h, m, rest = ts.split(":")
    s, ms = rest.split(",")
    return (int(h) * 3600 + int(m) * 60 + int(s)) * 1000 + int(ms)


def ms_to_srt_ts(ms):
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def parse_srt(path):
    text = open(path, encoding="utf-8").read().strip()
    cues = []
    for block in text.split("\n\n"):
        lines = block.strip().split("\n")
        idx = int(lines[0])
        start, end = lines[1].split(" --> ")
        body = "".join(lines[2:])
        cues.append((idx, srt_ts_to_ms(start), srt_ts_to_ms(end), body))
    return cues


def split_sentences(text):
    """Split text into sentences at 。！？； boundaries, punctuation kept."""
    parts, cur = [], ""
    for ch in text:
        cur += ch
        if ch in SENT_END:
            parts.append(cur)
            cur = ""
    if cur:
        parts.append(cur)
    return [p for p in parts if p]


def split_long_sentence(sent):
    """Split one over-long sentence at soft punctuation (，、：；)."""
    if len(sent) <= MAX_CHARS:
        return [sent]
    parts, cur = [], ""
    for ch in sent:
        cur += ch
        if ch in SOFT_SPLIT and len(cur) >= 40:
            parts.append(cur)
            cur = ""
    if cur:
        parts.append(cur)
    # any remaining over-long piece: hard-split at MAX_CHARS
    out = []
    for p in parts:
        while len(p) > MAX_CHARS:
            out.append(p[:MAX_CHARS])
            p = p[MAX_CHARS:]
        if p:
            out.append(p)
    return out


def split_cue(text):
    """Split one segment's text into 2-3 short chunks."""
    sentences = []
    for s in split_sentences(text):
        sentences.extend(split_long_sentence(s))
    chunks, cur = [], ""
    for s in sentences:
        if cur and len(cur) + len(s) > TARGET_CHARS:
            chunks.append(cur)
            cur = s
        else:
            cur += s
    if cur:
        chunks.append(cur)
    # merge a trailing stub (<25 chars) into the previous chunk if it fits
    # (pop first, then append: `chunks[-2] += chunks.pop()` is wrong here,
    # the index is resolved against the list after the pop and overwrites
    # the wrong chunk)
    if len(chunks) >= 2 and len(chunks[-1]) < 25 and len(chunks[-2]) + len(chunks[-1]) <= MAX_CHARS:
        tail = chunks.pop()
        chunks[-1] = chunks[-1] + tail
    return chunks


def main():
    cues = parse_srt(SRC)
    assert len(cues) == 24, f"expected 24 cues, got {len(cues)}"
    fixed = []  # (start_ms, end_ms, text)
    per_seg = []
    for idx, start, end, text in cues:
        chunks = split_cue(text)
        per_seg.append(len(chunks))
        total_chars = sum(len(c) for c in chunks)
        assert total_chars == len(text), "char count changed during split"
        dur = end - start
        # subdivide proportionally to char count, chained in ms
        acc = 0
        bounds = [start]
        for c in chunks[:-1]:
            acc += len(c)
            bounds.append(start + round(dur * acc / total_chars))
        bounds.append(end)
        for j, c in enumerate(chunks):
            fixed.append((bounds[j], bounds[j + 1], c))
    with open(DST, "w", encoding="utf-8") as f:
        for i, (s, e, t) in enumerate(fixed, start=1):
            f.write(f"{i}\n{ms_to_srt_ts(s)} --> {ms_to_srt_ts(e)}\n{t}\n\n")
    lens = [len(t) for _, _, t in fixed]
    print(f"cues per segment: {per_seg}  (total segments 24)")
    print(f"total cues: {len(fixed)}")
    print(f"max chars/cue: {max(lens)}, min: {min(lens)}, mean: {sum(lens)/len(lens):.1f}")
    print(f"total duration: {ms_to_srt_ts(fixed[-1][1])}")
    # sanity: no gaps/overlaps, monotonic
    for (s1, e1, _), (s2, e2, _) in zip(fixed, fixed[1:]):
        assert e1 == s2 and s1 < e1, "gap/overlap in cue times"
    print("time chain OK: no gaps, no overlaps")
    for i, (s, e, t) in enumerate(fixed, start=1):
        print(f"{i:3d} {ms_to_srt_ts(s)} --> {ms_to_srt_ts(e)}  ({len(t):3d}ch) {t[:40]}...")


if __name__ == "__main__":
    main()
