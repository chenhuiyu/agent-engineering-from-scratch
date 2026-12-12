import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_contract(self):
        assert rank('sku123',{'a':'generic item','b':'sku123'},1)==['b']
        assert rank('x',{'b':'','a':''},2)==['a','b']
        assert rank('x',{},2)==[]
        with self.assertRaises(ValueError): rank('x',{},-1)
