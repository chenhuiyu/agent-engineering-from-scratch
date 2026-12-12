import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_contract(self):
        docs={'a':'Policy: 30 days','b':'Policy: 10 days'}
        assert verify([('a','30 days')],docs)
        assert not verify([('a','10 days')],docs)
        assert not verify([('missing','30 days')],docs)
        assert not verify([],docs) and not verify([('a',' ')],docs)
