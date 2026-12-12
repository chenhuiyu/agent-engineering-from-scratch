"""Local support agent with an injected decision function; no actual LLM or network."""
from dataclasses import dataclass
from copy import deepcopy
from time import monotonic

ORDERS = {"A100":{"owner":"alice","status":"shipped"},"B200":{"owner":"bob","status":"processing"}}

@dataclass
class Outcome:
    answer: str
    trace: list

class Runtime:
    def __init__(self, orders=None, max_steps=4):
        self.orders = deepcopy(ORDERS if orders is None else orders)
        self.max_steps = max_steps
    def lookup(self, actor, args):
        if not isinstance(args,dict) or set(args)!={"order_id"} or not isinstance(args["order_id"],str):
            return {"ok":False,"error":"invalid_arguments"}
        order = self.orders.get(args["order_id"])
        if not order or order["owner"] != actor:
            return {"ok":False,"error":"order_unavailable"}
        return {"ok":True,"status":order["status"]}
    def run(self, actor, question, decide):
        if not isinstance(actor,str) or not actor: raise ValueError("authenticated actor required")
        history,trace = [],[]
        for step in range(self.max_steps):
            t=monotonic(); action=decide(question,deepcopy(history))
            trace.append({"step":step,"type":"decision","duration_ms":(monotonic()-t)*1000})
            if isinstance(action,dict) and set(action)=={"final"} and isinstance(action["final"],str):
                return Outcome(action["final"],trace)
            if not isinstance(action,dict) or set(action)!={"tool","args"} or not isinstance(action["tool"],str):
                return Outcome("Unable to process this request.",trace)
            t=monotonic()
            result=self.lookup(actor,action["args"]) if action["tool"]=="lookup_order" else {"ok":False,"error":"tool_not_allowed"}
            history.append({"action":action,"result":result})
            trace.append({"step":step,"type":"tool","name":action["tool"] if action["tool"]=="lookup_order" else "blocked","ok":result["ok"],"duration_ms":(monotonic()-t)*1000})
        return Outcome("I could not complete this request within the step limit.",trace)

def simulated_model(question,history):
    """Deterministic policy for reproducible examples, not model intelligence."""
    if history:
        r=history[-1]["result"]
        return {"final":f"Your order is {r['status']}." if r["ok"] else "I could not find an order available to you."}
    import re
    match=re.search(r"\b[A-Z]\d{3}\b",question.upper())
    if match: return {"tool":"lookup_order","args":{"order_id":match.group()}}
    return {"final":"Please provide your order ID."}
