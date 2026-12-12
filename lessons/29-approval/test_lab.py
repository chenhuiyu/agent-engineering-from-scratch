import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_contract(self):
        r={'actor':'a','action':'change','args':{'id':1},'nonce':'n','expires':10}; used=set()
        assert not accept(r,'b','change',{'id':1},1,used)
        assert not accept(r,'a','change',{'id':2},1,used)
        assert not accept(r,'a','change',{'id':1},10,used)
        assert accept(r,'a','change',{'id':1},1,used)
        assert not accept(r,'a','change',{'id':1},1,used)
