import unittest

from nlp2.vectorize import (
    cosine_similarity, doc2vec_aver, doc2vec_concat, doc2vec_hier, doc2vec_max,
)


class TestVectorize(unittest.TestCase):
    # Different document length and embedding dimension catch axis mistakes.
    words = {"你": [2, 0, 5], "好": [0, -2, 3], "啊": [6, -4, 1]}

    def test_mean_and_max(self):
        self.assertEqual(doc2vec_aver(self.words, 3, "你好"), [1, -1, 4])
        self.assertEqual(doc2vec_max(self.words, 3, "你好"), [2, 0, 5])

    def test_concat(self):
        self.assertEqual(doc2vec_concat(self.words, 3, iter("你?好")), [1, -1, 4, 2, 0, 5])

    def test_hier(self):
        self.assertEqual(doc2vec_hier(self.words, 3, "你好啊", 2), [3, -1, 4])
        self.assertEqual(doc2vec_hier(self.words, 3, "好?", 1), [0, -2, 3])

    def test_unknown(self):
        self.assertEqual(doc2vec_aver(self.words, 3, "?好?"), self.words["好"])
        self.assertEqual(doc2vec_concat(self.words, 3, ""), [0] * 6)
        self.assertEqual(doc2vec_max(self.words, 3, "???"), [0] * 3)

    def test_cosine(self):
        self.assertAlmostEqual(cosine_similarity([3, 4], [3, 4]), 1)
        self.assertAlmostEqual(cosine_similarity([3, 4], [-4, 3]), 0)
        self.assertEqual(cosine_similarity([0, 0], [1, 2]), 0)
        self.assertEqual(cosine_similarity(0, [1, 2]), 0)
        with self.assertRaises(ValueError):
            cosine_similarity([1], [1, 2])

    def test_invalid_dimensions(self):
        with self.assertRaises(ValueError):
            doc2vec_aver(self.words, 2, "你好")
        with self.assertRaises(ValueError):
            doc2vec_hier(self.words, 3, "你好", 0)
