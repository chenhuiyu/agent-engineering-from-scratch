from .runtime import Call, Finish, Tool

import json
def build():
    records={"ok":'{"quantity":2,"unit_cents":350,"total_cents":700}',"bad":'{"quantity":2,"unit_cents":350,"total_cents":500}'}
    def read(doc):return records[doc]
    def validate(text):
        d=json.loads(text)
        fields={"quantity","unit_cents","total_cents"}
        if type(d) is not dict or set(d)!=fields or any(type(v) is not int or v<0 for v in d.values()):
            raise ValueError("invalid schema")
        if d["quantity"]*d["unit_cents"]!=d["total_cents"]:raise ValueError("inconsistent total")
        return d
    tools={"read":Tool({"doc":str},read),"validate":Tool({"text":str},validate)}
    def policy(goal,trace):
        if not trace:return Call("read",{"doc":goal["doc"]})
        if len(trace)==1:return Call("validate",{"text":trace[-1]["result"]})
        return Finish({"fields":trace[-1]["result"],"source":goal["doc"]})
    return policy,tools,{"doc":"ok"}
