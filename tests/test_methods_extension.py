import unittest
import numpy as np
from scipy.stats import trim_mean
from analysis.methods_extension.run import trim_score, summarize, pool, contrast_draws


class MethodsTest(unittest.TestCase):
    def test_rounding(self):
        x = np.arange(15.0) ** 2
        for p in (0, 5, 10, 15, 20):
            self.assertAlmostEqual(trim_score(x, p), trim_mean(x, p / 100))
        self.assertAlmostEqual(trim_score(x, 10), x[1:-1].mean())

    def test_absolute_vs_consistency(self):
        x = np.column_stack([np.arange(12.0), np.arange(12.0) + 10])
        a = summarize(x)
        self.assertLess(a["icc_a"], a["icc_c"])
        self.assertAlmostEqual(a["icc_c"], 1)
        self.assertAlmostEqual(a["shift_ms"], 10)
        self.assertAlmostEqual(a["sem_repeat_ms"], 0)

    def test_paired_zero(self):
        r = np.random.default_rng(42)
        x = r.normal(size=(12, 5, 2))
        a, b = contrast_draws(x, x, 100, 42)
        np.testing.assert_array_equal(a, 0)
        np.testing.assert_array_equal(b, 0)

    def test_equal_meta(self):
        a = pool(np.array([0.1] * 4), np.array([0.1] * 4))
        self.assertAlmostEqual(a["random"]["mean"], 0.1)
        self.assertAlmostEqual(a["random"]["tau2"], 0)
        self.assertLess(a["random"]["ci95"][0], 0.1)
        self.assertGreater(a["random"]["ci95"][1], 0.1)


if __name__ == "__main__":
    unittest.main()
