import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_contract(self):
        s={}; calls=[]
        def first(_): calls.append(1); return 7
        def fail(_): raise RuntimeError('crash')
        with self.assertRaises(RuntimeError): execute([('a',first),('b',fail)],s)
        assert s=={'a':7}
        assert execute([('a',first),('b',lambda x:x['a']+1)],s)=={'a':7,'b':8}
        assert calls==[1]
        with self.assertRaises(ValueError): execute([('a',first)],{'b':2})
