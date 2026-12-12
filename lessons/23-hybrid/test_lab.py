import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_contract(self):
        assert fuse([['a','b'],['c','b']],3)==['b','a','c']
        assert fuse([['a','a','b'],['b']],2)==['b','a']
        assert fuse([],3)==[]
