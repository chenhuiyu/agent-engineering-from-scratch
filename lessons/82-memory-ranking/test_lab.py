import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_recency(self):
        rows=[("old",1,.5,10),("new",1,.5,0)]
        self.assertEqual(rank(rows,10,[1,1,1]),["new","old"])
        self.assertEqual(rank(rows,10,[1,1,0]),["new","old"])
    def test_bad(self):
        with self.assertRaises(ValueError):rank([],0,[1,1,1])
