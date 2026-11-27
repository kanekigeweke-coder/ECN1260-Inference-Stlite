import unittest
from scipy.stats import chi2
from core.variance import pivot,tails
from core.pvalue import derivation
class VarianceTests(unittest.TestCase):
    def test_pivot(self):
        self.assertEqual(pivot(25,100),(24,240000))
        self.assertEqual(pivot(25,100,True,1510,1500),(25,242500))
    def test_tails(self):
        for df in (2,24,25,100):
            d=chi2(df)
            for x in (d.ppf(.01),d.ppf(.5),d.ppf(.99)):
                (l,h),p=tails(d,x,'bilateral')
                self.assertAlmostEqual(d.cdf(l),d.sf(h))
                self.assertAlmostEqual(p,1-(d.cdf(h)-d.cdf(l)))
                tex,v=derivation(d,x,'bilateral',r'\text{Χ}^2',False)
                self.assertNotIn(r'\min',tex); self.assertAlmostEqual(p,v)
