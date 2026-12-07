import unittest

import numpy as np

from phase2.run import iccs
from scripts.check_statistics import check, from_scores


class StatisticsAuditTests(unittest.TestCase):
    def test_archived_moments(self):
        result = check()
        self.assertEqual(result["reconstructed_iccs"], 16)
        self.assertLess(result["maximum_absolute_difference"], 1e-10)

    def test_independent_covariance_formula(self):
        rng = np.random.default_rng(42)
        for n in (8, 25, 60):
            for shift in (0, 0.5, 3):
                x = rng.normal(size=(n, 2))
                x[:, 1] += x[:, 0] + shift
                self.assertAlmostEqual(from_scores(x), float(iccs(x)[0]), places=12)
                self.assertAlmostEqual(from_scores(x[:, ::-1]), from_scores(x), places=12)
                self.assertAlmostEqual(from_scores(x * 1000), from_scores(x), places=12)

    def test_agreement_is_not_correlation(self):
        x = np.arange(1, 21, dtype=float)
        self.assertAlmostEqual(from_scores(np.column_stack((x, x))), 1)
        self.assertLess(from_scores(np.column_stack((x, x + 20))), 0.3)
        self.assertLess(from_scores(np.column_stack((x, -x))), 0)

    def test_invalid_inputs(self):
        for x in (np.ones((2, 2)), np.ones((5, 3)), np.array([[1, 2], [3, 4], [5, np.nan]])):
            with self.assertRaises(ValueError):
                from_scores(x)
        self.assertTrue(np.isnan(from_scores(np.ones((5, 2)))))
