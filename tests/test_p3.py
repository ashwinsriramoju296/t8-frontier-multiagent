import unittest
from pathlib import Path

from p3_tox21.tox import (load, ngram_features, dataset, split, auroc,
                          train, predict, evaluation)

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "tox21.csv"


class TestFeatures(unittest.TestCase):
    def test_ngram_counts(self):
        f = ngram_features("CCO", 3)
        self.assertEqual(f.get("g:CCO"), 1.0)
        self.assertEqual(f.get("a:O"), 1.0)

    def test_length_bucket_bounded(self):
        f = ngram_features("C" * 500, 3)
        self.assertLessEqual(f["b:len"], 1.0)

    def test_empty_smiles_has_no_grams(self):
        self.assertEqual(ngram_features("", 3), {"b:len": 0.0})


class TestAuroc(unittest.TestCase):
    def test_perfect_ranking(self):
        self.assertEqual(auroc([0.1, 0.2, 0.8, 0.9], [0, 0, 1, 1]), 1.0)

    def test_inverted_ranking(self):
        self.assertEqual(auroc([0.9, 0.8, 0.2, 0.1], [0, 0, 1, 1]), 0.0)

    def test_ties_give_half(self):
        self.assertEqual(auroc([0.5, 0.5], [0, 1]), 0.5)

    def test_single_class_returns_half(self):
        self.assertEqual(auroc([0.1, 0.9], [1, 1]), 0.5)


class TestDataset(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = load(str(DATA))

    def test_rows_loaded(self):
        self.assertGreater(len(self.rows), 7000)

    def test_label_filtering(self):
        X, y = dataset(self.rows, "NR-AR")
        self.assertEqual(len(X), len(y))
        self.assertTrue(set(y) <= {0, 1})
        self.assertGreater(sum(y), 100)

    def test_split_is_disjoint(self):
        tr, te = split(100)
        self.assertEqual(set(tr) & set(te), set())
        self.assertEqual(len(tr) + len(te), 100)

    def test_model_beats_chance_on_heldout(self):
        r = evaluation(self.rows, "NR-AR")
        self.assertGreaterEqual(r["auroc"], 0.70)

    def test_train_is_deterministic(self):
        X, y = dataset(self.rows, "NR-AR")
        tr, _ = split(len(X))
        w1 = train([X[i] for i in tr[:800]], [y[i] for i in tr[:800]], epochs=30)
        w2 = train([X[i] for i in tr[:800]], [y[i] for i in tr[:800]], epochs=30)
        self.assertEqual(w1, w2)

    def test_probability_range(self):
        X, y = dataset(self.rows, "NR-AR")
        w = train(X[:500], y[:500], epochs=10)
        p = predict(w, X[0])
        self.assertGreaterEqual(p, 0.0)
        self.assertLessEqual(p, 1.0)


if __name__ == "__main__":
    unittest.main()
