import unittest
from benchmarks.scifact import Index,metrics,evaluate,paired_ci
class RetrievalTest(unittest.TestCase):
    def test_rank(self):
        idx=Index({"b":("","other"),"a":("cat","cat cat"),"c":("","cat dog")})
        self.assertEqual(idx.rank("cat","overlap",k=3),["a","c","b"])
        self.assertEqual(idx.rank("unknown",k=2),["a","b"])
        self.assertEqual(Index({"a":("cat","other"),"b":("","cat")},False).rank("cat",k=1),["b"])
    def test_metrics(self):
        self.assertEqual(metrics(["a"],{"a":1}),{"ndcg@10":1.,"recall@10":1.,"mrr@10":1.})
        self.assertAlmostEqual(metrics(["b","a"],{"a":1})["ndcg@10"],1/1.584962500721156)
        with self.assertRaises(ValueError):metrics(["a","a"],{"a":1})
    def test_ablation(self):
        result=evaluate({"a":("cat","cat"),"b":("","dog")},{"q":"cat"},{"q":{"a":1}})
        self.assertEqual(len(result),4)
        self.assertEqual(result["bm25"]["mean"]["ndcg@10"],1)
        self.assertEqual(paired_ci([1,1],[1,1])["mean_delta"],0)
