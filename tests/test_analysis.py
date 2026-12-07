import unittest
import numpy as np
from src.analysis import icc, split, score_trials, evaluate, BASELINE, RULES, SEED, TASKS
class MethodsTests(unittest.TestCase):
    def test_exact_agreement_is_one(self):
        x=np.arange(20.,dtype=float)
        self.assertAlmostEqual(icc(np.c_[x,x]),1.)
    def test_shift_penalizes_absolute_agreement_not_correlation(self):
        x=np.arange(20.,dtype=float)
        self.assertLess(icc(np.c_[x,x+30]),.25)
    def test_split_is_deterministic_disjoint_and_complete(self):
        ids={str(i) for i in range(50)}
        a,b=split(ids,SEED)
        self.assertEqual(len(a),30)
        self.assertFalse(set(a)&set(b))
        self.assertEqual(set(a)|set(b),ids)
        self.assertEqual((a,b),split(reversed(sorted(ids)),SEED))
    def test_trial_minimum_and_cutoff(self):
        score,n=score_trials(np.array([.4]*15+[.1,2.1]),BASELINE)
        self.assertEqual(n,15)
        self.assertAlmostEqual(score,.4)
        self.assertTrue(np.isnan(score_trials(np.array([.4]*14),BASELINE)[0]))
    def test_zero_mad_keeps_values(self):
        score,n=score_trials(np.array([.4]*15+[.8]),"mad35_200_2000")
        self.assertEqual(n,16)
    def test_heldout_and_target_changes_do_not_change_winner(self):
        ids={str(i) for i in range(50)}
        a,b=split(ids,SEED)
        rng=np.random.default_rng(42)
        data={t:{i:{r:tuple(rng.normal(size=2)) for r in RULES} for i in sorted(ids)} for t in TASKS}
        orig=evaluate(data,ids,bootstrap=False)
        for t in TASKS:
            for i in (ids if t==TASKS[2] else b):
                data[t][i]={r:tuple(rng.normal(size=2)) for r in RULES}
        new=evaluate(data,ids,bootstrap=False)
        self.assertEqual(orig['selected_rule'],new['selected_rule'])
        self.assertEqual(orig['development_rank'],new['development_rank'])
if __name__=="__main__": unittest.main()
