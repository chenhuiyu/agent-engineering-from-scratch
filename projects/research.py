from .runtime import Call, Finish, Tool

def build():
    docs={"p1":"A trial reported lower latency with caching.","p2":"A trial reported no accuracy change."}
    def search(query):
        words=set(query.lower().split())
        return [k for k,v in sorted(docs.items()) if words&set(v.lower().strip(".").split())]
    def read(source):
        return docs[source]
    tools={"search":Tool({"query":str},search),"read":Tool({"source":str},read)}
    def policy(goal,trace):
        if not trace:return Call("search",{"query":goal["query"]})
        if len(trace)==1:
            hits=trace[0]["result"]
            return Call("read",{"source":hits[0]}) if hits else Finish({"abstain":True})
        return Finish({"source":trace[1]["args"]["source"],"quote":trace[1]["result"]})
    return policy,tools,{"query":"caching"}
