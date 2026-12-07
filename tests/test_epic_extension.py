import unittest

import numpy as np

try:
    from analysis.epic_extension import score_matrix, summarize_arrays
except ModuleNotFoundError as exc:
    if exc.name != "openpyxl":
        raise
    raise unittest.SkipTest("Optional EPIC workbook dependency not installed") from exc


class EpicExtensionTests(unittest.TestCase):
    def test_native_flanker_parser(self):
        x = np.empty((400,8), dtype=object)
        x[:] = 0
        for i in range(400):
            x[i,0] = np.array(["CONGRUENT" if i<200 else "INCONGRUENT"])
            x[i,3] = np.array([[1]])
            x[i,4] = np.array([[.4 if i<200 else .45]])
        np.testing.assert_allclose(score_matrix(x, "flanker"), [50,50])
        x[200:,3] = 0
        self.assertIsNone(score_matrix(x, "flanker"))

    def test_native_stroop_parser(self):
        x = np.empty((432,10), dtype=object)
        x[:] = 0
        for i in range(432):
            x[i,2] = 2 if i<144 else (1 if i<288 else 0)
            x[i,5] = 1
            x[i,4] = .4 if i<144 else (.46 if i<288 else 1.8)
        np.testing.assert_allclose(score_matrix(x, "stroop"), [60,60])
        x[0,2] = 3
        with self.assertRaises(ValueError):
            score_matrix(x, "stroop")

    def test_within_person_variation_and_paired_bootstrap(self):
        rng = np.random.default_rng(98)
        x = rng.normal(size=(9,2,4))*10
        result = summarize_arrays({"flanker":x,"stroop":x.copy()})
        self.assertEqual(result["matched_n"],9)
        self.assertAlmostEqual(result["paired_interaction"]["ordinals_2_3"]["interaction"],0)
        self.assertAlmostEqual(result["paired_interaction"]["ordinals_4_5"]["interaction"],0)
