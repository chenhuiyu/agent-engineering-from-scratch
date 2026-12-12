import unittest
from projects.runtime import run,Call,Finish,Tool
class RuntimeTest(unittest.TestCase):
    def test_rejection(self):
        called=[]
        tools={"x":Tool({"a":int},lambda a:called.append(a))}
        for action in (Call("unknown",{}),Call("x",{"a":True}),Call("x",{"a":1,"extra":2})):
            self.assertEqual(run(lambda g,t:action,tools,{})["status"],"rejected")
        self.assertEqual(called,[])
    def test_budget(self):
        self.assertEqual(run(lambda g,t:Call("x",{}),{"x":Tool({},lambda:1)},{},3)["status"],"budget_exhausted")
    def test_finish(self):
        self.assertEqual(run(lambda g,t:Finish("ok"),{},{}),{"status":"finished","answer":"ok","trace":[]})
