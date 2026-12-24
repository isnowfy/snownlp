# -*- coding: utf-8 -*-
import os
import tempfile
import unittest

from snownlp import tag, sentiment
from snownlp.classification.bayes import Bayes
from snownlp.seg.seg import Seg
from snownlp.sentiment import Sentiment
from snownlp.utils import good_turing
from snownlp.utils.frequency import AddOneProb, NormalProb


class TestTrainPaths(unittest.TestCase):

    def setUp(self):
        self.tmpdir = tempfile.mkdtemp(prefix="snownlp_train_")

    def _write(self, name, text):
        path = os.path.join(self.tmpdir, name)
        with open(path, "w", encoding="utf-8") as fp:
            fp.write(text)
        return path

    def tearDown(self):
        for f in os.listdir(self.tmpdir):
            os.remove(os.path.join(self.tmpdir, f))
        os.rmdir(self.tmpdir)

    def test_good_turing_runs(self):
        prob, table = good_turing.main({1: 1, 2: 1, 3: 1, 4: 2, 5: 2, 6: 3, 7: 1, 8: 2, 9: 3})
        self.assertGreater(prob, 0)
        self.assertEqual(set(table.keys()), {1, 2, 3, 4, 5, 6, 7, 8, 9})
        self.assertTrue(all(v > 0 for v in table.values()))

    def test_seg_train_from_file(self):
        path = self._write("seg.txt", "我/r 爱/v 北京/ns\n北京/ns 很/d 美/a\n我/r 爱/v 北京/ns\n")
        s = Seg()
        s.train(path)
        words = list(s.seg("我爱北京"))
        self.assertEqual("".join(words), "我爱北京")
        self.assertTrue(len(words) >= 1)

    def test_tag_train_from_file(self):
        path = self._write("tag.txt", "我/r 爱/v 北京/ns\n北京/ns 很/d 美/a\n")
        old = tag.tagger
        try:
            tag.train(path)
            result = tag.tag(["我", "爱", "北京"])
            self.assertIsInstance(result, list)
            self.assertEqual(len(result), 3)
            self.assertTrue(all(isinstance(t, str) for t in result))
        finally:
            tag.tagger = old

    def test_tag_returns_list(self):
        result = tag.tag(["这个", "产品"])
        self.assertIsInstance(result, list)
        self.assertEqual(len(result), 2)

    def test_sentiment_train_lists(self):
        clf = Sentiment()
        clf.train(["太差了", "很失望", "质量糟糕"], ["很喜欢", "非常好", "很满意"])
        self.assertGreaterEqual(clf.classify("很喜欢"), 0.0)
        self.assertLessEqual(clf.classify("很喜欢"), 1.0)

    def test_sentiment_train_files(self):
        neg = self._write("neg.txt", "太差了\n很失望\n")
        pos = self._write("pos.txt", "很喜欢\n非常好\n")
        old = sentiment.classifier
        try:
            sentiment.train(neg, pos)
            score = sentiment.classify("很喜欢")
            self.assertGreaterEqual(score, 0.0)
            self.assertLessEqual(score, 1.0)
        finally:
            sentiment.classifier = old

    def test_frequency_zero_total(self):
        for prob in (NormalProb(), AddOneProb()):
            self.assertEqual(prob.freq("x"), 0.0)

    def test_bayes_skips_empty_docs(self):
        clf = Bayes()
        clf.train([([], "neg"), (["很好"], "pos")])
        self.assertNotIn("neg", clf.d)
        self.assertEqual(clf.classify(["很好"])[0], "pos")

    def test_sentiment_train_skips_empty_docs(self):
        clf = Sentiment()
        clf.train(["", "太差了"], ["  ", "很喜欢"])
        self.assertGreater(clf.classify("很喜欢"), 0.5)
        self.assertLess(clf.classify("太差了"), 0.5)

    def test_sentiment_train_blank_lines(self):
        neg = self._write("neg_blank.txt", "\n太差了\n   \n很失望\n\n")
        pos = self._write("pos_blank.txt", "很喜欢\n\n非常满意\n   \n")
        old = sentiment.classifier
        try:
            sentiment.train(neg, pos)
            self.assertIn("neg", sentiment.classifier.classifier.d)
            self.assertIn("pos", sentiment.classifier.classifier.d)
            score = sentiment.classify("很喜欢")
            self.assertGreater(score, 0.5)
            self.assertLessEqual(score, 1.0)
        finally:
            sentiment.classifier = old


if __name__ == "__main__":
    unittest.main()