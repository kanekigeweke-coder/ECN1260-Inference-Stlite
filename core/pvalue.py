"""Detailed LaTeX derivations, using full precision for decisions."""
def number(x):
    s=format(float(x),'.12g')
    if 'e' in s:
        m,e=s.split('e'); return m.replace('.',r'{,}')+rf'\times10^{{{int(e)}}}'
    return s.replace('.',r'{,}')

def derivation(dist, stat, alternative, symbol, symmetric=True):
    obs=symbol+r'_{\mathrm{obs}}'; F='F_{'+symbol+'}'
    x=number(stat); a=number(abs(stat)); lines=[]
    if alternative=='bilateral' and symmetric:
        tail=dist.sf(abs(stat)); cdf=dist.cdf(abs(stat)); pv=2*tail
        lines=[rf'P(|{symbol}|\geq|{obs}|)',rf'2P({symbol}\leq-|{obs}|)=2P({symbol}\geq|{obs}|)',rf'2P({symbol}\leq-{a})=2P({symbol}\geq {a})',rf'2{F}(-{a})=2(1-{F}({a}))',rf'2\times(1-{number(cdf)})\approx2\times {number(tail)}']
    elif alternative=='bilateral':
        from core.variance import tails
        (lo,hi),pv=tails(dist,stat,alternative)
        l,h=number(lo),number(hi)
        F='F_{'+symbol+'}'
        lines=[rf'P({symbol}\leq {l}\ \text{{ou}}\ {symbol}\geq {h})',rf'1-P({l}<{symbol}<{h})',rf'1-\left[{F}({h})-{F}({l})\right]',rf'1-\left[{number(dist.cdf(hi))}-{number(dist.cdf(lo))}\right]']
    elif alternative=='gauche':
        pv=dist.cdf(stat); lines=[rf'P({symbol}\leq {obs})',rf'P({symbol}\leq {x})',rf'{F}({x})']
    else:
        pv=dist.sf(stat); lines=[rf'P({symbol}\geq {obs})',rf'P({symbol}\geq {x})',rf'1-{F}({x})',rf'1-{number(dist.cdf(stat))}']
    tex=r'\begin{aligned}\text{p-value}&='+r'\\[6pt]&='.join(lines)+r'\\[6pt]&\approx '+number(pv)+r'\end{aligned}'
    return tex,pv
