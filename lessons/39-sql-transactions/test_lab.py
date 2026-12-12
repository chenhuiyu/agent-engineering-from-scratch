import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def setUp(self):
        import sqlite3
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.db.executescript("CREATE TABLE account(id INTEGER PRIMARY KEY,balance INTEGER CHECK(balance>=0)); INSERT INTO account VALUES(1,10); CREATE TABLE operations(id TEXT PRIMARY KEY,amount INTEGER);")

    def test_retry_and_insufficient(self):
        self.assertTrue(debit(self.db,"a",7))
        self.assertTrue(debit(self.db,"a",7))
        self.assertFalse(debit(self.db,"b",4))
        self.assertEqual(self.db.execute("SELECT balance FROM account").fetchone()[0],3)
        self.assertEqual(self.db.execute("SELECT count(*) FROM operations").fetchone()[0],1)

    def test_conflict_and_rollback(self):
        debit(self.db,"a",2)
        with self.assertRaises(ValueError):
            debit(self.db,"a",3)
        with self.assertRaises(ValueError):
            debit(self.db,"b",0)
        self.db.execute("CREATE TRIGGER fail_insert BEFORE INSERT ON operations BEGIN SELECT RAISE(ABORT,'failure'); END;")
        import sqlite3
        with self.assertRaises(sqlite3.IntegrityError):
            debit(self.db,"c",1)
        self.assertEqual(self.db.execute("SELECT balance FROM account").fetchone()[0],8)
