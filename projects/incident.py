from .runtime import Call, Finish, Tool

def build():
    def metrics(service):
        return {"latency_ms":800,"error_rate":.12} if service=="api" else {"latency_ms":20,"error_rate":0.}
    def runbook(kind):
        return {"overload":"Inspect queue depth and recent releases; consider rollback after approval.","healthy":"No incident action."}[kind]
    tools={"metrics":Tool({"service":str},metrics),"runbook":Tool({"kind":str},runbook)}
    def policy(goal,trace):
        if not trace:return Call("metrics",{"service":goal["service"]})
        if len(trace)==1:
            m=trace[-1]["result"]
            return Call("runbook",{"kind":"overload" if m["error_rate"]>.05 else "healthy"})
        return Finish({"recommendation":trace[-1]["result"],"mutated":False})
    return policy,tools,{"service":"api"}
