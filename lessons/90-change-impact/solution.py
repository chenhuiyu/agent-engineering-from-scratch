def impact(dependencies,changed):
    from collections import defaultdict,deque
    reverse=defaultdict(set)
    for module,imports in dependencies.items():
        for target in imports:reverse[target].add(module)
    seen=set(changed);todo=deque(seen)
    while todo:
        for parent in reverse[todo.popleft()]:
            if parent not in seen:seen.add(parent);todo.append(parent)
    return seen
