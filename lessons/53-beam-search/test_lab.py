import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_counterexample(self):
        tree={"S":[("A",4),("B",3)],"A":[("X",0)],"B":[("Y",10)]}
        self.assertEqual(search(tree,"S",1,2),(4,("S","A","X")))
        self.assertEqual(search(tree,"S",2,2),(13,("S","B","Y")))
    def test_edges(self):
        self.assertIsNone(search({},"S",1,1))
        self.assertEqual(search({},"S",1,0),(0,("S",)))
