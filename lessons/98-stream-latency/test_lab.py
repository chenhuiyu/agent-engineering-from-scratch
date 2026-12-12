import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_metrics(self):
        f,g,t=latency(0,[.5,.7,1]);self.assertEqual(f,.5);self.assertAlmostEqual(g,.25);self.assertEqual(t,3)
        self.assertEqual(latency(0,[0]),(0,None,None))
        self.assertEqual(latency(0,[]),(None,None,None))
    def test_order(self):
        with self.assertRaises(ValueError):latency(0,[2,1])
