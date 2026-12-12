def compact(events):
    seen=set(); kept=[]
    for e in reversed(events):
        k=e.get('key')
        if e.get('pinned') or k is None: kept.append(e.copy())
        elif k not in seen: seen.add(k); kept.append(e.copy())
    return list(reversed(kept))
