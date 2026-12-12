def replay(events):
    status, results = "new", []
    for seq, e in enumerate(events, 1):
        if e["seq"] != seq:
            raise ValueError("invalid sequence")
        kind = e["kind"]
        if kind == "started" and status == "new":
            status = "running"
        elif kind == "tool_result" and status == "running":
            results.append(e["value"])
        elif kind == "finished" and status == "running":
            status = "finished"
        else:
            raise ValueError("invalid transition")
    return {"status": status, "results": results}
