import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_convergence(self):
        v=value_iteration({"s":{"a":[(1,"s",1)]},"end":{}},.5,40)
        self.assertAlmostEqual(v["s"],2);self.assertEqual(v["end"],0)
    def test_action(self):
        self.assertEqual(value_iteration({"s":{"a":[(.5,"e",2),(.5,"e",0)],"b":[(1,"e",.5)]},"e":{}},.9,1)["s"],1)
