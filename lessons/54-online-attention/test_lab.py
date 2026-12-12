import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_reference(self):
        import math
        s=[1000,999,1001];v=[[2,1],[4,-1],[3,7]]
        w=[math.exp(x-max(s)) for x in s]
        expected=[sum(a*b[j] for a,b in zip(w,v))/sum(w) for j in range(2)]
        for a,b in zip(attention(zip(s,v)),expected):
            self.assertAlmostEqual(a,b)
        self.assertEqual(attention([(1000,[2]),(1000,[4])]),[3])
    def test_empty(self):
        with self.assertRaises(ValueError):
            attention([])
