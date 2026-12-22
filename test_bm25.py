from __future__ import unicode_literals

import unittest

from snownlp import SnowNLP, sentiment
from snownlp.sim.bm25 import BM25


class BM25Test(unittest.TestCase):

    def test_empty_text_sentiments(self):
        self.assertEqual(SnowNLP('').sentiments, sentiment.classify(''))

    def test_empty_corpus(self):
        self.assertEqual(SnowNLP([]).sim(['word']), [])

    def test_average_includes_empty_documents(self):
        model = BM25([[], ['word']])
        self.assertEqual(model.avgdl, 0.5)
