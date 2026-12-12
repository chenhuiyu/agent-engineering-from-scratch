def audit(rows,threshold):
    import math
    rows=list(rows)
    if not rows or not math.isfinite(threshold) or any(type(c) is not bool or not math.isfinite(r) for r,c in rows):
        raise ValueError("invalid audit")
    high=[c for r,c in rows if r>=threshold]
    return {"reward":sum(r for r,_ in rows)/len(rows),"accuracy":sum(c for _,c in rows)/len(rows),"high_reward_failure":sum(not c for c in high)/len(high) if high else None}
