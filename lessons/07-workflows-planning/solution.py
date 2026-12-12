def order_tasks(graph):
    pending = {name: set(deps) for name, deps in graph.items()}
    if any(not deps <= pending.keys() for deps in pending.values()):
        raise ValueError("unknown dependency")
    done, order = set(), []
    while pending:
        ready = sorted(name for name,deps in pending.items() if deps <= done)
        if not ready: raise ValueError("cycle")
        name = ready[0]
        del pending[name]; done.add(name); order.append(name)
    return order
