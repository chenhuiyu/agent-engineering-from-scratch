import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_contract(self):
        assert delay(2,5,.5)==1
        assert delay(0,.2,1) is None
        assert delay(10000,20,.5)==4
        with self.assertRaises(ValueError): delay(-1,2,.2)
