def consume(db,event_id,delta):
    with db:
        db.execute('CREATE TABLE IF NOT EXISTS received(id TEXT PRIMARY KEY, delta INTEGER)')
        db.execute('CREATE TABLE IF NOT EXISTS total(id INTEGER PRIMARY KEY, value INTEGER)')
        db.execute('INSERT OR IGNORE INTO total VALUES(1,0)')
        cur=db.execute('INSERT OR IGNORE INTO received VALUES(?,?)',(event_id,delta))
        if cur.rowcount: db.execute('UPDATE total SET value=value+? WHERE id=1',(delta,))
        elif db.execute('SELECT delta FROM received WHERE id=?',(event_id,)).fetchone()[0]!=delta: raise ValueError('conflict')
        return db.execute('SELECT value FROM total WHERE id=1').fetchone()[0]
