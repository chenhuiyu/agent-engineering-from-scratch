def metrics(rows, threshold):
    import math
    rows=list(rows)
    if not rows or not math.isfinite(threshold) or not 0 <= threshold <= 1:
        raise ValueError("invalid data or threshold")
    squared, accepted, errors = 0.0,0,0
    for p,y in rows:
        if type(y) is not bool or not math.isfinite(p) or not 0 <= p <= 1:
            raise ValueError("invalid observation")
        squared += (p-int(y))**2
        if p >= threshold:
            accepted += 1
            errors += int(not y)
    return squared/len(rows), accepted/len(rows), errors/accepted if accepted else None
