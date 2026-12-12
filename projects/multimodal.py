from .runtime import Call, Finish, Tool

def build():
    records={"i1":("image","blue bicycle"),"a1":("audio","delivery at noon"),"t1":("text","order received")}
    def inspect(source):return records[source][0]
    def evidence(source,modality):
        kind,value=records[source]
        if kind!=modality:raise ValueError("wrong modality")
        return {"source":source,"modality":kind,"evidence":value}
    tools={"inspect":Tool({"source":str},inspect),"evidence":Tool({"source":str,"modality":str},evidence)}
    def policy(goal,trace):
        if not trace:return Call("inspect",{"source":goal["source"]})
        if len(trace)==1:return Call("evidence",{"source":goal["source"],"modality":trace[-1]["result"]})
        return Finish(trace[-1]["result"])
    return policy,tools,{"source":"i1"}
