def handoff(start, handlers, max_hops=4):
    seen, name = set(), start
    for _ in range(max_hops):
        if not isinstance(name,str) or name in seen or name not in handlers: raise RuntimeError("invalid handoff")
        seen.add(name)
        action = handlers[name]()
        if isinstance(action,dict) and set(action)=={"answer"} and isinstance(action["answer"],str): return action["answer"]
        if not isinstance(action,dict) or set(action)!={"next"}: raise RuntimeError("invalid response")
        name = action["next"]
    raise RuntimeError("hop budget")
