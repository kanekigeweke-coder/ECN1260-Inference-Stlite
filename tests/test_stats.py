import unittest
from core.stats import mean_test,mean_ci,observations_from_text
class MeanTests(unittest.TestCase):
    def test_known_z(self):
        r=mean_test(36,150,15,145,True,'droite',.05)
        self.assertAlmostEqual(r.statistic,2)
        self.assertAlmostEqual(r.pvalue,.022750131948,places=9)
        self.assertTrue(r.reject)
    def test_left_tail(self):
        r=mean_test(30,23.89,2.4,24.57,True,'gauche',.05)
        self.assertAlmostEqual(r.pvalue,.0603,places=3)
        self.assertFalse(r.reject)
    def test_alpha_invariance(self):
        a=mean_test(36,150,15,145,True,'droite',.01)
        b=mean_test(36,150,15,145,True,'droite',.10)
        self.assertEqual(a.pvalue,b.pvalue)
        self.assertNotEqual(a.reject,b.reject)
    def test_student(self):
        r=mean_test(18,47.3,4,46,False,'bilateral',.05)
        self.assertEqual(r.df,17)
        self.assertLess(mean_ci(r,.9)[1]-mean_ci(r,.9)[0],mean_ci(r,.99)[1]-mean_ci(r,.99)[0])
    def test_parse(self):
        self.assertEqual(len(observations_from_text('1; 2, 3\n4')),4)
if __name__=='__main__':unittest.main()
