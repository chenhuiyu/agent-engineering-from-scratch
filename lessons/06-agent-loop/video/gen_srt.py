#!/usr/bin/env python3
"""Generate subtitles.srt for v2 from segments2 texts + measured audio durations.

One cue per segment. Cue i starts at the cumulative duration of all previous
segments and ends at start + its own duration (matches the concat timeline,
where each slide shows for exactly its audio duration).
"""
import json
import os
import subprocess
import sys

OUT = os.path.dirname(os.path.abspath(__file__))

def ffprobe_dur(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", path],
        capture_output=True, text=True, check=True).stdout.strip()
    return float(out)

def srt_ts(seconds):
    ms = int(round(seconds * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 24
    durs = []
    for i in range(1, n + 1):
        d = ffprobe_dur(os.path.join(OUT, f"audio2-{i:02d}.mp3"))
        durs.append(d)
        print(f"audio2-{i:02d}: {d:.2f}s")
    total = sum(durs)
    print(f"TOTAL audio: {total:.2f}s = {total/60:.1f} min")

    cues = []
    t = 0.0
    for i, d in enumerate(durs, start=1):
        text = open(os.path.join(OUT, "segments2", f"seg-{i:02d}.txt"),
                    encoding="utf-8").read().strip()
        cues.append((t, t + d, text))
        t += d
    with open(os.path.join(OUT, "subtitles.srt"), "w", encoding="utf-8") as f:
        for idx, (start, end, text) in enumerate(cues, start=1):
            f.write(f"{idx}\n{srt_ts(start)} --> {srt_ts(end)}\n{text}\n\n")
    print(f"wrote subtitles.srt ({len(cues)} cues, total {srt_ts(total)})")
    with open(os.path.join(OUT, "durations2.json"), "w", encoding="utf-8") as f:
        json.dump({"durations": durs, "total": total}, f, indent=2)

if __name__ == "__main__":
    main()
