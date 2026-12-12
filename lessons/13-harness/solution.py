def apply(db, op_id, delta):
    with db:
        db.execute("CREATE TABLE IF NOT EXISTS operations(id TEXT PRIMARY KEY, delta INTEGER NOT NULL)")
        db.execute("CREATE TABLE IF NOT EXISTS balance(id INTEGER PRIMARY KEY, points INTEGER NOT NULL)")
        db.execute("INSERT OR IGNORE INTO balance VALUES(1,0)")
        cur = db.execute("INSERT OR IGNORE INTO operations VALUES(?,?)",(op_id,delta))
        if cur.rowcount == 1:
            db.execute("UPDATE balance SET points=points+? WHERE id=1",(delta,))
        else:
            prior = db.execute("SELECT delta FROM operations WHERE id=?",(op_id,)).fetchone()[0]
            if prior != delta: raise ValueError("idempotency conflict")
        return db.execute("SELECT points FROM balance WHERE id=1").fetchone()[0]
