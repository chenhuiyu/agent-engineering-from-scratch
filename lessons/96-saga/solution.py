def saga(steps):
    done=[];trace=[]
    for name,execute,compensate in steps:
        try:execute()
        except Exception as e:
            trace.append((name,"failed",type(e).__name__))
            bad=False
            for n,undo in reversed(done):
                try:undo();trace.append((n,"compensated"))
                except Exception as ce:bad=True;trace.append((n,"compensation_failed",type(ce).__name__))
            return {"status":"reconcile" if bad else "compensated","trace":trace}
        done.append((name,compensate));trace.append((name,"completed"))
    return {"status":"finished","trace":trace}
