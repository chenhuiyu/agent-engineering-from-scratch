from .runtime import Call, Finish, Tool

import sqlite3
def build(db=None):
    db=db if db is not None else sqlite3.connect(":memory:")
    db.execute("CREATE TABLE IF NOT EXISTS steps(id TEXT PRIMARY KEY,value INTEGER)")
    db.commit()
    def completed():
        return dict(db.execute("SELECT id,value FROM steps"))
    def execute(step):
        if step not in {"extract","validate"}:raise ValueError("unknown step")
        with db:
            db.execute("INSERT OR IGNORE INTO steps VALUES (?,?)",(step,{"extract":7,"validate":1}[step]))
        return completed()
    tools={"completed":Tool({},completed),"execute":Tool({"step":str},execute)}
    def policy(goal,trace):
        if not trace:return Call("completed",{})
        state=trace[-1]["result"]
        for step in ("extract","validate"):
            if step not in state:return Call("execute",{"step":step})
        return Finish(state)
    return policy,tools,{}
