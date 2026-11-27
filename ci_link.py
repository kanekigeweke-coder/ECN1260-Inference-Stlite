import math
import streamlit as st
import plotly.graph_objects as go
from scipy.stats import norm, chi2

def bounds(center,se,dist,a,alt):
    q=dist.isf(a/2 if alt=='bilateral' else a)
    return (center-q*se if alt!='gauche' else -math.inf, center+q*se if alt!='droite' else math.inf)

def variance_bounds(total,df,a,alt):
    d=chi2(df); tail=a/2 if alt=='bilateral' else a
    return (total/d.isf(tail) if alt!='gauche' else 0.,total/d.ppf(tail) if alt!='droite' else math.inf)

def show(key,a,center,se,dist,layout,param='mu',total=None,df=None):
    st.subheader('Test d’hypothèses à l’aide d’un intervalle de confiance')
    alt=st.radio('Nature du test',['bilateral','gauche','droite'],format_func=lambda x:{'bilateral':'Bilatéral','gauche':'Unilatéral à gauche','droite':'Unilatéral à droite'}[x],key=key+'alt',horizontal=True)
    sym={'mu':r'\mu','p':'p','var':r'\sigma^2'}[param]; name={'mu':'Moyenne','p':'Proportion','var':'Variance'}[param]
    if param=='p': v=st.number_input('Proportion hypothétique',0.000001,.999999,.25,key=key+'v')
    elif param=='var': v=st.number_input('Variance hypothétique',min_value=.000001,value=float(center),key=key+'v')
    else: v=st.number_input('Moyenne hypothétique',value=float(center),key=key+'v')
    l,h=variance_bounds(total,df,a,alt) if param=='var' else bounds(center,se,dist,a,alt)
    from core.formatting import fmt as f, percent, plain
    reject=v<l or v>h
    h0,h1={'bilateral':('=',r'\neq'),'gauche':(r'\geq','<'),'droite':(r'\leq','>')}[alt]
    st.latex(rf'\begin{{cases}}H_0:{sym}{h0}{f(v)}\\H_1:{sym}{h1}{f(v)}\end{{cases}}')
    level=f(100*(1-a),6)
    ic=rf'IC_{{{level}\%}}({sym})'
    left = "[" if math.isfinite(l) else "]"
    right = "]" if math.isfinite(h) else "["
    kind='bilatéral' if alt=='bilateral' else 'unilatéral'
    source='obtenu précédemment' if alt=='bilateral' else 'correspondant à la nature du test'
    st.write(f'Puisque α = {plain(a)}, on utilise l’intervalle de confiance {kind} à {percent(1-a)} {source} :')
    st.latex(rf'{ic}\approx {left}{f(l)}\ ;\ {f(h)}{right}')
    st.write('On rejette H₀ si la valeur hypothétique n’appartient pas à cet intervalle.')
    st.markdown('**Conclusion :**')
    st.write('Puisque :')
    st.latex(rf'{f(v)}'+(r'\notin ' if reject else r'\in ')+ic)
    st.write(('On rejette donc' if reject else 'On ne rejette donc pas')+f' H₀ au seuil de {percent(a)}.')
    relation={'bilateral':'différente de','gauche':'inférieure à','droite':'supérieure à'}[alt]
    st.write(('Les données permettent de conclure que ' if reject else 'Les données ne permettent pas de conclure que ')+f'la {name.lower()} est statistiquement (ou significativement) {relation} {plain(v)}.')
    if param=='p': st.warning('Test de Wald : erreur-type estimée avec p̂. Il peut différer du test de score utilisant p₀. Les bornes brutes sont affichées.');
    finite=[v,center]+[x for x in (l,h) if math.isfinite(x)]; pad=max(max(finite)-min(finite),abs(center)*.01, .0001)*.2
    left=min(finite)-pad; right=max(finite)+pad
    fig=go.Figure(go.Scatter(x=[max(l,left),min(h,right)],y=[0,0],mode='lines+markers',name='IC',line=dict(width=5))); fig.add_trace(go.Scatter(x=[v],y=[0],mode='markers',name='Valeur hypothétique',marker=dict(size=13,color='#be185d'))); fig.update_yaxes(visible=False,range=[-1,1]); fig.update_xaxes(range=[left,right]); st.plotly_chart(layout(fig,name,height=220),use_container_width=True)
