from .runtime import Call, Finish, Tool

def build(approval="Tue 10"):
    events=[]
    def available():return ["Tue 10","Wed 14"]
    def book(slot):
        if slot!=approval or slot not in available():raise PermissionError("not approved")
        if slot not in events:events.append(slot)
        return {"event":slot}
    tools={"available":Tool({},available),"book":Tool({"slot":str},book)}
    def policy(goal,trace):
        if not trace:return Call("available",{})
        if len(trace)==1:return Call("book",{"slot":goal["slot"]}) if goal["slot"] in trace[-1]["result"] else Finish(None)
        return Finish(trace[-1]["result"])
    return policy,tools,{"slot":"Tue 10"}
