import copy

def run(model, tool, max_steps=5):
    events = []
    for _ in range(max_steps):
        action = model(copy.deepcopy(events))
        if not isinstance(action, dict): raise RuntimeError("invalid action")
        if set(action) == {"final"} and isinstance(action["final"], str):
            return action["final"], events
        if set(action) != {"tool", "args"} or not isinstance(action["tool"], str) or not isinstance(action["args"], dict):
            raise RuntimeError("invalid action")
        result = tool(action["tool"], action["args"])
        events.append({"action": action, "result": result})
    raise RuntimeError("step budget exhausted")
