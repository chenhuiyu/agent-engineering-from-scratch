import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_budget(self):
        self.assertEqual(select([("a",.2),("b",.9)],1),("a",.2))
        self.assertEqual(select([("a",.2),("b",.9)],2),("b",.9))
        self.assertIsNone(select([],1))
    def test_tie(self):
        self.assertEqual(select([("a",1),("b",1)],2),("a",1))
