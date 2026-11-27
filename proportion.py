from core.formatting import percent
import streamlit as st
import plotly.graph_objects as go
from scipy.stats import norm
from core.proportion import proportion_test, proportion_ci
from core.pvalue import derivation, number
from math import ceil

from core.formatting import fmt as f
def txt(x): return f'{x:.4f}'.rstrip('0').rstrip('.').replace('.',',')
def proportion_page(page,distribution,layout):
    ci=page.startswith('IC'); by_p=page.startswith('p-value'); k='prop_'+('ci_' if ci else 'pv_' if by_p else 'test_')
    with st.sidebar:
        st.divider(); st.subheader('Paramètres de la proportion')
        n=st.number_input('Taille n',2,1000000,545,key=k+'n')
        x=st.number_input('Nombre de succès x',0,n,min(117,n),key=k+'x')
        alpha=st.slider('Risque α (%)',0.1,50.,10.,.1,key=k+'alpha')/100
        if not ci:
            p0=st.number_input('Proportion hypothétique p₀',.000001,.999999,.25,format='%.6f',key=k+'p0')
            alt=st.radio('Nature du test',['bilateral','gauche','droite'],format_func=lambda a:{'bilateral':'Bilatéral','gauche':'Unilatéral gauche','droite':'Unilatéral droit'}[a],key=k+'alt')
    p=x/n
    st.title(page); st.caption('Inférence asymptotique sur une proportion · observations de Bernoulli indépendantes')
    cols=st.columns(4)
    for c,l,v in zip(cols,['Taille n','Succès x','Proportion observée p̂','Échecs n − x'],[n,x,txt(p),n-x]): c.metric(l,v)
    a,b=(x,n-x) if ci else (n*p0,n*(1-p0))
    st.write(f'Conditions usuelles de l’approximation normale : {"x et n − x" if ci else "np₀ et n(1 − p₀)"} = {a:.2f} et {b:.2f}.')
    if min(a,b)<10: st.warning('Au moins un effectif est inférieur à 10 : approximation normale potentiellement peu fiable. Le résultat est indicatif.')
    if ci:
        p,se,q,lo,hi=proportion_ci(n,x,alpha); conf=f'{100*(1-alpha):g}'.replace('.',r'{,}')+r'\%'; I=rf'IC_{{{conf}}}(p)'
        cols=st.columns(4)
        for c,l,v in zip(cols,['Borne inférieure','Borne supérieure','Marge d’erreur','Largeur'],[lo,hi,q*se,hi-lo]): c.metric(l,txt(v))
        if lo<0 or hi>1 or p in (0,1): st.warning('Intervalle de Wald non fiable dans ce cas. Les bornes brutes sont conservées pour illustrer ses limites.')
        fig=go.Figure(go.Scatter(x=[lo,p,hi],y=[0]*3,mode='lines+markers',line=dict(color='#2459a6',width=4))); fig.update_yaxes(visible=False,range=[-1,1]); st.plotly_chart(layout(fig,'Proportion p',height=220),use_container_width=True)
        with st.expander('Solution',expanded=True):
            st.latex(r'\hat P=\frac{1}{n}\sum_{i=1}^n X_i,\qquad \hat p=\frac{x}{n}='+rf'\frac{{{x}}}{{{n}}}\approx {f(p)}')
            st.latex(r'\frac{\hat P-p}{\sqrt{\hat P(1-\hat P)/n}}\xrightarrow[n\to\infty]{d}\mathcal N(0,1)')
            st.latex(r'IC_{1-\alpha}(p)\approx[\hat P-z_{1-\alpha/2}\sqrt{\hat P(1-\hat P)/n}\ ;\ \hat P+z_{1-\alpha/2}\sqrt{\hat P(1-\hat P)/n}]')
            st.latex(rf'\alpha={number(alpha)},\quad \alpha/2={number(alpha/2)},\quad z_{{{number(1-alpha/2)}}}\approx {f(q)}')
            st.write('Après observation :')
            st.latex(rf'{I}\approx[\hat p-z_{{1-\alpha/2}}\sqrt{{\hat p(1-\hat p)/n}}\ ;\ \hat p+z_{{1-\alpha/2}}\sqrt{{\hat p(1-\hat p)/n}}]')
            st.latex(r'\begin{aligned}'+I+rf'&\approx[{f(p)}-{f(q)}\sqrt{{\frac{{{f(p)}\times {f(1-p)}}}{{{n}}}}}\ ;\ {f(p)}+{f(q)}\sqrt{{\frac{{{f(p)}\times {f(1-p)}}}{{{n}}}}}]\\[6pt]&\approx[{f(p)}-{f(q)}\times {f(se,6)}\ ;\ {f(p)}+{f(q)}\times {f(se,6)}]\\[6pt]&\approx[{f(p)}-{f(q*se)}\ ;\ {f(p)}+{f(q*se)}]\\[6pt]&\approx[{f(lo)}\ ;\ {f(hi)}]\end{{aligned}}')
            st.latex(rf'\boxed{{{I}\approx[{f(lo)}\ ;\ {f(hi)}]}}')
        st.subheader('Taille minimale — approximation normale')
        mode=st.radio('Proportion de référence',['Estimation observée','Choix conservateur (0,5)','Autre valeur'],key=k+'refmode')
        ref=p if mode=='Estimation observée' else .5 if mode.startswith('Choix') else st.number_input('Autre proportion',.000001,.999999,.5,key=k+'ref')
        e=st.number_input('Marge d’erreur maximale',.000001,.999999,.05,format='%.6f',key=k+'me')
        if ref in (0,1): st.warning('Estimation dégénérée : utiliser une autre référence.')
        else:
            target=(q/e)**2*ref*(1-ref)
            st.latex(r'\mathrm{ME}=z_{1-\alpha/2}\sqrt{p(1-p)/n}')
            st.latex(rf'z_{{1-\alpha/2}}\sqrt{{p(1-p)/n}}\leq {f(e,6)}\quad\Longleftrightarrow\quad n\geq\frac{{z_{{1-\alpha/2}}^2p(1-p)}}{{{f(e,6)}^2}}')
            st.write('On utilise la proportion observée comme estimation de p.' if mode=='Estimation observée' else 'On utilise la proportion de référence choisie.')
            st.latex(rf'\begin{{aligned}}n&\geq\frac{{{f(q,6)}^2\times {f(ref,6)}(1-{f(ref,6)})}}{{{f(e,6)}^2}}\\&\approx\frac{{{f(q*q,6)}\times {f(ref*(1-ref),6)}}}{{{f(e*e,10)}}}\\&\approx {f(target)}\end{{aligned}}')
            st.write('Comme n est un entier naturel, on doit prendre :')
            st.latex(rf'\boxed{{n\geq {max(2,ceil(target))}}}')
            st.write(f'Il faut un échantillon d’au moins {max(2,ceil(target))} individus pour obtenir, au niveau de confiance de {100*(1-alpha):g} %, une marge d’erreur estimée inférieure ou égale à {100*e:g} points de pourcentage.')
            st.caption('Planification asymptotique ; avec une proportion estimée, la marge réelle n’est pas garantie. Le choix 0,5 maximise p(1−p).')
        from ci_link import show
        if 0<p<1: show('prop_ci_link_',alpha,p,se,norm,layout,param='p')
        return
    r=proportion_test(n,x,p0,alt,alpha)
    cols=st.columns(4)
    for c,l,v in zip(cols,['Z observé','p-value','Seuil α','Décision'],[txt(r.statistic),f'{r.pvalue:.6g}',percent(alpha),'Rejet' if r.reject else 'Non-rejet']): c.metric(l,v)
    view=st.radio('Surface à afficher',['p','both','critical'] if by_p else ['critical','both','p'],format_func=lambda v:{'p':'p-value','both':'Superposition','critical':'Régions critiques'}[v],horizontal=True,key=k+'view')
    st.plotly_chart(distribution(r,view),use_container_width=True)
    with st.expander('Solution',expanded=True):
        st.markdown('**i) Les hypothèses du test :**')
        st.write('On note p la vraie proportion de la population.')
        st.latex(rf'\hat p=\frac{{x}}{{n}}=\frac{{{x}}}{{{n}}}\approx {f(p)}')
        h0,h1={'bilateral':('=',r'\neq'),'gauche':(r'\geq','<'),'droite':(r'\leq','>')}[alt]
        st.latex(rf'\begin{{cases}}H_0:p {h0} {number(p0)},\\H_1:p {h1} {number(p0)}.\end{{cases}}')
        st.markdown('**ii) Statistique de test**'); st.write('Puisque les conditions de l’approximation normale sont satisfaites, la statistique converge en loi vers la normale centrée et réduite lorsque n tend vers l’infini.' if min(a,b)>=10 else 'Sous les conditions de l’approximation normale, la statistique converge en loi vers la normale centrée et réduite lorsque n tend vers l’infini.')
        st.latex(r'Z=\frac{\hat P-p_0}{\sqrt{\dfrac{p_0(1-p_0)}{n}}}\xrightarrow[n\to\infty]{d}\mathcal N(0,1)\qquad(p=p_0)')
        st.latex(rf'np_0={n}\times {number(p0)}={number(a)},\qquad n(1-p_0)={n}\times {number(1-p0)}={number(b)}')
        st.write('Après observation :')
        st.latex(rf'Z_{{\mathrm{{obs}}}}=\frac{{\hat p-p_0}}{{\sqrt{{p_0(1-p_0)/n}}}}\approx\frac{{{f(p)}-{number(p0)}}}{{\sqrt{{\dfrac{{{number(p0)}\times {number(1-p0)}}}{{{n}}}}}}}\approx\frac{{{f(p-p0)}}}{{{f(r.se,6)}}}\approx {f(r.statistic)}')
        from decision import decision
        decision(r, by_p, 'la proportion', f'{100*p0:g}'.replace('.',',')+' %')
