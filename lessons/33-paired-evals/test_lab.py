import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_contract(self):
        assert bootstrap([0,0],[1,1])==(1,(1,1))
        assert bootstrap([0,1],[0,1])==(0,(0,0))
        a=bootstrap([0,1,0],[1,1,0],100,42); assert a==bootstrap([0,1,0],[1,1,0],100,42) and a[0]==1/3
        with self.assertRaises(ValueError): bootstrap([],[])
