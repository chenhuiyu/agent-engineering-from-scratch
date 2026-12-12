import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_contract(self):
        assert grade([('approval','x'),('write','x'),('final','ok')],['x'])
        assert not grade([('final','ok')],['x'])
        assert not grade([('write','x'),('approval','x')],['x'])
        assert not grade([('approval','x'),('write','x'),('approval','x'),('write','x')],['x','x'])
