import copy
def execute(steps,state):
    names=[n for n,_ in steps]
    if len(set(names))!=len(names): raise ValueError('duplicate step')
    if list(state)!=names[:len(state)]: raise ValueError('invalid checkpoint prefix')
    for name,fn in steps:
        if name not in state: state[name]=fn(copy.deepcopy(state))
    return copy.deepcopy(state)
