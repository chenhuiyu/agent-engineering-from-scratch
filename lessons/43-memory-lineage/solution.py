def affected(edges, targets):
    from collections import defaultdict, deque
    children = defaultdict(set)
    for source, dependent in edges:
        children[source].add(dependent)
    seen = set(targets)
    pending = deque(seen)
    while pending:
        node = pending.popleft()
        for child in children[node]:
            if child not in seen:
                seen.add(child)
                pending.append(child)
    return seen
