import math

def summarize(spans):
    spans = list(spans)
    durations = sorted(s["duration_ms"] for s in spans)
    if any(not math.isfinite(d) or d < 0 for d in durations): raise ValueError("invalid duration")
    n = len(durations)
    return {"count":n,"errors":sum(not s["ok"] for s in spans),"p95_ms":durations[math.ceil(.95*n)-1] if n else None}
