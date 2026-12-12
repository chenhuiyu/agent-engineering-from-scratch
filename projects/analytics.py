from .runtime import Call, Finish, Tool

def build():
    def definition(metric):
        if metric!="success_rate":raise ValueError("unknown metric")
        return {"numerator":"success","denominator":"total"}
    def query(segment):
        return {"all":[(1,2),(9,10)],"empty":[]} [segment]
    def compute(rows):
        n=sum(x[0] for x in rows);d=sum(x[1] for x in rows)
        return {"value":n/d if d else None,"numerator":n,"denominator":d}
    tools={"definition":Tool({"metric":str},definition),"query":Tool({"segment":str},query),"compute":Tool({"rows":list},compute)}
    def policy(goal,trace):
        if not trace:return Call("definition",{"metric":goal["metric"]})
        if len(trace)==1:return Call("query",{"segment":goal["segment"]})
        if len(trace)==2:return Call("compute",{"rows":trace[-1]["result"]})
        return Finish(trace[-1]["result"])
    return policy,tools,{"metric":"success_rate","segment":"all"}
