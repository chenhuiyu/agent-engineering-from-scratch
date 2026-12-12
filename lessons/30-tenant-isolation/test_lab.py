import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_contract(self):
        docs=[{'id':'secret','owner':'b','score':99},{'id':'mine','owner':'a','score':1},{'id':'pub','public':True,'score':2}]
        assert retrieve('a',docs,2)==['pub','mine']
        assert retrieve('b',docs,1)==['secret']
        with self.assertRaises(ValueError): retrieve('',docs,1)
