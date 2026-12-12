import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_diversity(self):
        rel={"a":1,"b":.9,"c":.7};sim={frozenset(("a","b")):1}
        self.assertEqual(mmr(rel,sim,2,.5),["a","c"])
        self.assertEqual(mmr(rel,sim,2,1),["a","b"])
    def test_empty(self):
        self.assertEqual(mmr({}, {}, 5,.5),[])
