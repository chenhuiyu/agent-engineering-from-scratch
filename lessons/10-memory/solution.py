import sqlite3

class Memory:
    def __init__(self, path=":memory:"):
        self.db = sqlite3.connect(path)
        self.db.execute("CREATE TABLE IF NOT EXISTS facts(user TEXT, key TEXT, value TEXT, PRIMARY KEY(user,key))")
    def put(self,user,key,value):
        with self.db:
            self.db.execute("INSERT INTO facts VALUES(?,?,?) ON CONFLICT(user,key) DO UPDATE SET value=excluded.value",(user,key,value))
    def get(self,user,key):
        row = self.db.execute("SELECT value FROM facts WHERE user=? AND key=?",(user,key)).fetchone()
        return row[0] if row else None
    def delete(self,user,key):
        with self.db: self.db.execute("DELETE FROM facts WHERE user=? AND key=?",(user,key))
    def close(self): self.db.close()
