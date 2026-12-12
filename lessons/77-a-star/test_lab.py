import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_reopen(self):
        graph={"S":[("A",4),("B",1)],"B":[("A",1)],"A":[("G",1)]}
        self.assertEqual(astar(graph,"S","G",{"B":2,"A":1}),(3,("S","B","A","G")))
        self.assertIsNone(astar({},"S","G",{}))
    def test_invalid(self):
        with self.assertRaises(ValueError):astar({"S":[("G",-1)]},"S","G",{})
