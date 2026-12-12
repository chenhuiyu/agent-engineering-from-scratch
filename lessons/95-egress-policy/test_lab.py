import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_origin(self):
        h={"api.example.com"}
        self.assertTrue(allowed("https://api.example.com/v1",h))
        for u in ["http://api.example.com","https://api.example.com.evil.test","https://evil.test@api.example.com","https://api.example.com:80","https://api.example.com:bad"]:
            self.assertFalse(allowed(u,h))
    def test_exact(self):
        self.assertFalse(allowed("https://api.example.com./",{"api.example.com"}))
