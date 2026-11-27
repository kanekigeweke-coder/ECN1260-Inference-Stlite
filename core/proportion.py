from math import sqrt
from scipy.stats import norm
from core.stats import mean_test

def proportion_test(n,x,p0,alternative,alpha):
    if not 0<=x<=n or not 0<p0<1: raise ValueError('Paramètres invalides.')
    return mean_test(n,x/n,sqrt(p0*(1-p0)),p0,True,alternative,alpha,False)

def proportion_ci(n,x,alpha):
    if n<2 or not 0<=x<=n or not 0<alpha<1: raise ValueError('Paramètres invalides.')
    p=x/n; se=sqrt(p*(1-p)/n); q=norm.isf(alpha/2)
    return p,se,q,p-q*se,p+q*se
