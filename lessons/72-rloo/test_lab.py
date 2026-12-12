import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_values(self):
        self.assertEqual(rloo([0,1,2]),[-1.5,0,1.5])
        self.assertEqual(rloo([4,4]),[0,0])
        self.assertEqual(sum(rloo([1,2,4])),0)
    def test_single(self):
        with self.assertRaises(ValueError):rloo([1])
