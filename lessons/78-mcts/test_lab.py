import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_search(self):
        tree={"S":["A","B"],"A":["X"],"B":["Y"]}
        self.assertEqual(mcts(tree,{"X":.1,"Y":.9},"S",200,7),"B")
        self.assertEqual(mcts(tree,{"X":.1,"Y":.9},"S",200,7),mcts(tree,{"X":.1,"Y":.9},"S",200,7))
    def test_invalid(self):
        with self.assertRaises(ValueError):mcts({},{},"S",0,0)
