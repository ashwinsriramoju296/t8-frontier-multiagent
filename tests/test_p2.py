import unittest
from pathlib import Path

from p2_ecg.wfdb212 import (read_header, read_signal_212, to_physical,
                            read_annotations, beat_annotations)
from p2_ecg.qrs import detect, score, rolling_max

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


class TestWfdb(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.h = read_header(str(DATA / "100.hea"))
        cls.ch = read_signal_212(str(DATA / "100.dat"), cls.h.n_sig)
        cls.anns = read_annotations(str(DATA / "100.atr"))

    def test_header_fields(self):
        self.assertEqual(self.h.record, "100")
        self.assertEqual(self.h.n_sig, 2)
        self.assertEqual(self.h.fs, 360.0)
        self.assertEqual(self.h.n_samples, 650000)

    def test_sample_count_matches_header(self):
        self.assertEqual(len(self.ch[0]), self.h.n_samples)
        self.assertEqual(len(self.ch[1]), self.h.n_samples)

    def test_first_samples_match_header_initial_values(self):
        # 100.hea lists init values 995 (MLII) and 1011 (V5).
        self.assertEqual(self.ch[0][0], 995)
        self.assertEqual(self.ch[1][1], 1011)

    def test_annotation_count(self):
        self.assertEqual(len(self.anns), 2277)

    def test_beat_count(self):
        self.assertEqual(len(beat_annotations(self.anns)), 2273)

    def test_physical_units_are_millivolts(self):
        x = to_physical(self.ch[0], 200.0, 1024.0)
        self.assertLess(max(abs(v) for v in x), 10.0)

    def test_rolling_max(self):
        self.assertEqual(rolling_max([1.0, 5.0, 2.0, 0.0], 1), [5.0, 5.0, 5.0, 2.0])


class TestDetector(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        h = read_header(str(DATA / "100.hea"))
        ch = read_signal_212(str(DATA / "100.dat"), h.n_sig)
        cls.fs = h.fs
        x = to_physical(ch[0], h.gain[0], h.baseline[0])
        cls.ref = [t for t, _ in beat_annotations(read_annotations(str(DATA / "100.atr")))]
        cls.det = detect(x, h.fs)
        cls.m = score(cls.det, cls.ref, h.fs)

    def test_beat_count_in_range(self):
        self.assertGreater(len(self.det), 2100)
        self.assertLess(len(self.det), 2350)

    def test_sensitivity(self):
        self.assertGreaterEqual(self.m["sensitivity"], 0.90)

    def test_positive_predictive_value(self):
        self.assertGreaterEqual(self.m["ppv"], 0.90)

    def test_beats_are_ordered_and_separated(self):
        gaps = [b - a for a, b in zip(self.det, self.det[1:])]
        self.assertGreater(min(gaps), int(0.2 * self.fs) - 1)


if __name__ == "__main__":
    unittest.main()
