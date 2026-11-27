from core.formatting import percent
import numpy as np
import streamlit as st
import plotly.graph_objects as go
from scipy.stats import norm,t
from core.power import bounds,rejection,coverage
from details import f

def descriptive(prefix):
    from core.stats import observations_from_text
    try: a=observations_from_text(st.session_state[prefix+'raw'])
    except (ValueError,KeyError): return
    n=len(a); m=a.mean(); s=a.std(ddof=1)
    with st.expander('Solution — calcul des statistiques empiriques',expanded=True):
        st.latex(rf'\bar x=\frac{{\sum_{{i=1}}^n x_i}}{{n}}=\frac{{{f(a.sum())}}}{{{n}}}\approx {f(m)}')
        if n<=20:
            st.latex(r'\sum_{i=1}^n(x_i-\bar x)^2='+ '+'.join(rf'({f(x)}-({f(m)}))^2' for x in a))
        st.latex(rf's^2=\frac{{\sum_{{i=1}}^n(x_i-\bar x)^2}}{{n-1}}\approx\frac{{{f(((a-m)**2).sum())}}}{{{n-1}}}\approx {f(s*s)}')
        st.latex(rf's=\sqrt{{s^2}}\approx\sqrt{{{f(s*s)}}}\approx {f(s)}')

def power_page(layout):
    st.title('Erreurs de première et deuxième espèce et puissance')
    st.caption('Modèle exact : population normale, écart-type σ connu, observations indépendantes.')
    with st.sidebar:
        st.subheader('Paramètres du test')
        n=st.number_input('Taille n',2,1000000,100,key='pow_n'); sigma=st.number_input('σ connu',min_value=.000001,value=120.,key='pow_sigma'); mu0=st.number_input('μ₀',value=800.,key='pow_mu0')
        alt=st.radio('Nature du test',['gauche','droite','bilateral'],format_func=lambda x:{'gauche':'Unilatéral gauche','droite':'Unilatéral droit','bilateral':'Bilatéral'}[x],key='pow_alt')
        mode=st.radio('Règle maintenue fixe',['Seuil α','Bornes de rejet de X̄'],index=1,key='pow_mode')
        se=sigma/np.sqrt(n)
        if mode=='Seuil α':
            alpha=st.number_input('α',min_value=.000001,max_value=.999999,value=.05,format='%.6f',key='pow_alpha'); lo,hi=bounds(n,sigma,mu0,alpha,alt)
        elif alt=='gauche': lo=-np.inf; hi=st.number_input('Rejeter si X̄ ≤',value=mu0-2*se,key='pow_left')
        elif alt=='droite': hi=np.inf; lo=st.number_input('Rejeter si X̄ ≥',value=mu0+2*se,key='pow_right')
        else:
            lo=st.number_input('Borne inférieure',value=mu0-2*se,key='pow_lo'); hi=st.number_input('Borne supérieure',value=mu0+2*se,key='pow_hi')
            if lo>=hi: st.error('Les bornes doivent être ordonnées.'); st.stop()
        if alt=='bilateral':
            left=st.number_input('Vraie moyenne μ₁ < μ₀',value=mu0-5*se,key='pow_bilateral_left')
            right=st.number_input('Vraie moyenne μ₂ > μ₀',value=mu0+5*se,key='pow_bilateral_right')
        else:
            mu1=st.number_input('Vraie moyenne μ₁ sous H₁',value=mu0+(-5 if alt=='gauche' else 5)*se,key='pow_mu1_'+alt)
    if alt=='bilateral':
        if not left<mu0<right:
            st.warning('Choisir μ₁ < μ₀ < μ₂.'); return
        common_range=[min(left,mu0,lo)-4*se,max(right,mu0,hi)+4*se]
        for m,label in [(left,'Cas 1 — μ₁ < μ₀'),(right,'Cas 2 — μ₂ > μ₀')]:
            st.header(label)
            power_case(layout,n,sigma,mu0,m,lo,hi,alt,mode,common_range)
        st.subheader('Comparaison des deux puissances')
        st.dataframe([{'Vraie moyenne':m,'α':rejection(n,sigma,mu0,lo,hi,alt),'β':1-rejection(n,sigma,m,lo,hi,alt),'π':rejection(n,sigma,m,lo,hi,alt)} for m in (left,right)],hide_index=True)
        return
    power_case(layout,n,sigma,mu0,mu1,lo,hi,alt,mode)

def power_case(layout,n,sigma,mu0,mu1,lo,hi,alt,mode,common_range=None):
    se=sigma/np.sqrt(n)
    if not ((alt=='gauche' and mu1<mu0) or (alt=='droite' and mu1>mu0) or (alt=='bilateral' and mu1!=mu0)):
        st.warning('Choisir une valeur de μ₁ appartenant à H₁.'); return
    alpha=float(rejection(n,sigma,mu0,lo,hi,alt)); power=float(rejection(n,sigma,mu1,lo,hi,alt)); beta=1-power
    for col,label,v in zip(st.columns(3),['Erreur I — α','Erreur II — β(μ₁)','Puissance — π(μ₁)'],[alpha,beta,power]): col.metric(label,f'{v:.6%}')
    st.caption('À seuil α fixe, les bornes changent avec n. À bornes fixes, α change avec n.')
    finite=[v for v in [lo,hi] if np.isfinite(v)]; x=np.unique(np.r_[np.linspace(min(mu0,mu1,*finite)-4*se,max(mu0,mu1,*finite)+4*se,1800),np.linspace(mu0-4*se,mu0+4*se,500),np.linspace(mu1-4*se,mu1+4*se,500),finite]); reject=(x<=hi) if alt=='gauche' else (x>=lo) if alt=='droite' else ((x<=lo)|(x>=hi))
    fig=go.Figure()
    for m,label,color in [(mu0,'Sous H₀','#2459a6'),(mu1,'Sous H₁','#16836a')]:
        y=norm.pdf(x,m,se); fig.add_trace(go.Scatter(x=x,y=y,name=label,line=dict(color=color,width=3)))
        masks=[(reject,'α' if m==mu0 else 'π', 'rgba(220,90,40,.30)' if m==mu0 else 'rgba(22,131,106,.25)')]
        if m==mu1: masks.append((~reject,'β','rgba(130,70,180,.30)'))
        for mask,name,fill in masks:
            for j,idx in enumerate(np.split(np.flatnonzero(mask),np.where(np.diff(np.flatnonzero(mask))>1)[0]+1)):
                if len(idx)>1: fig.add_trace(go.Scatter(x=x[idx],y=y[idx],fill='tozeroy',mode='lines',line=dict(width=0),fillcolor=fill,name=name,showlegend=j==0))
    for c in finite: fig.add_vline(x=c,line_dash='dash',annotation_text=f'{c:.4g}')
    if common_range is not None: fig.update_xaxes(range=common_range)
    st.plotly_chart(layout(fig,'Moyenne empirique X̄','Densité',500),use_container_width=True,key=f'power_density_{mu1}')
    st.subheader('Fonction de puissance')
    grid=np.linspace(min(mu0,mu1,*finite)-5*se,max(mu0,mu1,*finite)+5*se,500); fig=go.Figure(go.Scatter(x=grid,y=rejection(n,sigma,grid,lo,hi,alt),name='π(μ)',line=dict(width=3))); fig.add_scatter(x=[mu0,mu1],y=[alpha,power],mode='markers',name='Valeurs choisies'); fig.update_yaxes(range=[0,1.03]); st.plotly_chart(layout(fig,'Vraie moyenne μ','Probabilité de rejet'),use_container_width=True,key=f'power_function_{mu1}')
    with st.expander('Solution',expanded=True):
        h0,h1={'gauche':(r'\geq','<'),'droite':(r'\leq','>'),'bilateral':('=',r'\neq')}[alt]
        st.latex(rf'\begin{{cases}}H_0:\mu {h0} {f(mu0)}\\H_1:\mu {h1} {f(mu0)}\end{{cases}}')
        st.latex(rf'\bar X\sim\mathcal N(\mu,\sigma^2/n),\qquad \sigma/\sqrt n={f(sigma)}/\sqrt{{{n}}}\approx {f(se)}')
        event=rf'\bar X< {f(hi)}' if alt=='gauche' else rf'\bar X> {f(lo)}' if alt=='droite' else rf'\bar X< {f(lo)}\ \text{{ou}}\ \bar X> {f(hi)}'
        st.latex(r'\text{Rejet de }H_0\iff '+event)
        for m,name,val in [(mu0,r'\alpha',alpha),(mu1,rf'\pi({f(mu1)})',power)]:
            st.write('Erreur de première espèce (à la frontière de H₀) :' if m==mu0 else 'Puissance sous la valeur alternative choisie :')
            def term(c): return rf'\frac{{{f(c)}-({f(m)})}}{{{f(se)}}}'
            if alt=='gauche': expr=rf'F_Z\left({term(hi)}\right)'; num=rf'F_Z({f((hi-m)/se)})'
            elif alt=='droite': expr=rf'1-F_Z\left({term(lo)}\right)'; num=rf'1-F_Z({f((lo-m)/se)})'
            else: expr=rf'1-\left[F_Z\left({term(hi)}\right)-F_Z\left({term(lo)}\right)\right]'; num=rf'1-[F_Z({f((hi-m)/se)})-F_Z({f((lo-m)/se)})]'
            st.latex(rf'\begin{{aligned}}{name}&=P_{{{f(m)}}}({event})\\&={expr}\\&\approx {num}\\&\approx {f(val)}\end{{aligned}}')
        st.latex(rf'\boxed{{\beta({f(mu1)})=1-\pi({f(mu1)})\approx {f(beta)}}}')
    st.subheader('Effet de la taille de l’échantillon')
    rows=[]
    for nn in sorted(set([max(2,n//2),n,min(1000000,n*2),min(1000000,n*4)])):
        l,h=bounds(nn,sigma,mu0,alpha,alt) if mode=='Seuil α' else (lo,hi)
        aa=rejection(nn,sigma,mu0,l,h,alt); pp=rejection(nn,sigma,mu1,l,h,alt); rows.append({'n':nn,'α':aa,'β':1-pp,'π':pp})
    st.dataframe(rows,hide_index=True,use_container_width=True)

def supplementary(layout):
    st.title('Explorations supplémentaires')
    tab1,tab2=st.tabs(['Normale et Student','Simulation des intervalles de confiance'])
    with tab1:
        st.write('Modifiez les degrés de liberté pour observer la convergence de la loi de Student vers la loi normale centrée réduite.')
        def from_slider():
            st.session_state.student_df_input=st.session_state.student_df_slider
        def from_input():
            st.session_state.student_df_slider=min(1000,st.session_state.student_df_input)
        if 'student_df_input' not in st.session_state: st.session_state.student_df_input=5
        if 'student_df_slider' not in st.session_state: st.session_state.student_df_slider=5
        c1,c2=st.columns([2,1])
        with c1: st.slider('Degrés de liberté (ν)',1,1000,key='student_df_slider',on_change=from_slider)
        with c2: df=st.number_input('Saisie directe de ν',min_value=1,max_value=1000000,step=1,key='student_df_input',on_change=from_input)
        st.latex(rf'T\sim t_{{\nu}}=t_{{{df}}}')
        x=np.linspace(-5,5,1000)
        fig=go.Figure(go.Scatter(x=x,y=norm.pdf(x),name='Normale N(0,1)',line=dict(width=3,dash='dash',color='#475569')))
        fig.add_scatter(x=x,y=t.pdf(x,df),name=f'Student ({df} ddl)',line=dict(width=3,color='#2563eb'))
        fig=layout(fig,'Statistique','Densité'); fig.update_xaxes(range=[-5,5]); fig.update_yaxes(range=[0,.43]); st.plotly_chart(fig,use_container_width=True)
        st.write('La loi de Student est symétrique autour de zéro. Pour de faibles degrés de liberté, ses queues sont plus épaisses que celles de la loi normale. Lorsque ν augmente, les deux courbes se rapprochent.')
        st.latex(r't_\nu\xrightarrow[\nu\to\infty]{d}\mathcal N(0,1)')
        with st.expander('Comparer plusieurs lois de Student',expanded=True):
            dfs=st.multiselect('Degrés de liberté',[1,2,3,5,10,20,30,60,100,200,500,1000],default=[3,10,30])
            multi=go.Figure(go.Scatter(x=x,y=norm.pdf(x),name='Normale N(0,1)',line=dict(width=3,dash='dash',color='#475569')))
            for d in dfs: multi.add_scatter(x=x,y=t.pdf(x,d),name=f'Student ({d})')
            multi=layout(multi,'Statistique','Densité'); multi.update_xaxes(range=[-5,5]); multi.update_yaxes(range=[0,.43]); st.plotly_chart(multi,use_container_width=True)
    with tab2:
        st.write('Chaque intervalle provient d’un nouvel échantillon indépendant. La moyenne vraie reste fixe ; les intervalles changent.')
        n=st.number_input('Taille de chaque échantillon',2,1000000,25); mu=st.number_input('Vraie moyenne',value=1500.); sigma=st.number_input('Vrai écart-type',min_value=.000001,value=100.); c=st.slider('Confiance (%)',50,99,95)/100; known=st.radio('Écart-type',['Connu','Inconnu'])=='Connu'; seed=st.number_input('Graine de simulation',0,2147483647,42); count=st.radio('Nombre d’intervalles',[100,200],index=1)
        lo,hi=coverage(n,mu,sigma,c,count,seed,known); hit=(lo<=mu)&(mu<=hi); st.metric('Proportion des intervalles contenant μ',percent(hit.mean())); fig=go.Figure()
        for ok,color in [(True,'#16836a'),(False,'#be185d')]:
            xx=[]; yy=[]
            for i in np.flatnonzero(hit==ok): xx.extend([lo[i],hi[i],None]); yy.extend([i+1,i+1,None])
            fig.add_scatter(x=xx,y=yy,mode='lines',line=dict(color=color,width=2),name='Contient μ' if ok else 'Ne contient pas μ')
        fig.add_vline(x=mu,line_dash='dash',annotation_text='Vraie μ'); st.plotly_chart(layout(fig,'Valeur de μ','Échantillon',650),use_container_width=True)
        st.caption('La fréquence observée fluctue autour du niveau nominal. Modifier la graine produit de nouveaux échantillons.')
