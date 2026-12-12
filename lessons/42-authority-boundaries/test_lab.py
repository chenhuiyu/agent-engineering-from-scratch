import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_authority(self):
        owned={"order/1"}
        intent={"read","write"}
        approvals={("write","order/1","address-A")}
        p={"action":"write","resource":"order/1","value":"address-A"}
        self.assertTrue(allowed(intent,p,owned,approvals))
        self.assertFalse(allowed({"read"},p,owned,approvals))
        self.assertFalse(allowed(intent,dict(p,value="address-B"),owned,approvals))
        self.assertFalse(allowed(intent,dict(p,resource="order/2"),owned,approvals))

    def test_malformed_and_read(self):
        p={"action":"read","resource":"order/1","value":""}
        self.assertTrue(allowed({"read"},p,{"order/1"},set()))
        for bad in (dict(p,approval=True),dict(p,value=[]),dict(p,value="secret"),{"action":"read"}):
            self.assertFalse(allowed({"read"},bad,{"order/1"},set()))
