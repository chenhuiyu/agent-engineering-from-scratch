def allowed(intent, proposal, owned, approvals):
    if not isinstance(proposal, dict) or set(proposal) != {"action","resource","value"}:
        return False
    action, resource, value = (proposal[k] for k in ("action","resource","value"))
    if not all(isinstance(x,str) for x in (action,resource,value)):
        return False
    if action not in {"read","write"} or action not in intent or resource not in owned:
        return False
    if action == "read":
        return value == ""
    return (action,resource,value) in approvals
