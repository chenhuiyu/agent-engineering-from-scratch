import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_contract(self):
        import sqlite3
        with sqlite3.connect(':memory:') as db:
            assert consume(db,'e1',5)==5
            assert consume(db,'e1',5)==5
            assert consume(db,'e2',3)==8
            with self.assertRaises(ValueError): consume(db,'e1',6)
