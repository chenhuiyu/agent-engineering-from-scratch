import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_contract(self):
        assert chunk('d','a b c d e',3,1)==[('d',0,3,'a b c'),('d',2,5,'c d e')]
        assert chunk('d','',3,1)==[]
        with self.assertRaises(ValueError): chunk('d','x',2,2)
