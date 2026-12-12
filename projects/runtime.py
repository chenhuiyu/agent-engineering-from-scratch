"""Bounded synchronous runtime with explicit tool contracts and recorded results.
Policies and tools here are trusted teaching code; no arbitrary model-generated code runs.
"""
from dataclasses import dataclass
from collections.abc import Callable
from copy import deepcopy

@dataclass(frozen=True)
class Call:
    name: str
    args: dict

@dataclass(frozen=True)
class Finish:
    answer: object

@dataclass(frozen=True)
class Tool:
    fields: dict
    execute: Callable

def run(policy, tools, goal, max_steps=8):
    if type(max_steps) is not int or max_steps<1:
        raise ValueError("invalid step budget")
    trace=[]
    for _ in range(max_steps):
        action=policy(deepcopy(goal),deepcopy(trace))
        if isinstance(action,Finish):
            return {"status":"finished","answer":deepcopy(action.answer),"trace":trace}
        if not isinstance(action,Call) or action.name not in tools or not isinstance(action.args,dict):
            return {"status":"rejected","answer":None,"trace":trace}
        tool=tools[action.name]
        if set(action.args)!=set(tool.fields) or any(type(action.args[k]) is not t for k,t in tool.fields.items()):
            return {"status":"rejected","answer":None,"trace":trace}
        try:
            result=tool.execute(**deepcopy(action.args))
        except (ValueError,KeyError,PermissionError) as exc:
            trace.append({"tool":action.name,"args":deepcopy(action.args),"error":type(exc).__name__})
            return {"status":"tool_error","answer":None,"trace":trace}
        trace.append({"tool":action.name,"args":deepcopy(action.args),"result":deepcopy(result)})
    return {"status":"budget_exhausted","answer":None,"trace":trace}
