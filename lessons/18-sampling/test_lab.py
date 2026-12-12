import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_contract(self):
        assert abs(distribution([1000,1001])[1]-.7310585786)<1e-8
        assert distribution([5,5])==[.5,.5]
        assert distribution([0,1],.1)[1]>.99
        for x,t in [([],1),([1],0),([float('nan')],1)]:
            with self.assertRaises(ValueError): distribution(x,t)
