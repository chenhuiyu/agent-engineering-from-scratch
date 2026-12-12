import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_vote(self):
        self.assertEqual(vote(["2"," 2 ","3",None]),("2",.5,1))
        self.assertEqual(vote(["b","A"]),("a",.5,0))
        self.assertEqual(vote([None]),(None,0,1))
    def test_empty(self):
        with self.assertRaises(ValueError):vote([])
