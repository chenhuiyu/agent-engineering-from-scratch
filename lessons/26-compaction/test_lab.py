import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_contract(self):
        events=[{'pinned':True,'key':'policy'},{'key':'x','v':1},{'key':'x','v':2},{'note':'raw'}]
        assert compact(events)==[events[0],events[2],events[3]]
        assert compact([])==[]
        assert compact(events)[0] is not events[0]
