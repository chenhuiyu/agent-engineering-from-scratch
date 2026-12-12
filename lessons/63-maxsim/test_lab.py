import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_scores(self):
        self.assertEqual(maxsim([[1,0],[0,1]],[[1,0],[0,1],[-1,0]]),2)
        self.assertEqual(maxsim([[1]], [[-1],[-2]]),-1)
    def test_bad(self):
        with self.assertRaises(ValueError):
            maxsim([[1,0]],[[1]])
