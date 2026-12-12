import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_language(self):
        s=[[1,2],[1,3],[1]]
        self.assertEqual(allowed_next(s,[1]),{2,3,-1})
        self.assertEqual(allowed_next(s,[1,2]),{-1})
        self.assertEqual(allowed_next(s,[4]),set())
        self.assertEqual(allowed_next([[]],[]),{-1})
    def test_invalid(self):
        with self.assertRaises(ValueError):
            allowed_next([[1,-1]],[])
