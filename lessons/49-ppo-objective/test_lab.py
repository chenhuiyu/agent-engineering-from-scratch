import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_signs(self):
        self.assertAlmostEqual(objective(1.5,2,.2),2.4)
        self.assertAlmostEqual(objective(.5,-2,.2),-1.6)
        self.assertAlmostEqual(objective(.5,2,.2),1)
        self.assertAlmostEqual(objective(1.5,-2,.2),-3)
    def test_invalid(self):
        with self.assertRaises(ValueError):
            objective(-1,1,.2)
