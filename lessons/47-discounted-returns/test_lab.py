import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_terminal(self):
        self.assertEqual(returns([1,2,3],[False,True,False],.5,4),[2,2,5])
        self.assertEqual(returns([1],[True],.9,100),[1])
    def test_edges(self):
        self.assertEqual(returns([],[],1),[])
        with self.assertRaises(ValueError):
            returns([1],[],.9)
