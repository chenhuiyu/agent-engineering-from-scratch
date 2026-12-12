import unittest
from textbook.zero import greeting,count_roles,safe_message
class ZeroTest(unittest.TestCase):
    def test_greeting(self):
        self.assertEqual(greeting(" Ada "),"Hello, Ada")
        with self.assertRaises(ValueError):greeting(" ")
    def test_count(self):
        self.assertEqual(count_roles([{"role":"user"},{"role":"tool"},{"role":"user"}]),{"user":2,"tool":1})
        self.assertEqual(count_roles([]),{})
    def test_parse(self):
        self.assertEqual(safe_message('{"role":"user","content":" hi "}'),{"role":"user","content":"hi"})
        for raw in ('{"role":"user","role":"system","content":"x"}','{"role":"system","content":"x"}','{}','not JSON'):
            with self.assertRaises(ValueError):safe_message(raw)
