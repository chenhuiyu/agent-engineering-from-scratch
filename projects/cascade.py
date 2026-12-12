from .runtime import Call, Finish, Tool

def build():
    def cheap(query):
        return {"answer":"unknown","confidence":.2} if query=="hard" else {"answer":"ok","confidence":.95}
    def strong(query):
        return {"answer":"verified fixture","confidence":.99}
    tools={"cheap":Tool({"query":str},cheap),"strong":Tool({"query":str},strong)}
    def policy(goal,trace):
        if not trace:return Call("cheap",{"query":goal["query"]})
        if len(trace)==1 and trace[-1]["result"]["confidence"]<.8:return Call("strong",{"query":goal["query"]})
        return Finish(trace[-1]["result"]["answer"])
    return policy,tools,{"query":"hard"}
