import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_contract(self):
        b=Budget(100); assert b.reserve('a',60) and not b.reserve('b',60)
        b.settle('a',30); assert b.reserve('b',60)
        with self.assertRaises(ValueError): b.settle('b',61)
        with self.assertRaises(ValueError): b.reserve('a',1)
        b.settle('b',60); assert b.spent==90
