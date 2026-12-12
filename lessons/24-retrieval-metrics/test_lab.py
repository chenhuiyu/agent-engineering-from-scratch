import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_contract(self):
        m=metrics(['a','b'],{'b':1,'c':1},2)
        assert m['recall']==.5 and m['rr']==.5 and 0<m['ndcg']<1
        assert metrics(['b','b','c'],{'b':2,'c':1},2)['ndcg']==1
        with self.assertRaises(ValueError): metrics([],{},2)
