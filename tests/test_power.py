import unittest
import numpy as np
from scipy.stats import norm
from core.power import bounds,rejection,coverage
class PowerTests(unittest.TestCase):
    def test_tp(self):
        for n in [100,200]:
            self.assertAlmostEqual(rejection(n,120,800,-np.inf,776,'gauche'),norm.cdf(-2*np.sqrt(n/100)))
            self.assertAlmostEqual(rejection(n,120,740,-np.inf,776,'gauche'),norm.cdf(3*np.sqrt(n/100)))
    def test_size(self):
        for alt in ['gauche','droite','bilateral']:
            l,h=bounds(100,120,800,.05,alt)
            self.assertAlmostEqual(rejection(100,120,800,l,h,alt),.05)
    def test_coverage(self):
        for known in [True,False]:
            l,h=coverage(25,1500,100,.95,20000,42,known)
            self.assertTrue(np.all(l<h)); self.assertLess(abs(np.mean((l<=1500)&(h>=1500))-.95),.01)
