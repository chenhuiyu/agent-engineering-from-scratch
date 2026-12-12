def pack(required, optional, budget, cost):
    out = list(required)
    left = budget - sum(cost(x) for x in out)
    if left < 0: raise ValueError("mandatory context exceeds budget")
    for _, text in sorted(optional, key=lambda x: -x[0]):
        n = cost(text)
        if n <= left:
            out.append(text); left -= n
    return out
