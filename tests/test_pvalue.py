import unittest
from scipy.stats import norm,t,chi2
from core.pvalue import derivation
from core.stats import mean_test
class PvalueTests(unittest.TestCase):
    def test_mean_cases(self):
        for normal in (True,False):
            for known in (True,False):
                for alt in ('bilateral','gauche','droite'):
                    for m in (23.89,24.57,25.2):
                        r=mean_test(30,m,2.4,24.57,known,alt,.05,normal)
                        tex,p=derivation(norm if r.normal_reference else t(r.df),r.statistic,alt,'Z' if r.normal_reference else 'T')
                        self.assertAlmostEqual(p,r.pvalue); self.assertIn('F_',tex)
    def test_chi_square(self):
        d=chi2(24)
        for x in (5,24,50):
            for alt,p in [('gauche',d.cdf(x)),('droite',d.sf(x)),('bilateral',2*min(d.cdf(x),d.sf(x)))]:
                self.assertAlmostEqual(derivation(d,x,alt,'K',False)[1],p)
