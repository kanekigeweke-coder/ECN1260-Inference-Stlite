import numpy as np
from scipy.stats import norm

def bounds(n, sigma, mu0, alpha, alternative):
    se=sigma/np.sqrt(n)
    if alternative=='gauche': return (-np.inf,mu0+se*norm.ppf(alpha))
    if alternative=='droite': return (mu0+se*norm.isf(alpha),np.inf)
    q=norm.isf(alpha/2)*se
    return (mu0-q,mu0+q)

def rejection(n,sigma,mu,lower,upper,alternative):
    se=sigma/np.sqrt(n)
    if alternative=='gauche': return norm.cdf((upper-mu)/se)
    if alternative=='droite': return norm.sf((lower-mu)/se)
    return norm.cdf((lower-mu)/se)+norm.sf((upper-mu)/se)

def coverage(n,mu,sigma,confidence,count,seed,known):
    from scipy.stats import t
    rng=np.random.default_rng(seed)
    means=mu+sigma/np.sqrt(n)*rng.standard_normal(count)
    spreads=np.full(count,sigma) if known else sigma*np.sqrt(rng.chisquare(n-1,count)/(n-1))
    q=norm.isf((1-confidence)/2) if known else t.isf((1-confidence)/2,n-1)
    margins=q*spreads/np.sqrt(n)
    return means-margins,means+margins
