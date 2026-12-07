import unittest
import numpy as np
from phase2.run import iccs, compare, two_rule, BASELINE, LOCKED
from src.analysis import icc
class Phase2(unittest.TestCase):
    def test_batch_matches_original_absolute_formula(self):
        r=np.random.default_rng(16)
        x=r.normal(size=(30,42,2))*20
        self.assertTrue(np.allclose(iccs(x)[0], [icc(z) for z in x]))
    def test_consistency_ignores_additive_wave_shift(self):
        x=np.column_stack((np.arange(12),np.arange(12)+100))
        a,c=iccs(x)
        self.assertAlmostEqual(float(c),1)
        self.assertLess(float(a),.02)
    def test_pair_map_preserves_trial_alignment_minimum(self):
        gs={}
        for pid,k in [('retained',16),('missing',14)]:
            for w in (1,2):
                gs[pid,w,'congruent']=np.full(k,.5)
                gs[pid,w,'incongruent']=np.full(k,.6)
        d=two_rule(gs,{'retained','missing'})
        self.assertEqual(list(d),['retained'])
        self.assertAlmostEqual(d['retained'][LOCKED][0],.1)
    def test_bootstrap_delta_zero_for_identical_scores(self):
        r=np.random.default_rng(23)
        d={str(i):{BASELINE:z,LOCKED:z} for i,z in enumerate(r.normal(size=(12,2)))}
        q=compare(d,d,boot=100)
        self.assertEqual(q['delta_ci95'],[0.,0.])
        self.assertEqual(q['delta_icc_a1'],0.)
    def test_absence_from_target_does_not_change_train_ids_or_ranking(self):
        from unittest.mock import patch
        from phase2.run import enka, RULES
        ids={str(i) for i in range(60)}
        r=np.random.default_rng(16)
        designs={k:{i:{rule:tuple(r.normal(size=2)) for rule in RULES} for i in sorted(ids)}
                 for k in ('stroop','simon','ant_flanker')}
        g={(i,w,c):r.uniform(.3,.9,30) for i in ids for w in (1,2)
           for c in ('congruent','incongruent')}
        from pathlib import Path
        without=set(sorted(ids)[0:3])
        def fixture(drop):
            return [(designs[k],{},ids,g) if k!='ant_flanker' else
                    ({i:d for i,d in designs[k].items() if i not in drop},{},ids-drop,{p:x for p,x in g.items() if p[0] not in drop})
                    for k in ('stroop','simon','ant_flanker')]
        with patch('phase2.run.pd.read_csv'),patch('phase2.run.pair_maps',side_effect=fixture(set())):
            a=enka(Path('/not-used'))
        with patch('phase2.run.pd.read_csv'),patch('phase2.run.pair_maps',side_effect=fixture(without)):
            b=enka(Path('/not-used'))
        self.assertEqual(a['ranking'],b['ranking'])
        self.assertEqual(a['development_n'],b['development_n'])
if __name__=="__main__": unittest.main()
