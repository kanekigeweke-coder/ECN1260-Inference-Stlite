from scipy.stats import chi2

def pivot(n,s,mean_known=False,mean=0,mu=0):
    return (n if mean_known else n-1), (n-1)*s*s+(n*(mean-mu)**2 if mean_known else 0)

def tails(d,x,alt):
    if alt=='gauche': return (x,),d.cdf(x)
    if alt=='droite': return (x,),d.sf(x)
    l,r=d.cdf(x),d.sf(x)
    return ((x,d.isf(l)),2*l) if l<=r else ((d.ppf(r),x),2*r)
