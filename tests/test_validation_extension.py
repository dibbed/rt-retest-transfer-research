import json
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd

from analysis.aggregate_diagnostics import ROOT, summarize
from analysis.validation import diagnostics, scores, validate_trials, variance_model
from analysis.planning import simulate
from phase2.run import enka, LOCKED
from scripts.reproduce import near_equal


def fixture():
    rng = np.random.default_rng(51)
    return pd.DataFrame([
        (str(pid), task, w, cond, trial, 1,
         500 + pid*3 + (35+pid*2 if cond == "incongruent" else 0)
         + rng.normal(0, 25))
        for pid in range(12) for task in ("flanker", "stroop")
        for w in (1, 2) for cond in ("congruent", "incongruent")
        for trial in range(20)
    ], columns=["id", "task", "wave", "condition", "trial", "correct", "rt_ms"])


class ValidationExtensionTests(unittest.TestCase):
    def test_archived_summary(self):
        actual = summarize(json.loads((ROOT/"phase3/results/paired.json").read_text()))
        expected = json.loads((ROOT/"analysis/aggregate_diagnostics.json").read_text())
        self.assertTrue(near_equal(actual, expected))

    def test_original_trial_key_not_value_deduplication(self):
        f = fixture()
        f.loc[1, "rt_ms"] = f.loc[0, "rt_ms"]
        self.assertEqual(len(validate_trials(f)), len(f))
        with self.assertRaises(ValueError):
            validate_trials(pd.concat([f, f.iloc[:1]], ignore_index=True))

    def test_target_eligibility_does_not_change_other_people(self):
        f = fixture()
        ids, a, _ = scores(f)
        g = f[~((f.id == "0") & (f.task == "flanker") & (f.wave == 2))]
        other, b, _ = scores(g)
        self.assertNotIn("0", other)
        for task in a:
            np.testing.assert_allclose(a[task][[ids.index(x) for x in other]], b[task])

    def test_hierarchical_fixture(self):
        rng = np.random.default_rng(7)
        y = rng.normal(0, 30, (120, 1)) + rng.normal(0, 10, (120, 2))
        r = variance_model(y, np.ones_like(y)*10)
        self.assertGreater(r["latent_stability"], .5)
        self.assertLessEqual(r["latent_stability"], 1)

    def test_synthetic_end_to_end(self):
        f = fixture()
        f["lag_days"] = f.id.astype(int)+1
        d = diagnostics(f, boot=100)
        self.assertEqual(d["matched_n"], 12)
        self.assertEqual(d["trial_budget"]["40"]["status"], "insufficient")
        self.assertIn("hierarchical_arithmetic", d["tasks"]["stroop"])
        self.assertIn("flanker", d["lag_diagnostic"])
        self.assertIn("1", d["tail_influence"]["flanker"])
        json.dumps(d, allow_nan=False)

    def test_development_roster_independent_of_target(self):
        people = {str(i) for i in range(40)}
        def audit(target):
            calls = []
            def maps(name):
                roster = target if name == "ant_flanker" else people
                return dict.fromkeys(roster), {}, roster, {}
            def ranking(data, ids):
                calls.append(set(ids))
                return LOCKED, {}
            with patch("phase2.run.pd.read_csv", side_effect=lambda path, **kw: path.stem), \
                 patch("phase2.run.pair_maps", side_effect=maps), \
                 patch("phase2.run.two_rule", return_value={}), \
                 patch("phase2.run.rank_rules", side_effect=ranking), \
                 patch("phase2.run.compare", return_value={}):
                result = enka(Path("."))
            return calls, result["raw_holdout_n"]
        self.assertEqual(audit(people), audit(set(sorted(people)[::2])))

    def test_synthetic_planning_shapes(self):
        r = simulate(repetitions=2, boot=30)
        self.assertEqual(len(r["results"]), 8)
        self.assertTrue(all(0 <= z["coverage_fraction"] <= 1 for z in r["results"]))
