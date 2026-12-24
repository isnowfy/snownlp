# -*- coding: utf-8 -*-
import unittest

from snownlp import SnowNLP, normal
from snownlp.sim import bm25

DOC = "这个产品用起来很顺手，物流也很快。包装有点简陋，但整体满意。"


class TestSnowNLPCore(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.doc = SnowNLP(DOC)

    def test_sentiment_positive(self):
        s = SnowNLP("这个东西真心很赞").sentiments
        self.assertGreater(s, 0.9)
        self.assertLessEqual(s, 1.0)

    def test_sentiment_negative(self):
        self.assertLess(SnowNLP("这电影太差了").sentiments, 0.5)
        self.assertLess(SnowNLP("糟糕透了，非常失望，再也不会买这家店的东西！").sentiments, 0.05)

    def test_sentiment_doc_range(self):
        self.assertGreater(self.doc.sentiments, 0.5)
        self.assertLessEqual(self.doc.sentiments, 1.0)

    def test_words(self):
        words = self.doc.words
        self.assertEqual(len(words), 20)
        self.assertIn("产品", words)

    def test_sentences(self):
        self.assertEqual(self.doc.sentences, ["这个产品用起来很顺手", "物流也很快", "包装有点简陋", "但整体满意"])

    def test_pinyin(self):
        py = self.doc.pinyin
        self.assertEqual(py[:6], ["zhe", "ge", "chan", "pin", "yong", "qi"])

    def test_han(self):
        self.assertIsInstance(self.doc.han, str)
        self.assertTrue(len(self.doc.han) > 0)

    def test_tags(self):
        tags = list(self.doc.tags)
        self.assertEqual(len(tags), len(self.doc.words))
        self.assertTrue(all(isinstance(t, tuple) and len(t) == 2 for t in tags))

    def test_tf_idf(self):
        self.assertEqual(len(self.doc.tf), len(DOC))
        self.assertIsInstance(self.doc.idf, dict)
        self.assertTrue(len(self.doc.idf) > 0)

    def test_sim(self):
        scores = self.doc.sim("物流很快")
        self.assertEqual(len(scores), len(DOC))
        self.assertGreater(max(scores), 0)

    def test_summary(self):
        self.assertEqual(self.doc.summary(2), ["这个产品用起来很顺手", "物流也很快"])

    def test_keywords(self):
        self.assertEqual(self.doc.keywords(3), ["很", "简陋", "包装"])

    def test_filter_stop(self):
        self.assertEqual(normal.filter_stop(["这个", "的", "产品"]), ["产品"])

    def test_bm25_basic(self):
        m = bm25.BM25([["a", "b"], ["b", "c"]])
        self.assertEqual(m.D, 2)
        self.assertAlmostEqual(m.avgdl, 2.0)
        self.assertEqual(len(m.simall(["b"])), 2)


if __name__ == "__main__":
    unittest.main()