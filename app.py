from core.formatting import percent
import numpy as np
import streamlit as st
import plotly.graph_objects as go
from scipy.stats import norm, t
from core.stats import mean_test, mean_ci, observations_from_text

st.set_page_config(page_title='ECN1260 | Laboratoire statistique', layout='wide')
st.markdown('''<style>.block-container{max-width:1150px;padding-top:2rem} [data-testid="stMetricValue"]{font-size:1.65rem} h1{letter-spacing:-.035em}
[data-testid="stLatex"], [data-testid="stLatex"] > div {height:auto !important; max-height:none !important; overflow:visible !important;}
.katex-display {display:block; height:auto !important; max-height:none !important; overflow-x:auto !important; overflow-y:hidden; padding:0.85em 0.15em; margin:0.4em 0;}
.katex-display > .katex {overflow:visible !important; padding:0.2em 0;}
.katex-display .katex-html {overflow:visible !important;}
</style>''',unsafe_allow_html=True)
PAGES=['Tests d’hypothèses','p-value','Intervalles de confiance','Test sur la variance','IC variance et écart-type','Guide','Puissance et erreurs','Explorations supplémentaires']
st.sidebar.title('ECN1260')
st.sidebar.caption('Laboratoire d’inférence statistique')
category=st.sidebar.radio('Paramètre statistique',['Moyenne','Variance et écart-type','Proportion'])
menus={'Moyenne':[PAGES[i] for i in (0,1,2,6,7,5)],'Variance et écart-type':PAGES[3:5],'Proportion':['Test sur la proportion','p-value de la proportion','IC de la proportion']}
page=st.sidebar.radio('Module',menus[category],key='navigation_'+category)
# Preserve widget values when navigating away from a module.
for k in list(st.session_state):
    if k.startswith(('test_','pv_','ci_','var_','vic_','pow_','prop_')): st.session_state[k]=st.session_state[k]

def inputs(prefix, test=True):
    empirical=None
    with st.sidebar:
        st.divider(); st.subheader('Paramètres du module')
        normal=st.radio('Population',['Normale','Non normale'],key=prefix+'normal')=='Normale'
        known=st.radio('Écart-type de la population',['σ connu','σ inconnu'],key=prefix+'law').startswith('σ connu')
        mode=st.radio('Données',['Statistiques résumées','Observations individuelles'],key=prefix+'mode')
        if mode=='Statistiques résumées':
            n=st.number_input('Taille n',2,1000000,30,key=prefix+'n')
            m=st.number_input('Moyenne observée',value=23.89,format='%.4f',key=prefix+'mean')
            s=st.number_input('σ connu' if known else 's corrigé (n−1)',min_value=0.000001,value=2.4,format='%.6f',key=prefix+'spread')
        else:
            raw=st.text_area('Observations (point décimal)', '23 24 25 22 26 24 23 25',key=prefix+'raw')
            try: a=observations_from_text(raw)
            except ValueError as e: st.error(str(e)); st.stop()
            n=len(a); m=float(a.mean()); s=float(a.std(ddof=1)); empirical=s
            if known: s=st.number_input('σ connu',min_value=0.000001,value=2.4,key=prefix+'sigma')
            st.caption(f'n = {n} · moyenne = {m:.4f}')
        mu=0.; alt='bilateral'
        if test:
            mu=st.number_input('Valeur nulle μ₀',value=24.28,format='%.4f',key=prefix+'mu')
            alt=st.radio('Nature du test',['bilateral','gauche','droite'],format_func=lambda a:{'bilateral':'Bilatéral : μ ≠ μ₀','gauche':'Unilatéral gauche : μ < μ₀','droite':'Unilatéral droit : μ > μ₀'}[a],key=prefix+'alt')
        alpha=st.slider('Seuil α (%)' if test else 'Risque α (%)',0.1,50.,5.,0.1,key=prefix+'alpha')/100
        if st.checkbox('Saisie précise de α',key=prefix+'precise'):
            alpha=st.number_input('α (en proportion)',min_value=.000001,max_value=.999999,value=.05,format='%.6f',key=prefix+'exact')
    if not normal:
        st.warning("Approximation asymptotique : observations i.i.d., variance finie et positive. Une grande taille ne garantit pas à elle seule une bonne approximation.")
    st.session_state[prefix+"empirical"] = empirical if known else s
    try: return mean_test(n,m,s,mu,known,alt,alpha,normal)
    except ValueError as e: st.error(str(e)); st.stop()

def sample_summary(r,prefix):
    from details import sample_summary
    sample_summary(r.n,r.mean,st.session_state.get(prefix+'empirical'),r.spread if r.known else None)
    if st.session_state.get(prefix+'mode')=='Observations individuelles':
        from extras import descriptive
        descriptive(prefix)

def layout(fig,xlabel,ylabel='',height=470):
    fig.update_layout(template='plotly_white',height=height,margin=dict(l=55,r=35,t=35,b=55),paper_bgcolor='rgba(0,0,0,0)',plot_bgcolor='rgba(0,0,0,0)',font=dict(color='#334155'),legend=dict(orientation='h',y=-.22),hovermode='closest')
    fig.update_xaxes(title=xlabel,showgrid=False,zeroline=False,showline=True,linecolor='#94a3b8')
    fig.update_yaxes(title=ylabel,showgrid=False,zeroline=False)
    return fig

def distribution(r,view):
    d=norm if r.normal_reference else t(r.df); z=r.statistic
    bound=max(4.,abs(z)*1.12,max(abs(c) for c in r.critical)*1.15)
    x=np.unique(np.r_[np.linspace(-bound,bound,1801),np.linspace(-4,4,1001),r.critical,z,-z]); x=x[(x>=-bound)&(x<=bound)]
    f=go.Figure()
    def shade(lo,hi,name,color,group):
        xx=x[(x>=lo)&(x<=hi)]
        if len(xx)>1: f.add_trace(go.Scatter(x=xx,y=d.pdf(xx),fill='tozeroy',mode='lines',line=dict(width=0),fillcolor=color,name=name,legendgroup=group,showlegend=not any(tr.legendgroup==group for tr in f.data),hoverinfo='skip'))
    if view in ('critical','both'):
        if r.alternative!='droite': shade(-bound,r.critical[0],'Région de rejet (α)','rgba(217,119,6,.32)','crit')
        if r.alternative!='gauche': shade(r.critical[-1],bound,'Région de rejet (α)','rgba(217,119,6,.32)','crit')
    if view in ('p','both'):
        if r.alternative=='bilateral': shade(-bound,-abs(z),'Surface de p-value','rgba(190,24,93,.30)','p'); shade(abs(z),bound,'Surface de p-value','rgba(190,24,93,.30)','p')
        elif r.alternative=='gauche': shade(-bound,z,'Surface de p-value','rgba(190,24,93,.30)','p')
        else: shade(z,bound,'Surface de p-value','rgba(190,24,93,.30)','p')
    f.add_trace(go.Scatter(x=x,y=d.pdf(x),mode='lines',line=dict(color='#2459a6',width=3),name='Densité sous H₀'))
    if view in ('critical','both'):
        for c in r.critical: f.add_vline(x=c,line_dash='dash',line_color='#b45309',annotation_text=f'Crit. {c:.3f}',annotation_position='top left')
    f.add_vline(x=z,line_color='#be185d',line_width=2,annotation_text=f'Obs. {z:.3f}',annotation_position='top right')
    f.update_yaxes(range=[0,float(d.pdf(0))*1.25]); f.update_xaxes(range=[-bound,bound])
    return layout(f,'Statistique Z' if r.normal_reference else 'Statistique T','Densité',520)

def solution(r, by_p=False):
    symbol='Z' if r.normal_reference else 'T'
    obs=symbol+r'_{\mathrm{obs}}'
    s=r'\sigma' if r.known else 'S'
    observed_s=r'\sigma' if r.known else 's'
    law=r'\mathcal N(0,1)' if r.normal_reference else rf't_{{n-1}}=t_{{{r.df}}}'
    h0,h1={'bilateral':('=',r'\neq'),'gauche':(r'\ge','<'),'droite':(r'\le','>')}[r.alternative]
    from core.formatting import fmt
    def num(x):
        return f'{x:g}'.replace('.',r'{,}')
    def prob(x):
        return f'{x:.12g}'.replace('.',r'{,}')
    mu=num(r.mu0); level=f'{100*r.alpha:g} %'.replace('.',',')
    st.markdown('**i) Les hypothèses du test :**')
    st.latex(rf'\begin{{cases}} H_0:\ \mu {h0} {mu},\\ H_1:\ \mu {h1} {mu}.\end{{cases}}')
    st.markdown('**ii) Statistique de test**')
    boundary='sous H₀' if r.alternative=='bilateral' else 'à la frontière de H₀ (μ = μ₀)'
    if not r.normal:
        st.write('La population n’est pas supposée normale. Sous les conditions du théorème central limite'+(' et du théorème de Slutsky' if not r.known else '')+', la statistique converge en loi vers la normale centrée et réduite lorsque n tend vers l’infini.')
    elif r.known:
        st.write('Puisque la population suit une loi normale et que son écart-type est connu, la statistique suit exactement une loi normale centrée et réduite.')
    else:
        st.write(f'Puisque la population suit une loi normale et que son écart-type est inconnu, la statistique suit une loi de Student à n − 1 = {r.n} − 1 = {r.df} degrés de liberté.')
    condition=r'\text{sous }H_0' if r.alternative=='bilateral' else r'\mu=\mu_0'
    arrow=r'\sim' if r.normal else r'\xrightarrow[n\to\infty]{d}'
    st.latex(rf'{symbol}=\frac{{\bar X-\mu_0}}{{{s}/\sqrt n}}{arrow} {law}\qquad ({condition})')
    st.write('Après observation :')
    m0=fmt(r.mu0); m0=rf'\left({m0}\right)' if r.mu0<0 else m0
    st.latex(rf'{obs}=\frac{{\bar x-\mu_0}}{{{observed_s}/\sqrt n}}=\frac{{{fmt(r.mean)}-{m0}}}{{{fmt(r.spread)}/\sqrt{{{r.n}}}}}\approx\frac{{{fmt(r.mean-r.mu0)}}}{{{fmt(r.se,6)}}}\approx {fmt(r.statistic)}')
    from decision import decision
    decision(r, by_p, 'la moyenne', f'{r.mu0:g}'.replace('.',','))

if category=='Proportion':
    from proportion import proportion_page
    proportion_page(page,distribution,layout)
elif page==PAGES[0] or page==PAGES[1]:
    is_p=page==PAGES[1]; r=inputs('pv_' if is_p else 'test_')
    st.title(page); st.caption('Inférence sur une moyenne · '+('Normale asymptotique' if not r.normal else 'Loi normale exacte' if r.known else f'Student — {r.df} degrés de liberté'))
    sample_summary(r,'pv_' if is_p else 'test_')
    if is_p: st.write('La p-value est une probabilité de queue sous H₀, calculée à la frontière pour un test unilatéral. À données et alternative fixes, elle ne dépend pas de α.')
    cols=st.columns(4); cols[0].metric('Statistique observée',f'{r.statistic:.4f}'.rstrip('0').rstrip('.')); cols[1].metric('p-value',f'{r.pvalue:.6g}'); cols[2].metric('Seuil α',percent(r.alpha)); cols[3].metric('Décision','Rejet' if r.reject else 'Non-rejet')
    view=st.radio('Surface à afficher',['p','both'] if is_p else ['critical','both','p'],format_func=lambda v:{'p':'p-value','both':'Superposition','critical':'Régions critiques'}[v],horizontal=True,key=('pv_' if is_p else 'test_')+'view')
    st.plotly_chart(distribution(r,view),use_container_width=True,config={'displaylogo':False})
    if is_p:
        st.subheader('Effet du seuil α à données fixes'); st.dataframe([{'α':percent(a),'p-value':f'{r.pvalue:.6g}','Décision':'Rejet' if r.pvalue<a else 'Non-rejet'} for a in [.001,.01,.025,.05,.10,.20]],hide_index=True,use_container_width=True)
    with st.expander('Solution',expanded=True): solution(r, by_p=is_p)
elif page==PAGES[2]:
    r=inputs('ci_',False); conf=1-r.alpha; lo,hi,q=mean_ci(r,conf)
    st.title('Intervalles de confiance'); st.caption('Intervalle bilatéral pour la moyenne')
    sample_summary(r,'ci_')
    cols=st.columns(4)
    for c,label,val in zip(cols,['Confiance','Borne inférieure','Borne supérieure','Largeur'],[percent(conf),f'{lo:.4f}'.rstrip('0').rstrip('.'),f'{hi:.4f}'.rstrip('0').rstrip('.'),f'{hi-lo:.4f}'.rstrip('0').rstrip('.')]): c.metric(label,val)
    f=go.Figure(go.Scatter(x=[lo,r.mean,hi],y=[0,0,0],mode='lines+markers',line=dict(color='#2459a6',width=5),marker=dict(size=[10,12,10]),showlegend=False)); f.update_yaxes(visible=False,range=[-1,1]); f.update_xaxes(range=[lo-(hi-lo)*.2,hi+(hi-lo)*.2]); st.plotly_chart(layout(f,'Valeur de μ',height=220),use_container_width=True)
    st.subheader('Expérience : toutes choses égales par ailleurs')
    effect=st.radio('Paramètre à faire varier',['Taille n','Niveau de confiance','Écart-type'],horizontal=True,key='ci_effect')
    if effect=='Taille n':
        ns=sorted(set([max(2,r.n//4),max(2,r.n//2),r.n,min(1000000,r.n*2),min(1000000,r.n*4)])); cases=[(n,r.spread,conf,f'n = {n}') for n in ns]; st.caption('Moyenne, écart-type et confiance fixes. Avec Student, les degrés de liberté varient aussi.')
    elif effect=='Niveau de confiance': cases=[(r.n,r.spread,c,percent(c)) for c in sorted(set([.8,.9,.95,.99,conf]))]; st.caption('Taille, moyenne et écart-type fixes.')
    else: cases=[(r.n,r.spread*k,conf,f'{r.spread*k:.4g}') for k in [.5,.75,1,1.5,2]]; st.caption('Taille, moyenne et confiance fixes.')
    fig=go.Figure(); rows=[]
    for n,s,c,label in cases:
        rr=mean_test(n,r.mean,s,0,r.known,'bilateral',1-c,r.normal); l,h,_=mean_ci(rr,c); rows.append({'Paramètre':label,'Borne inférieure':l,'Borne supérieure':h,'Largeur':h-l}); fig.add_trace(go.Scatter(x=[l,r.mean,h],y=[label]*3,mode='lines+markers',line=dict(color='#2459a6',width=3),marker=dict(size=7),showlegend=False))
    fig.update_yaxes(type='category',categoryorder='array',categoryarray=[v[3] for v in cases],autorange='reversed'); st.plotly_chart(layout(fig,'Valeur de μ',height=360),use_container_width=True); st.dataframe(rows,hide_index=True,use_container_width=True)
    st.metric('Marge d’erreur',f'{q*r.se:.4f}'.rstrip('0').rstrip('.'))
    with st.expander('Solution',expanded=True):
        from details import ci_solution
        ci_solution(r,conf,lo,hi,q)
    from details import planning
    planning(r,conf)
    from ci_link import show
    show("ci_link_",r.alpha,r.mean,r.se,norm if r.normal_reference else t(r.df),layout)
elif page in PAGES[3:5]:
    from details import variance_page
    variance_page(page==PAGES[3],layout)

elif page==PAGES[6]:
    from extras import power_page
    power_page(layout)
elif page==PAGES[7]:
    from extras import supplementary
    supplementary(layout)
else:
    st.title('Guide et hypothèses'); st.markdown('**Test Z :** observations indépendantes, écart-type de population connu ; exact sous normalité, approximation sous conditions du TCL.\n\n**Student :** observations indépendantes et normales pour la loi exacte ; écart-type inconnu estimé avec le dénominateur n−1.\n\nLe non-rejet ne prouve pas H₀. La p-value ne représente pas la probabilité que H₀ soit vraie. Un intervalle bilatéral est dual du test bilatéral correspondant, au même niveau.')
