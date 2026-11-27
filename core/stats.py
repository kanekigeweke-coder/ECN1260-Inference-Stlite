from dataclasses import dataclass
import numpy as np
from scipy.stats import norm, t

@dataclass(frozen=True)
class Result:
    n:int
    mean:float
    spread:float
    mu0:float
    known:bool
    alternative:str
    alpha:float
    statistic:float
    pvalue:float
    critical:tuple
    reject:bool
    se:float
    df:int|None
    normal:bool=True

    @property
    def normal_reference(self): return self.known or not self.normal


def mean_test(n,mean,spread,mu0,known,alternative,alpha,normal=True):
    if int(n)!=n or n<2: raise ValueError('n doit être un entier supérieur ou égal à 2.')
    if not all(np.isfinite(v) for v in [mean,spread,mu0,alpha]): raise ValueError('Toutes les valeurs doivent être finies.')
    if spread<=0: raise ValueError("L'écart-type doit être strictement positif.")
    if not 0<alpha<1: raise ValueError('α doit être entre 0 et 1.')
    if alternative not in ('bilateral','gauche','droite'): raise ValueError('Alternative invalide.')
    dist=norm if known or not normal else t(n-1)
    se=spread/np.sqrt(n)
    stat=(mean-mu0)/se
    if alternative=='bilateral':
        p=min(1.,2*dist.sf(abs(stat)))
        q=dist.ppf(1-alpha/2)
        critical=(-q,q)
        reject=abs(stat)>q
    elif alternative=='gauche':
        p=dist.cdf(stat)
        q=dist.ppf(alpha)
        critical=(q,)
        reject=stat<q
    else:
        p=dist.sf(stat)
        q=dist.isf(alpha)
        critical=(q,)
        reject=stat>q
    return Result(int(n),float(mean),float(spread),float(mu0),known,alternative,alpha,float(stat),float(p),tuple(float(x) for x in critical),bool(reject),float(se),None if known or not normal else int(n-1),normal)

def mean_ci(result,confidence):
    if not 0<confidence<1: raise ValueError('Le niveau de confiance doit être entre 0 et 1.')
    dist=norm if result.normal_reference else t(result.df)
    q=dist.ppf((1+confidence)/2)
    return (result.mean-q*result.se,result.mean+q*result.se,float(q))

def observations_from_text(raw):
    # La virgule sépare les valeurs; utiliser un point pour les décimales.
    raw=raw.replace(';',' ').replace(',',' ')
    a=np.fromstring(raw,sep=' ')
    if not raw.strip() or not len(a) or len(raw.split())!=len(a):
        raise ValueError('Entrer des nombres séparés par espaces, virgules ou points-virgules (point décimal).')
    if len(a)<2 or not np.all(np.isfinite(a)): raise ValueError('Au moins deux observations finies sont nécessaires.')
    return a
