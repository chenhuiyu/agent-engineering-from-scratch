import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_burn(self):
        a,r,b=budget(1000,20,.99)
        self.assertAlmostEqual(a,10);self.assertAlmostEqual(r,-10);self.assertAlmostEqual(b,2)
        self.assertEqual(budget(0,0,.99),(0,0,None))
    def test_invalid(self):
        with self.assertRaises(ValueError):budget(1,2,.99)
