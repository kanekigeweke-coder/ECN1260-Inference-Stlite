import unittest
from core.proportion import proportion_test, proportion_ci
from scipy.stats import norm
class ProportionTests(unittest.TestCase):
    def test_tp8(self):
        r=proportion_test(545,117,.25,'bilateral',.10)
        self.assertAlmostEqual(r.statistic,-1.9042845623,places=4)
        self.assertTrue(r.reject)
    def test_tails(self):
        for alt in ('gauche','droite','bilateral'):
            r=proportion_test(545,117,.25,alt,.1)
            self.assertAlmostEqual(r.pvalue,{'gauche':norm.cdf(r.statistic),'droite':norm.sf(r.statistic),'bilateral':2*norm.sf(abs(r.statistic))}[alt])
    def test_ci(self):
        p,se,q,l,h=proportion_ci(545,117,.1)
        self.assertAlmostEqual((l+h)/2,p)
        self.assertAlmostEqual(h-l,2*q*se)
