from core.formatting import percent
import math
import streamlit as st
import numpy as np
import plotly.graph_objects as go
from scipy.stats import norm, chi2

from core.formatting import fmt as f
def sample_summary(n,m,s,sigma=None):
    st.subheader('Données et statistiques de l’échantillon')
    values=[('Taille n',str(n)),('Moyenne x̄',m),('Écart-type empirique s',s),('Variance empirique s²',None if s is None else s*s)]
    if sigma is not None: values += [('Écart-type connu σ',sigma),('Variance connue σ²',sigma*sigma)]
    for start in range(0,len(values),3):
        cols=st.columns(3)
        for col,(label,value) in zip(cols,values[start:start+3]):
            col.metric(label,'Non fourni' if value is None else value if isinstance(value,str) else format(value,'.8g').replace('.',','))
    if s is None: st.caption('Les statistiques empiriques de dispersion ne sont pas déductibles de σ seul.')
    st.divider()

def pct(x): return f'{100*x:g}'.replace('.',r'{,}')+r'\%'
def ci_solution(r,c,lo,hi,q):
    a=r.alpha; S=r'\sigma' if r.known else 'S'; s=r'\sigma' if r.known else 's'
    Q=r'z_{1-\alpha/2}' if r.normal_reference else r't_{1-\alpha/2;n-1}'
    k=rf'z_{{{f(1-a/2)}}}' if r.normal_reference else rf't_{{{f(1-a/2)};{r.df}}}'
    st.write('On note μ la vraie moyenne de la population et X̄ la moyenne empirique. '+('Sous les conditions du TCL, l’intervalle suivant est asymptotique.' if not r.normal else 'La population est normale et son écart-type est '+('connu.' if r.known else f'inconnu. On utilise la loi de Student à n − 1 = {r.n} − 1 = {r.df} degrés de liberté.')))
    def interval(level,m,quant,spread):
        return rf'IC_{{{level}}}(\mu)=\left[{m}-{quant}\frac{{{spread}}}{{\sqrt n}}\ ;\ {m}+{quant}\frac{{{spread}}}{{\sqrt n}}\right]'
    st.latex(interval(r'1-\alpha',r'\bar X',Q,S))
    st.markdown(f'*Intervalle de confiance à {100*c:g} % pour μ :*')
    st.latex(rf'\alpha={f(a)},\quad \alpha/2={f(a/2)},\quad {Q}={k}\approx {f(q)}')
    st.latex(interval(pct(c),r'\bar X',k,S)); st.write('Après observation :'); st.latex(interval(pct(c),r'\bar x',k,s)); st.write('En substituant les valeurs observées :')
    m=f(r.mean); v=f(r.spread); qf=f(q); e=f(q*r.se)
    st.latex(rf'\begin{{aligned}}IC_{{{pct(c)}}}(\mu)&\approx[{m}-{qf}\times\frac{{{v}}}{{\sqrt{{{r.n}}}}}\ ;\ {m}+{qf}\times\frac{{{v}}}{{\sqrt{{{r.n}}}}}]\\&\approx[{m}-{qf}\times {f(r.se)}\ ;\ {m}+{qf}\times {f(r.se)}]\\&\approx[{m}-{e}\ ;\ {m}+{e}]\end{{aligned}}')
    st.latex(rf'\boxed{{IC_{{{pct(c)}}}(\mu)\approx[{f(lo)}\ ;\ {f(hi)}]}}')
    st.latex(rf'\mathrm{{ME}}={k}\frac{{{s}}}{{\sqrt n}}\approx {e},\qquad L=2\mathrm{{ME}}\approx {f(hi-lo)}')

def planning(r,c):
    st.subheader('Taille minimale de l’échantillon')
    target=st.number_input('Marge d’erreur cible',min_value=0.000001,value=float(r.spread/3),format='%.6f',key='ci_target')
    strict=st.radio('Contrainte',['Au plus','Strictement inférieure'],horizontal=True,key='ci_strict')=='Strictement inférieure'
    q=norm.isf((1-c)/2); bound=(q*r.spread/target)**2; n=max(2,math.floor(bound)+1 if strict else math.ceil(bound))
    st.metric('Taille minimale'+(' (approximation)' if not r.known or not r.normal else ''),n)
    if not r.known: st.info('Planification par approximation normale : s est maintenu comme écart-type de référence. Le quantile de Student dépend de n ; la marge future n’est pas garantie.')
    if not r.normal: st.caption('Calcul asymptotique, valable sous les conditions du TCL.')
    with st.expander('Solution — taille minimale',expanded=True):
        op='<' if strict else r'\leq'; rev='>' if strict else r'\geq'; s=r'\sigma' if r.known else r's_{\mathrm{ref}}'
        approx=r'\approx' if not r.known or not r.normal else '='
        k=rf'z_{{{f((1+c)/2)}}}'
        st.write(f'La marge d’erreur au niveau de confiance de {100*c:g} % est :')
        st.latex(rf'\mathrm{{ME}}{approx}{k}\frac{{{s}}}{{\sqrt n}}')
        st.write('Nous voulons une marge d’erreur '+('strictement inférieure à' if strict else 'inférieure ou égale à')+f' {target:.8g}, donc :')
        st.latex(rf'{k}\frac{{{s}}}{{\sqrt n}} {op} {f(target)}\quad\Longleftrightarrow\quad n {rev}\left(\frac{{{k}{s}}}{{{f(target)}}}\right)^2')
        st.write('En substituant les valeurs numériques :')
        st.latex(rf'{k}\approx {f(q)},\qquad {s}={f(r.spread)}')
        st.latex(rf'\begin{{aligned}}n&{rev}\left(\frac{{{f(q)}\times {f(r.spread)}}}{{{f(target)}}}\right)^2\\[6pt]&\approx\left(\frac{{{f(q*r.spread)}}}{{{f(target)}}}\right)^2\\[6pt]&\approx\left({f(q*r.spread/target)}\right)^2\\[6pt]&\approx {f(bound)}\end{{aligned}}')
        st.write('Comme n est un entier naturel et que le module exige au moins deux observations, on doit prendre :')
        st.latex(rf'\boxed{{n\geq {n}}}')
        condition='strictement inférieure à' if strict else 'inférieure ou égale à'
        st.write(f'Il faut un échantillon d’au moins {n} individus pour obtenir'+(' (selon l’approximation de planification)' if not r.known or not r.normal else '')+f', au niveau de confiance de {100*c:g} %, une marge d’erreur {condition} {target:.8g}.')
        st.caption('La taille entière est déterminée sans arrondi intermédiaire.')

def variance_page(test,layout):
    from core.variance import pivot,tails
    from core.pvalue import derivation,number
    p='var_' if test else 'vic_'
    st.title('Test sur la variance' if test else 'Intervalles de confiance : variance et écart-type')
    st.caption('Inférence exacte : échantillon indépendant issu d’une population normale.')
    with st.sidebar:
        st.subheader('Paramètres du module')
        known=st.radio('Moyenne de la population',['Inconnue','Connue (option avancée)'],key=p+'known')!='Inconnue'
        from core.stats import observations_from_text
        mode=st.radio('Données',['Statistiques résumées','Observations individuelles'],key=p+'mode')
        if mode=='Observations individuelles':
            raw=st.text_area('Observations (point décimal)','1400 1500 1600 1450 1550',key=p+'raw')
            try: data=observations_from_text(raw)
            except ValueError as e: st.error(str(e)); st.stop()
            n=len(data); m=float(data.mean()); s=float(data.std(ddof=1))
            if s<=0: st.error('L’écart-type empirique doit être positif.'); st.stop()
        else:
            n=st.number_input('Taille n',2,1000000,25,key=p+'n')
            s=st.number_input('Écart-type empirique corrigé s',min_value=0.000001,value=100.,key=p+'s')
            m=st.number_input('Moyenne observée',value=1500.,key=p+'mean')
        mu=st.number_input('Moyenne connue μ',value=1500.,key=p+'mu') if known else 0.
        a=st.slider('Risque α (%)',0.1,50.,5.,0.1,key=p+'a')/100
        if test:
            v0=st.number_input('Variance hypothétique σ₀²',min_value=0.000001,value=10000.,key=p+'v')
            alt=st.radio('Nature du test',['bilateral','gauche','droite'],format_func=lambda x:{'bilateral':'Bilatéral','gauche':'Unilatéral à gauche','droite':'Unilatéral à droite'}[x],key=p+'alt')
    sample_summary(n,m,s)
    if mode=='Observations individuelles':
        from extras import descriptive
        descriptive(p)
    if known: st.latex(rf"\mu={f(mu)}")
    df,total=pivot(n,s,known,m,mu); d=chi2(df)
    df_text=f"n = {n}" if known else f"n − 1 = {n} − 1 = {df}"
    df_symbol="n" if known else "n-1"
    A=r'\sum_{i=1}^n(X_i-\mu)^2' if known else r'(n-1)S^2'
    B=r'(n-1)s^2+n(\bar x-\mu)^2' if known else r'(n-1)s^2'
    sub=rf'{n-1}\times {f(s*s)}+{n}\times({f(m)}-({f(mu)}))^2' if known else rf'{n-1}\times {f(s*s)}'
    def numerator():
        if known:
            st.latex(rf'\sum_{{i=1}}^n(x_i-\mu)^2={B}={sub}\approx {f(total)}')
    if not test:
        ql=d.ppf(a/2); qh=d.isf(a/2); lo=total/qh; hi=total/ql
        for label,l,h in [('Variance',lo,hi),('Écart-type',math.sqrt(lo),math.sqrt(hi))]:
            st.subheader(label); cols=st.columns(3); cols[0].metric('Borne inférieure',f'{l:.4f}'.rstrip('0').rstrip('.')); cols[1].metric('Borne supérieure',f'{h:.4f}'.rstrip('0').rstrip('.')); cols[2].metric('Largeur',f'{h-l:.4f}'.rstrip('0').rstrip('.'))
            fig=go.Figure(go.Scatter(x=[l,h],y=[0,0],mode='lines+markers',line=dict(width=5,color='#2459a6'))); fig.update_yaxes(visible=False); st.plotly_chart(layout(fig,label,height=200),use_container_width=True)
        with st.expander('Solution',expanded=True):
            st.write(f'Sous l’hypothèse de normalité, la moyenne étant {"connue" if known else "inconnue"}, la statistique suit une loi du khi-deux à {df_text} degrés de liberté :')
            st.latex(rf'Q=\frac{{{A}}}{{\sigma^2}}\sim\chi^2_{{{df_symbol}}}=\chi^2_{{{df}}}')
            st.latex(rf'IC_{{1-\alpha}}(\sigma^2)=\left[\frac{{{A}}}{{\chi^2_{{{df_symbol};1-\alpha/2}}}}\ ;\ \frac{{{A}}}{{\chi^2_{{{df_symbol};\alpha/2}}}}\right]')
            st.latex(rf'\alpha={f(a)},\quad \alpha/2={f(a/2)},\quad \nu={df_symbol}={df}')
            st.latex(rf'\chi^2_{{{df};{f(1-a/2)}}}\approx {f(qh)},\qquad \chi^2_{{{df};{f(a/2)}}}\approx {f(ql)}')
            st.write('Après observation :'); numerator()
            st.latex(rf'IC_{{{pct(1-a)}}}(\sigma^2)=\left[\frac{{{B}}}{{\chi^2_{{{df};{f(1-a/2)}}}}}\ ;\ \frac{{{B}}}{{\chi^2_{{{df};{f(a/2)}}}}}\right]')
            st.write('En substituant les valeurs observées et les quantiles :')
            st.latex(rf'n={n},\qquad s={f(s)},\qquad s^2=({f(s)})^2={f(s*s)}')
            raw=rf'({n}-1)\times({f(s)})^2'
            squared=rf'{n-1}\times {f(s*s)}'
            if known:
                raw+=rf'+{n}\times({f(m)}-({f(mu)}))^2'
                squared+=rf'+{n}\times {f((m-mu)**2)}'
            def bounds(num):
                return rf'\left[\frac{{{num}}}{{{f(qh)}}}\ ;\ \frac{{{num}}}{{{f(ql)}}}\right]'
            st.latex(rf'\begin{{aligned}}IC_{{{pct(1-a)}}}(\sigma^2)&\approx {bounds(raw)}\\[6pt]&\approx {bounds(squared)}\\[6pt]&\approx {bounds(f(total))}\\[6pt]&\approx\left[{f(lo)}\ ;\ {f(hi)}\right]\end{{aligned}}')
            st.latex(rf'\boxed{{IC_{{{pct(1-a)}}}(\sigma^2)\approx[{f(lo)}\ ;\ {f(hi)}]}}')
            st.write('La racine carrée étant croissante, on déduit :'); st.latex(rf'IC_{{{pct(1-a)}}}(\sigma)\approx[\sqrt{{{f(lo)}}}\ ;\ \sqrt{{{f(hi)}}}]'); st.latex(rf'\boxed{{IC_{{{pct(1-a)}}}(\sigma)\approx[{f(math.sqrt(lo))}\ ;\ {f(math.sqrt(hi))}]}}')
        from ci_link import show
        show("vic_link_",a,total/df,0,d,layout,param="var",total=total,df=df)
        return
    z=total/v0; ql=d.ppf(a/2 if alt=='bilateral' else a); qh=d.isf(a/2 if alt=='bilateral' else a)
    bounds,pv=tails(d,z,alt); reject=z<ql if alt=='gauche' else z>qh if alt=='droite' else z<ql or z>qh
    cols=st.columns(4); cols[0].metric('Statistique observée',f'{z:.4f}'.rstrip('0').rstrip('.')); cols[1].metric('p-value',f'{pv:.6g}'); cols[2].metric('Seuil α',percent(a)); cols[3].metric('Décision','Rejet' if reject else 'Non-rejet')
    view=st.radio('Surface à afficher',['Régions critiques','p-value','Superposition'],horizontal=True,key=p+'view')
    crit=([ql,qh] if alt=='bilateral' else [ql] if alt=='gauche' else [qh])
    end=max(d.isf(.0001),z*1.05,*[b*1.05 for b in bounds if np.isfinite(b)])
    x=np.unique(np.r_[np.linspace(0,end,1800),np.linspace(0,d.isf(.0001),1500),crit,[b for b in bounds if np.isfinite(b)],z]); fig=go.Figure()
    def shade(bs,label,color):
        masks=[x<=bs[0],x>=bs[-1]] if alt=='bilateral' else [x<=bs[0]] if alt=='gauche' else [x>=bs[0]]
        for i,mask in enumerate(masks):
            fig.add_trace(go.Scatter(x=x[mask],y=d.pdf(x[mask]),fill='tozeroy',mode='lines',line=dict(width=0),fillcolor=color,name=label,showlegend=i==0))
    if view!='p-value':
        shade(crit,'Région de rejet (α)','rgba(217,119,6,.35)')
        for q in crit: fig.add_vline(x=q,line_dash='dash',line_color='#b45309',annotation_text=f'Crit. {q:.3f}')
    if view!='Régions critiques':
        shade(bounds,'Surface de p-value','rgba(190,24,93,.30)')
        for b in bounds:
            if np.isfinite(b) and b!=z: fig.add_vline(x=b,line_dash='dot',line_color='#be185d',annotation_text=f'{b:.3f}')
    fig.add_trace(go.Scatter(x=x,y=d.pdf(x),line=dict(color='#2459a6',width=3),name='Densité sous H₀')); fig.add_vline(x=z,line_color='#be185d',annotation_text=f'Obs. {z:.3f}')
    st.plotly_chart(layout(fig,'Statistique Q','Densité',520),use_container_width=True)
    method=st.radio('Méthode de résolution',['Valeurs critiques','p-value'],horizontal=True,key=p+'method')
    with st.expander('Solution',expanded=True):
        h0,h1={'bilateral':('=',r'\neq'),'gauche':(r'\ge','<'),'droite':(r'\le','>')}[alt]
        st.markdown('**i) Les hypothèses du test :**'); st.latex(rf'\begin{{cases}}H_0:\sigma^2 {h0} {f(v0)}\\H_1:\sigma^2 {h1} {f(v0)}\end{{cases}}')
        st.markdown('**ii) Statistique de test**'); st.write(f'Puisque la population est normale et que sa moyenne est {"connue" if known else "inconnue"}, la statistique suit une loi du khi-deux à {df_text} degrés de liberté à la frontière de H₀ :')
        st.latex(rf'Q=\frac{{{A}}}{{\sigma_0^2}}\sim\chi^2_{{{df_symbol}}}=\chi^2_{{{df}}}'); st.write('Après observation :'); numerator(); st.latex(rf'Q_{{\mathrm{{obs}}}}=\frac{{{B}}}{{\sigma_0^2}}=\frac{{{f(total)}}}{{{f(v0)}}}\approx {f(z)}')
        from types import SimpleNamespace
        from decision import decision
        r=SimpleNamespace(alternative=alt,alpha=a,statistic=z,pvalue=pv,critical=(ql,qh) if alt=='bilateral' else (ql,) if alt=='gauche' else (qh,),reject=reject)
        decision(r, method=='p-value', 'la variance', f'{v0:g}'.replace('.',','), chi_df=df, chi_dist=d)

