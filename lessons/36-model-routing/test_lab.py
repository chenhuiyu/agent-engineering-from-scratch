import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_contract(self):
        a={'id':'a','quality':.8,'cost':1,'latency':1}; b={'id':'b','quality':.9,'cost':2,'latency':2}; c={'id':'c','quality':.7,'cost':3,'latency':3}
        assert frontier([a,b,c])==['a','b']
        assert frontier([])==[]
        assert frontier([a,dict(a,id='d')])==['a','d']
