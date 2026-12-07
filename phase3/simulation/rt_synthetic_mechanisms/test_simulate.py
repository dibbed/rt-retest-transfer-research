import unittest
import numpy as np
from simulate import anova,score_cells,simulation

class MethodsTest(unittest.TestCase):
    def test_clipping_precedes_symmetric_trimming(self):
        rt=np.array([.1,.2]+[.4]*18+[1.9,2.1])
        a,b,n=score_cells(rt)
        self.assertEqual(n,20)
        self.assertAlmostEqual(a,(.2+18*.4+1.9)/20)
        self.assertAlmostEqual(b,.4)

    def test_agreement_and_mean_shift(self):
        x=np.arange(20.)
        self.assertAlmostEqual(anova(np.c_[x,x])["icc"],1.)
        self.assertLess(anova(np.c_[x,x+30])["icc"],.5)
        self.assertAlmostEqual(anova(np.c_[x,x+30])["wave_change_ms"],30_000)

    def test_common_eligibility_all_outputs(self):
        data,n=simulation(np.random.default_rng(42),25,20,.08,.06,.05,.025,.25,-.02)
        self.assertTrue(3<=n<=25)
        self.assertEqual(set(data),{"mean","trim","oracle"})
        self.assertTrue(all(np.isfinite(m["icc"]) for m in data.values()))
        self.assertEqual(set(data["mean"]),set(data["trim"]))

    def test_missing_eligibility(self):
        data,n=simulation(np.random.default_rng(42),25,14,.08,.06,.05,.025,.25,-.02)
        self.assertIsNone(data)
        self.assertEqual(n,0)

if __name__=="__main__":unittest.main()
