import streamlit as st
from scipy.stats import norm, t
from core.pvalue import derivation, number

def comparison(a, b):
    return '<' if a < b else '>' if a > b else '='

from core.formatting import fmt

def decision(r, by_p, parameter, value_text, *, chi_df=None, chi_dist=None):
    symbol='Q' if chi_df is not None else 'Z' if r.normal_reference else 'T'
    obs=symbol+r'_{\mathrm{obs}}'
    nature={'bilateral':'bilatéral','gauche':'unilatéral à gauche','droite':'unilatéral à droite'}[r.alternative]
    level=f'{100*r.alpha:g}'.replace('.',',')+' %'
    st.markdown('**iii) Règle de décision**')
    if by_p:
        st.write('On effectue le test en comparant la p-value au seuil de signification.')
        st.write(f'Puisque le test est {nature}, la p-value est calculée comme suit sous la loi de référence :')
        tex,pv=derivation(chi_dist if chi_df is not None else norm if r.normal_reference else t(r.df),r.statistic,r.alternative,symbol,chi_df is None)
        st.latex(tex); st.latex(r'\boxed{\text{p-value}\approx '+number(pv)+'}')
        st.latex(r'\text{On rejette }H_0\text{ si }\text{p-value}<\alpha.')
        st.markdown('**Conclusion :**')
        st.write('Or, d’après les calculs précédents :')
        st.latex(r'\text{p-value}\approx '+number(r.pvalue)+comparison(r.pvalue,r.alpha)+r'\alpha='+number(r.alpha))
    elif chi_df is not None:
        bilateral=r.alternative=='bilateral'
        st.write('On effectue le test en comparant la statistique observée à la valeur critique.')
        st.write(f'Puisque le test est {nature} et que α = {number(r.alpha).replace(chr(123), "").replace(chr(125), "")}, '+('les deux valeurs critiques sont :' if bilateral else 'la valeur critique est :'))
        def label(order): return rf'\chi^2_{{{chi_df};{order}}}'
        lo=r.critical[0]; hi=r.critical[-1]
        low=label(r'\alpha/2' if bilateral else r'\alpha'); high=label(r'1-\alpha/2' if bilateral else r'1-\alpha')
        lowtex=low+'='+label(number(r.alpha/2 if bilateral else r.alpha))+r'\approx '+fmt(lo)
        hitex=high+'='+label(number(1-r.alpha/2 if bilateral else 1-r.alpha))+r'\approx '+fmt(hi)
        st.latex(lowtex+r'\qquad\text{et}\qquad '+hitex if bilateral else lowtex if r.alternative=='gauche' else hitex)
        st.write('La règle de décision consiste à rejeter H₀ si :')
        st.latex(obs+'<'+fmt(lo)+r'\quad\text{ou}\quad '+obs+'>'+fmt(hi) if bilateral else obs+('<'+fmt(lo) if r.alternative=='gauche' else '>'+fmt(hi)))
        st.markdown('**Conclusion :**'); st.write('Or, d’après les calculs précédents :')
        v=obs+r'\approx '+fmt(r.statistic)
        if r.alternative=='gauche' or (bilateral and r.statistic<lo): comp=v+comparison(r.statistic,lo)+fmt(lo)+r'\approx '+low
        elif r.alternative=='droite' or (bilateral and r.statistic>hi): comp=v+comparison(r.statistic,hi)+fmt(hi)+r'\approx '+high
        else: comp=low+r'\approx '+fmt(lo)+comparison(lo,r.statistic)+v+comparison(r.statistic,hi)+fmt(hi)+r'\approx '+high
        st.latex(comp)
        st.write('La statistique observée appartient à la région de '+('rejet.' if r.reject else 'non-rejet.'))
    else:
        bilateral=r.alternative=='bilateral'
        order={'bilateral':r'1-\alpha/2','gauche':r'\alpha','droite':r'1-\alpha'}[r.alternative]
        prob={'bilateral':1-r.alpha/2,'gauche':r.alpha,'droite':1-r.alpha}[r.alternative]
        suffix='' if r.normal_reference else ';n-1'; ns='' if r.normal_reference else f';{r.df}'
        q=r.critical[-1]; label=rf'{symbol.lower()}_{{{order}{suffix}}}'; numeric=rf'{symbol.lower()}_{{{number(prob)}{ns}}}'
        st.write('On effectue le test en comparant la statistique observée à la valeur critique.')
        st.write(f'Puisque le test est {nature} et que α = {number(r.alpha).replace(chr(123), "").replace(chr(125), "")}, '+('les deux valeurs critiques sont :' if bilateral else 'la valeur critique est :'))
        lhs=rf'|{obs}|' if bilateral else obs; op='<' if r.alternative=='gauche' else '>'
        if bilateral:
            st.latex(rf'{symbol.lower()}_{{\alpha/2{suffix}}}=-{label}=-{numeric}\approx {fmt(-q)}\qquad\text{{et}}\qquad {label}={numeric}\approx {fmt(q)}')
        else: st.latex(rf'{label}={numeric}\approx {fmt(q)}')
        st.write('La règle de décision consiste à rejeter H₀ si :')
        st.latex(rf'{obs}<{fmt(-q)}\quad\text{{ou}}\quad {obs}>{fmt(q)}\quad\Longleftrightarrow\quad {lhs}>{fmt(q)}' if bilateral else rf'{lhs}{op}{fmt(q)}')
        st.markdown('**Conclusion :**'); st.write('Or, d’après les calculs précédents :')
        compare=comparison(abs(r.statistic) if bilateral else r.statistic,q)
        st.latex(rf'{lhs}\approx {fmt(abs(r.statistic) if bilateral else r.statistic)} {compare} {fmt(q)}\approx {label}')
        st.write('La statistique observée appartient à la région de '+('rejet.' if r.reject else 'non-rejet.'))
    st.write(('On rejette' if r.reject else 'On ne rejette pas')+f' donc H₀ au seuil de {level}.')
    relation={'bilateral':'différente de','gauche':'inférieure à','droite':'supérieure à'}[r.alternative]
    st.write((f'Les données permettent de conclure que {parameter} est statistiquement (ou significativement) ' if r.reject else f'Les données ne permettent pas de conclure que {parameter} est statistiquement (ou significativement) ')+relation+' '+value_text+'.')
