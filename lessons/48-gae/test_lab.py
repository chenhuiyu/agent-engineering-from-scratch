import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_gae(self):
        a=gae([1,2],[.5,1,9],[False,True],.9,.5)
        self.assertAlmostEqual(a[0],1.85)
        self.assertAlmostEqual(a[1],1)
        self.assertAlmostEqual(gae([1,2],[.5,1,9],[False,True],.9,0)[0],1.4)
    def test_terminal(self):
        self.assertEqual(gae([1,5],[0,0,0],[True,True],1,1),[1,5])
        with self.assertRaises(ValueError):
            gae([1],[0],[False],1,1)
