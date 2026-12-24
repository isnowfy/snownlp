# -*- coding: utf-8 -*-
import unittest

from snownlp import SnowNLP, tag
from snownlp.sim import bm25


class TestEmptyInput(unittest.TestCase):

    def test_empty_doc(self):
        s = SnowNLP("")
        self.assertEqual(s.words, [])
        self.assertEqual(s.sentences, [])
        self.assertEqual(s.tf, [])
        self.assertEqual(s.summary(), [])
        self.assertEqual(s.keywords(), [])
        self.assertEqual(s.sim("任意文本"), [])

    def test_whitespace_and_punctuation(self):
        for text in ["   ", "\n\t", "，。！？"]:
            s = SnowNLP(text)
            self.assertEqual(s.summary(), [])
            self.assertEqual(s.keywords(), [])
            self.assertGreaterEqual(s.sentiments, 0.0)
            self.assertLessEqual(s.sentiments, 1.0)

    def test_sim_with_empty_query(self):
        s = SnowNLP("今天天气真不错，我们一起去公园散步吧。")
        scores = s.sim("")
        self.assertEqual(len(scores), len(s.doc))
        self.assertEqual(max(scores), 0.0)

    def test_empty_tags(self):
        for text in ["", "   ", "\n\t"]:
            self.assertEqual(list(SnowNLP(text).tags), [])

    def test_tag_empty_words(self):
        self.assertEqual(tag.tag([]), [])
        self.assertEqual(list(tag.tag_all([])), [])

    def test_bm25_empty_corpus(self):
        m = bm25.BM25([])
        self.assertEqual(m.D, 0)
        self.assertEqual(m.avgdl, 0.0)
        self.assertEqual(m.simall(["a"]), [])
        m2 = bm25.BM25([[], []])
        self.assertEqual(m2.avgdl, 0.0)
        self.assertEqual(m2.simall(["a"]), [0, 0])


if __name__ == "__main__":
    unittest.main()