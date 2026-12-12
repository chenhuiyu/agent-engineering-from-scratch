import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_exact(self):
        self.assertEqual(mcnemar([False]*4,[True]*4),(0,4,.125))
        self.assertEqual(mcnemar([True],[True]),(0,0,1.))
        self.assertEqual(mcnemar([True,False],[False,True]),(1,1,1.))
    def test_invalid(self):
        with self.assertRaises(ValueError):mcnemar([],[])
