from .runtime import Call, Finish, Tool

def build():
    store={"language":(1,"en")}
    def read(key):return list(store[key])
    def update(key,version,value):
        current,_=store[key]
        if current!=version:raise ValueError("stale")
        store[key]=(current+1,value)
        return current+1
    tools={"read":Tool({"key":str},read),"update":Tool({"key":str,"version":int,"value":str},update)}
    def policy(goal,trace):
        if not trace:return Call("read",{"key":goal["key"]})
        if len(trace)==1:return Call("update",{"key":goal["key"],"version":trace[0]["result"][0],"value":goal["value"]})
        if len(trace)==2:return Call("read",{"key":goal["key"]})
        return Finish(trace[-1]["result"])
    return policy,tools,{"key":"language","value":"zh"}
