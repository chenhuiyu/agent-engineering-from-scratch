def value_iteration(mdp,gamma,steps):
    import math
    if not 0<=gamma<1 or type(steps) is not int or steps<0:raise ValueError("invalid settings")
    for actions in mdp.values():
        for transitions in actions.values():
            if not transitions or not math.isclose(sum(p for p,_,_ in transitions),1,abs_tol=1e-9) or any(not math.isfinite(p) or p<0 or s not in mdp or not math.isfinite(r) for p,s,r in transitions):
                raise ValueError("invalid transition")
    values={s:0. for s in mdp}
    for _ in range(steps):
        values={s:max((sum(p*(r+gamma*values[t]) for p,t,r in tr) for tr in actions.values()),default=0.) for s,actions in mdp.items()}
    return values
