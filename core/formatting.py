"""Shared display formatting; never used for numerical decisions."""
import math

def fmt(x, digits=4):
    x=float(x)
    if not math.isfinite(x):
        return (r"-\infty" if x<0 else r"+\infty") if math.isinf(x) else r"\mathrm{NaN}"
    s=f"{x:.{digits}f}"
    if digits: s=s.rstrip("0").rstrip(".")
    if float(s)==0 and x!=0:
        m,e=f"{x:.{max(1,digits-1)}e}".split("e")
        return m.rstrip("0").rstrip(".").replace(".",r"{,}")+rf"\times10^{{{int(e)}}}"
    return ("0" if s=="-0" else s).replace(".",r"{,}")


def plain(x, digits=6):
    return f"{float(x):.{digits}f}".rstrip("0").rstrip(".").replace(".", ",")

def percent(x):
    return plain(100*x)+" %"
