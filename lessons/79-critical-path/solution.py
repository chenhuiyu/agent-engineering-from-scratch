def critical_path(durations,deps):
    from graphlib import TopologicalSorter,CycleError
    import math
    if set(deps)-set(durations) or any(p not in durations for ps in deps.values() for p in ps) or any(not math.isfinite(d) or d<0 for d in durations.values()):
        raise ValueError("invalid DAG")
    try:order=list(TopologicalSorter({v:deps.get(v,()) for v in durations}).static_order())
    except CycleError as e:raise ValueError("cycle") from e
    done={}
    for v in order:done[v]=durations[v]+max((done[p] for p in deps.get(v,())),default=0)
    return done
