import unittest
import numpy as np
from phase3.paired import contrast, component_scores, huber, winsor, loo_eb
class Phase3Tests(unittest.TestCase):
    def test_equal_task_panels_zero_interaction_and_interval(self):
        r=np.random.default_rng(16);a=r.normal(size=(25,2,2))
        x=contrast(a,a,boot=100)
        self.assertEqual(x["interaction"],0)
        self.assertEqual(x["ci95"],[0,0])
    def test_task_swap_changes_sign(self):
        r=np.random.default_rng(17)
        a,b=[r.normal(size=(40,2,2)) for _ in range(2)]
        x,y=contrast(a,b,boot=200),contrast(b,a,boot=200)
        self.assertAlmostEqual(x['interaction'],-y['interaction'])
        self.assertTrue(np.allclose(x['ci95'],-np.array(y['ci95'][::-1])))
    def test_constant_wave_difference_zero_residual(self):
        x=np.column_stack((np.arange(12),np.arange(12)+.020))
        d=component_scores(x)
        self.assertAlmostEqual(d['mean_wave_shift_ms'],20)
        self.assertAlmostEqual(d['residual_ms2'],0)
    def test_robust_locations_resist_extreme_maximum(self):
        x=np.r_[np.linspace(.4,.6,19),2.]
        self.assertLess(huber(x),x.mean())
        self.assertLess(winsor(x),x.mean())
    def test_empirical_bayes_constant_likelihood_limits(self):
        x=np.array([.50,.48,.41,.35,.30])
        self.assertTrue(np.allclose(loo_eb(x,np.zeros_like(x)),x))
        shrunk=loo_eb(x,np.ones_like(x)*1e9)
        self.assertTrue(np.allclose(shrunk,[(sum(x)-v)/4 for v in x]))
if __name__=="__main__": unittest.main()
