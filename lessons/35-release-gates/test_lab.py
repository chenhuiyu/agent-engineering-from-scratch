import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_contract(self):
        assert gate(500,.95,.9,100,1)=='rollback'
        assert gate(20,1,.9,100,0)=='hold'
        assert gate(200,.9,.92,2000,0)=='promote'
        assert gate(200,.8,.9,100,0)=='rollback'
        assert gate(200,.95,.9,2001,0)=='rollback'
