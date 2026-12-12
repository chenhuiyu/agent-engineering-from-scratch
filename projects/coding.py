from .runtime import Call, Finish, Tool

import ast,hashlib
def build():
    source="def total(x):\n    return x + 1\n"
    def index():
        return [n.name for n in ast.parse(source).body if isinstance(n,ast.FunctionDef)]
    def read(name):
        if name not in index():raise ValueError("unknown symbol")
        return {"source":source,"sha":hashlib.sha256(source.encode()).hexdigest()}
    def propose(sha,old,new):
        if hashlib.sha256(source.encode()).hexdigest()!=sha or not old or source.count(old)!=1:
            raise ValueError("stale or ambiguous")
        candidate=source.replace(old,new,1)
        try:ast.parse(candidate)
        except SyntaxError as exc:raise ValueError("invalid syntax") from exc
        return candidate
    tools={"index":Tool({},index),"read":Tool({"name":str},read),"propose":Tool({"sha":str,"old":str,"new":str},propose)}
    def policy(goal,trace):
        if not trace:return Call("index",{})
        if len(trace)==1:
            return Call("read",{"name":goal["symbol"]}) if goal["symbol"] in trace[0]["result"] else Finish(None)
        if len(trace)==2:return Call("propose",{"sha":trace[-1]["result"]["sha"],"old":goal["old"],"new":goal["new"]})
        return Finish(trace[-1]["result"])
    return policy,tools,{"symbol":"total","old":"x + 1","new":"x + 2"}
