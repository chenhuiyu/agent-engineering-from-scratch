import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_contract(self):
        s={}; assert update(s,'a','lang',0,'en','turn1')==1
        assert update(s,'a','lang',1,'zh','turn2')==2
        with self.assertRaises(ValueError): update(s,'a','lang',1,'en','stale')
        assert update(s,'b','lang',0,'en','turn3')==1
