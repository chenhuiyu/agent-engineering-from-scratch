import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_patch(self):
        self.assertEqual(apply(["a","b","c"],[(1,["b"],["B","B2"]),(2,["c"],[])]),["a","B","B2"])
    def test_reject(self):
        for hunks in [[(0,["wrong"],[])],[(0,["a","b"],[]),(1,["b"],[])]]:
            with self.assertRaises(ValueError):apply(["a","b"],hunks)
