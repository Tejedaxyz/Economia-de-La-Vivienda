"""Figures and numerical results of Lectures in Housing and Labor Economics.
Usage: python figuras_hle.py            (English: ../figures/*.pdf and numbers.txt)
       python figuras_hle.py es         (Spanish: ../figures/es/*.pdf; same numbers, translated labels)
License: MIT. Only figure 1.1 uses data (mx_states_2026q2.csv); every other figure solves a model of the text."""
import sys
from pathlib import Path
import numpy as np, pandas as pd, matplotlib as mpl
mpl.use("Agg"); import matplotlib.pyplot as plt, matplotlib.font_manager as fm, logging
logging.getLogger("fontTools").setLevel(logging.ERROR)
for f in fm.findSystemFonts():
    if "lmroman10-regular" in f: fm.fontManager.addfont(f)
from scipy.optimize import brentq
from scipy.stats import norm
HERE=Path(__file__).resolve().parent; ES="es" in sys.argv[1:]; OUT=HERE.parent/"figures"/("es" if ES else ""); OUT.mkdir(exist_ok=True,parents=True)
mpl.rcParams.update({"font.family":"serif","font.serif":["Latin Modern Roman","DejaVu Serif"],"mathtext.fontset":"cm",
 "axes.formatter.use_mathtext":True,"axes.unicode_minus":False,"font.size":11,"axes.spines.top":False,"axes.spines.right":False,"axes.linewidth":.8,"lines.linewidth":1.6,
 "figure.figsize":(5.4,3.3),"legend.frameon":False,"legend.fontsize":9.5})
BL,G1,G2="black","0.45","0.70"; ACC="#8c2d19"
N=[]
def note(k,v): N.append(f"{k}: {v}")
ESD=[('Mean daily wage of formal jobs, June 2026 (pesos, log scale)', 'Salario medio diario de puestos formales, junio 2026 (pesos, escala log.)'), ('change in local spending caused by housing wealth (percent)', 'cambio del gasto local causado por la riqueza en vivienda (%)'), ('Median house price, 2Q2026\n(million pesos, log scale)', 'Precio mediano de la vivienda, 2T2026\n(millones de pesos, escala log.)'), ('slope of inverse housing supply in the booming city,', 'pendiente de la oferta inversa de vivienda en la ciudad en auge,'), ('housing commitment as a share of earnings,', 'compromiso de vivienda como fracción del ingreso laboral,'), ('distance of the job from the current home,', 'distancia del empleo a la vivienda actual,'), ('landowners in $b$, strong attachment', 'dueños del suelo en $b$, mucho apego'), ('cost relative to land at the center', 'costo relativo al suelo en el centro'), ('efficient moves\nthat do not happen', 'mudanzas eficientes\nque no ocurren'), ('landowners in $b$, weak attachment', 'dueños del suelo en $b$, poco apego'), ('workers in $b$, strong attachment', 'trabajadores en $b$, mucho apego'), ('security conferred by the title,', 'seguridad que da el título,'), ('workers in $b$, weak attachment', 'trabajadores en $b$, poco apego'), ('Owners search no harder locally', 'Misma intensidad de búsqueda'), ('change in employment (percent)', 'cambio del empleo (%)'), ('slope of urban housing costs,', 'pendiente del costo de la vivienda urbana,'), ('density of formal employment,', 'densidad de empleo formal,'), ('years to repay a 20-year loan', 'años para liquidar el crédito'), ('distance of the site to jobs,', 'distancia del sitio a los empleos,'), ('expected return to a vacancy', 'rendimiento esperado de una vivienda vacía'), ('Owners search harder locally', 'Más búsqueda cerca de casa'), ('share of the wage deducted,', 'fracción del salario descontada,'), ('unemployment rate (percent)', 'tasa de desempleo (%)'), ('rent relative to the center', 'renta relativa al centro'), ('one migrant per formal job', 'un migrante por empleo formal'), ('relative to no commitment', 'respecto de no tener compromiso'), ('risk times risk aversion,', 'riesgo por aversión al riesgo,'), ('housing market tightness', 'estrechez del mercado de vivienda'), ('effective risk aversion', 'aversión al riesgo efectiva'), ('first-period resources', 'recursos del primer periodo'), ('lowest acceptable wage', 'menor salario aceptable'), ('quality of prediction,', 'calidad de la predicción,'), (', all income observed', ', se observa todo el ingreso'), ('informal productivity', 'productividad informal'), ('downwardly rigid wage', 'salario rígido a la baja'), ('land cost of the unit', 'costo del suelo de la vivienda'), ('share of days at home', 'fracción de días en casa'), ('(buyers per vacancy)', '(compradores por vivienda vacía)'), ('Higher productivity', 'Mayor productividad'), ('land plus commuting', 'suelo más traslado'), ('share of the shock', 'fracción del choque'), ('cost of a vacancy,', 'costo de una vivienda vacía,'), ('distance to jobs', 'distancia a los empleos'), ('perfect credit:', 'crédito perfecto:'), ('after a rise in', 'tras un aumento de'), ('excluded group,', 'grupo excluido,'), ('included group,', 'grupo incluido,'), ('cost of moving', 'costo de mudarse'), ('Better amenity', 'Mejor amenidad'), ('ownership rate', 'tasa de propiedad'), ('share approved', 'fracción aprobada'), ('market labor,', 'trabajo de mercado,'), ('flexible wage', 'salario flexible'), ('Mexico City', 'Ciudad de México'), ('market rent', 'renta de mercado'), ('no credit:', 'sin crédito:'), ('households', 'hogares'), ('flow value', 'valor por periodo'), ('high wage', 'salario alto'), ('commuting', 'traslado'), ('low wage', 'salario bajo'), ('bid rent', 'renta de postura'), ('hours, ', 'horas, '), ('firms', 'empresas')]
ESX={'renter': 'inquilino', 'owner': 'propietario', 'renters': 'inquilinos', 'owners': 'propietarios', 'all': 'total'}
def tr(s):
    if s in ESX: return ESX[s]
    if s.startswith("rate "): return s.replace("rate ","tasa ",1)
    for a,b in ESD:
        if a in s: s=s.replace(a,b)
    return s
def save(n):
    if ES:
        for t in plt.gcf().findobj(mpl.text.Text):
            if t.get_text(): t.set_text(tr(t.get_text()))
    plt.tight_layout(); plt.savefig(OUT/f"{n}.pdf",metadata={"CreationDate":None}); plt.close()

# ---- 1.1 data
D=pd.read_csv(HERE/"mx_states_2026q2.csv"); x=np.log(D.daily_wage_jun2026); y=np.log(D.median_price_2t2026)
def ols(x,y):
    X=np.column_stack([np.ones(len(x)),x]); XX=np.linalg.inv(X.T@X); b=XX@X.T@y; u=y-X@b
    h=np.einsum("ij,jk,ik->i",X,XX,X); V=XX@(X.T*(np.asarray(u)/(1-h))**2)@X@XX
    return b,np.sqrt(np.diag(V)),np.corrcoef(x,y)[0,1]
b,se,r=ols(x.values,y.values); m=(D.state!="Ciudad de México").values; b2,se2,r2=ols(x.values[m],y.values[m])
note("1.1 all: slope,se,corr",(b[1].round(2),se[1].round(2),round(r,2))); note("1.1 ex CDMX",(b2[1].round(2),se2[1].round(2),round(r2,2)))
note("1.1 sd lnw, sd lnP",(x.std().round(3),y.std().round(3)))
w=D.jobs_jun2026/D.jobs_jun2026.sum(); mu=(w*x).sum(); vw=(w*(x-mu)**2).sum(); note("2 job-weighted var ln w",round(vw,4)); note("2 loss 0.5*a/(1-a)*V, a=.65",round(.5*.65/.35*vw*100,2))
rs=[]; rng=np.random.default_rng(1)
for i in rng.integers(0,32,(5000,32)): rs.append(np.corrcoef(x.values[i],y.values[i])[0,1])
note("1.1 bootstrap 95% corr",np.percentile(rs,[2.5,97.5]).round(2)); note("1 price growth vs jobs growth corr",round(np.corrcoef(D.shf_growth_1s2026_pct,D.jobs_growth_pct)[0,1],2))
note("1 price/wage years min/max/median",(D.price_in_years_of_wage.min().round(1),D.price_in_years_of_wage.max().round(1),D.price_in_years_of_wage.median().round(1)))
fig,ax=plt.subplots(figsize=(5.8,3.9)); ax.scatter(D.daily_wage_jun2026,D.median_price_2t2026/1e6,s=16,c=BL)
g=np.linspace(520,830,50); ax.plot(g,np.exp(b[0]+b[1]*np.log(g))/1e6,c=BL,lw=1.2); ax.plot(g,np.exp(b2[0]+b2[1]*np.log(g))/1e6,c=G1,lw=1.2,ls="--")
lab={"Ciudad de México":("Mexico City",-8,0,"right"),"Baja California Sur":("Baja California Sur",6,3,"left"),"Querétaro":("Querétaro",6,3,"left"),"Tamaulipas":("Tamaulipas",5,-9,"left"),"Nuevo León":("Nuevo León",6,-3,"left"),"Durango":("Durango",6,-4,"left"),"Baja California":("Baja California",6,-2,"left"),"Nayarit":("Nayarit",5,4,"left"),"Morelos":("Morelos",6,3,"left"),"Tlaxcala":("Tlaxcala",6,-4,"left"),"Campeche":("Campeche",5,5,"left"),"Coahuila":("Coahuila",5,-9,"left")}
for s,(t,dx,dy,ha) in lab.items():
    q=D[D.state==s].iloc[0]; ax.annotate(t,(q.daily_wage_jun2026,q.median_price_2t2026/1e6),xytext=(dx,dy),textcoords="offset points",fontsize=8.5,ha=ha)
ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xticks([550,600,650,700,750,800]); ax.set_xticklabels([550,600,650,700,750,800]); ax.set_yticks([.8,1,1.5,2,3]); ax.set_yticklabels([.8,1,1.5,2,3]); ax.minorticks_off()
ax.set_xlabel("Mean daily wage of formal jobs, June 2026 (pesos, log scale)"); ax.set_ylabel("Median house price, 2Q2026\n(million pesos, log scale)"); save("f1_1")

# ---- 1.2 migration thresholds
n0,n1,r=1.0,1.4,.05; y=np.linspace(0,n0/(1+r),100); d=n1-n0
fig,ax=plt.subplots(); ax.axhline(d/(1+r),c=BL); ax.plot(y,y*d/n1,c=BL,ls="--"); ax.fill_between(y,y*d/n1,d/(1+r),color="0.9")
ax.text(.03,d/(1+r)+.012,r"perfect credit: $\kappa=\Delta/(1+r)$",fontsize=10); ax.text(.56,.13,r"no credit: $\kappa=y\Delta/n_1$",fontsize=10,ha="left"); ax.text(.22,.22,"efficient moves\nthat do not happen",fontsize=10)
ax.set_xlabel(r"first-period resources $y$"); ax.set_ylabel(r"cost of moving $\kappa$"); ax.set_ylim(0,.46); ax.set_xlim(0,n0/(1+r)); save("f1_2")

# ---- 2.1 Rosen-Roback curves
s,tn,tl=.33,.8,.1; W=np.linspace(-.35,.35,100)
fig,axs=plt.subplots(1,2,figsize=(6.2,3.0),sharey=True)
for ax,(A,a,t) in zip(axs,[(0,.12,"Better amenity"),(.12,0,"Higher productivity")]):
    ax.plot(W,W/s,c=BL); ax.plot(W,-tn/tl*W,c=G1)
    if a: ax.plot(W,(W+a)/s,c=BL,ls="--")
    if A: ax.plot(W,(A-tn*W)/tl,c=G1,ls="--")
    den=s*tn+tl; we=(s*A-tl*a)/den; re=(A+tn*a)/den; ax.plot([0],[0],"o",c=BL,ms=5); ax.plot([we],[re],"o",mfc="white",mec=BL,ms=6)
    ax.set_ylim(-.6,.75); ax.set_title(t,fontsize=11); ax.set_xlabel(r"$\ln w$"); ax.set_xticks([0]); ax.set_yticks([0])
axs[0].set_ylabel(r"$\ln r$"); axs[0].text(.13,.18,"households",fontsize=9.5); axs[0].text(-.33,.62,"",fontsize=9); axs[0].text(.03,-.5,"firms",fontsize=9.5,color=G1); save("f2_1")

# ---- 2.2 incidence
kb=np.linspace(0,6,200); ph,ka=.3,.5
fig,ax=plt.subplots()
for mm,ls,t in [(.1,"-",r"weak attachment"),(2.0,"--",r"strong attachment")]:
    den=2*ph+ka+kb+2*mm; ax.plot(kb,kb/den,c=BL,ls=ls,label="landowners in $b$, "+t); ax.plot(kb,(den-ph-kb)/den,c=G1,ls=ls,label="workers in $b$, "+t)
ax.set_xlabel(r"slope of inverse housing supply in the booming city, $k_b$"); ax.set_ylabel(r"share of the shock $\Delta$"); ax.set_ylim(0,1); ax.legend(ncol=2,loc="upper center",bbox_to_anchor=(.5,1.24),fontsize=8.5); save("f2_2")

# ---- 3.1 bid rents with time cost
xx=np.linspace(0,1,200); al=.3
def bid(w,T,m,p0): return p0*(1-(w*T*xx+m*xx)/w)**(1/al)
fig,ax=plt.subplots()
hi=bid(3,.12,.10,1.0); lo=bid(1,.12,.10,1.12)
ax.plot(xx,hi,c=BL,label="high wage"); ax.plot(xx,lo,c=G1,label="low wage"); env=np.maximum(hi,lo); ax.plot(xx,env,c=ACC,lw=3.5,alpha=.35,label="market rent"); i=np.argmin(abs(hi-lo)); note("3.1 crossing x",round(xx[i],2))
ax.set_xlabel(r"distance to jobs $x$"); ax.set_ylabel(r"bid rent $p(x)$"); ax.legend(); save("f3_1")

# ---- 4.1 hours and commitments
mu=np.linspace(0,.6,200); fig,ax=plt.subplots()
for ps,ls in [(.25,":"),(.5,"-"),(1,"--")]: ax.plot(mu,(1-mu)**(-ps/(1+ps)),c=BL,ls=ls,label=rf"hours, $\psi={ps}$")
ax.plot(mu,1/(1-mu),c=G1,label=r"effective risk aversion $/\,\sigma$"); ax.set_xlabel(r"housing commitment as a share of earnings, $\mu=m/(wn)$"); ax.set_ylabel("relative to no commitment"); ax.legend(); save("f4_1")
note("4 hours at mu=.3 psi=.5",round((.7)**(-1/3),3)); note("4 RRA factor .3",round(1/.7,2))

# ---- 5.1 income contingency with an informality cap
v=np.linspace(0,4,300); be=v/(1+v); fig,ax=plt.subplots(); ax.plot(v,be,c=G1,ls="--",label=r"$\beta^{*}$, all income observed")
for th,c in [(.6,BL),(.8,ACC)]: ax.plot(v,np.minimum(be,1-th),c=c,label=rf"informal productivity $\vartheta={th}$")
ax.set_xlabel(r"risk times risk aversion, $ac\sigma^{2}$"); ax.set_ylabel(r"share of the wage deducted, $\beta$"); ax.set_ylim(0,1); ax.legend(loc="upper left"); save("f5_1")

# ---- 6.1 guard labor
th=np.linspace(0,.995,400); fig,ax=plt.subplots()
for H,ls in [(3,"-"),(8,"--")]: ax.plot(th,2-np.minimum(2,np.maximum(0,np.log(np.maximum(H*(1-th),1e-9)))),c=BL,ls=ls,label=rf"$H/w={H}$")
ax.set_xlabel(r"security conferred by the title, $\vartheta$"); ax.set_ylabel(r"market labor, $\bar T-g^{*}$ ($\bar T=2$)"); ax.set_ylim(0,2.15); ax.legend(); save("f6_1")

# ---- 7 joint search: w~U[0,2] , x~U[0,1]; solve omega*
rng=np.random.default_rng(0); nn=1200; wg=(np.arange(nn)+.5)/nn*2; xg=(np.arange(nn)+.5)/nn; WW,XX=np.meshgrid(wg,xg)
def solve(K,b=.4,lam=.5,r=.004,de=.02,t=1.2):
    cost=np.minimum(t*XX,(r+de)*K); f=lambda o: b+lam/(r+de)*np.maximum(WW-cost-o,0).mean()-o
    o=brentq(f,0,2); acc=(WW-cost>=o); near=XX<.25; far=XX>=.75
    return o,lam*acc.mean(),acc[near].mean(),acc[far].mean(),(r+de)*K/t,de/(de+lam*acc.mean())
note("7 cols","omega*, hazard, accept near(x<.25), accept far(x>.75), xhat, u")
for nm,K in [("renter K=5",5),("owner K=30",30),("owner locked K=60",60)]: note("7 "+nm,np.round(solve(K),4))
or_,oo=solve(5),solve(30); fig,ax=plt.subplots(); xs=np.linspace(0,1,300)
for (o,K,ls,t) in [(or_[0],5,"--","renter"),(oo[0],30,"-","owner")]: ax.plot(xs,o+np.minimum(1.2*xs,.024*K),c=BL,ls=ls,label=t)
ra=or_[0]+np.minimum(1.2*xs,.024*5); oa=oo[0]+np.minimum(1.2*xs,.024*30)
ax.fill_between(xs,ra,oa,where=oa>ra,color="0.88"); ax.fill_between(xs,ra,oa,where=oa<ra,color="0.70")
ax.set_xlabel(r"distance of the job from the current home, $x$"); ax.set_ylabel(r"lowest acceptable wage"); ax.legend(loc="lower right"); ax.set_ylim(1.0,2.0); save("f7_1")
def lock(i0,i1,T): 
    A=lambda i:i/(1-(1+i)**-T); return 1-A(i0)/A(i1)
note("7 lock-in 4->7, 25y share of balance",round(lock(.04,.07,25),3)); note("7 lock-in 9->11.6, 20y",round(lock(.09,.116,20),3))

# ---- 8 housing search equilibrium. q=th^(1-eta)... theta=buyers per vacancy; x=M B^(1-eta) v^eta ; q=M th^(1-eta), f=M th^(-eta)
def hs(z=1.,c=.2,k=10.,r=.05,mu_=.08,be=.5,eta=.5,M=2.):
    q=lambda t:M*t**(1-eta); f=lambda t:M*t**(-eta)
    g=lambda t:q(t)*be*(z+c)/(r+mu_+(1-be)*f(t)+be*q(t))-(r*k+c)
    t=brentq(g,1e-8,1e6); B=mu_/(mu_+f(t)); v=B/t; return dict(theta=t,tom=12/q(t),price=k+(r*k+c)/q(t),vac=v/(1-B+v),buyers=B)
b0=hs(); note("8 base",{k:round(float(v),4) for k,v in b0.items()})
for nm,kw in [("z up",dict(z=1.1)),("k up",dict(k=11)),("c up",dict(c=.22)),("mu up",dict(mu_=.1)),("beta up",dict(be=.55)),("r up",dict(r=.055)),("M up",dict(M=2.2))]:
    q=hs(**kw); note("8 "+nm,{k:("+" if q[k]>b0[k]+1e-9 else "-") for k in b0})
t=np.linspace(.02,6,300); fig,ax=plt.subplots(); q=2*t**.5; f=2*t**-.5
ax.plot(t,q*.5*1.2/(.13+.5*f+.5*q),c=BL,label="expected return to a vacancy"); ax.plot(t,q*.5*1.32/(.13+.5*f+.5*q),c=BL,ls="--",label=r"after a rise in $z$"); ax.axhline(.7,c=G1,label=r"cost of a vacancy, $rk+c$")
ax.set_xlabel(r"housing market tightness $\theta_h$ (buyers per vacancy)"); ax.set_ylabel("flow value"); ax.legend(loc="lower right"); save("f8_1")

# ---- 9 ownership and unemployment, DMP with rejections
def dmp(o,phi=.35,xi=1.25,y=1.,z=.6,r=.004,de=.02,be=.5,ga=.35,M=.5):
    # abar=mean acceptance weight; owners search local jobs xi times as hard
    aO=xi*(1-phi); a=1-o*phi
    g=lambda t:a*((1-be)*(y-z)-be*ga*t)-ga*(r+de)/(M*t**-.5)
    t=brentq(g,1e-9,1e4); fr=M*t**.5; uR=de/(de+fr); uO=de/(de+fr*aO); return uR,uO,(1-o)*uR+o*uO,t
oo_=np.linspace(0,.95,60)
fig,axs=plt.subplots(1,2,figsize=(6.3,3.1),sharey=True)
for ax,xi,tt in zip(axs,[1.0,1.75],["Owners search no harder locally","Owners search harder locally"]):
    R=np.array([dmp(o,xi=xi) for o in oo_]); ax.plot(oo_,100*R[:,0],c=G1,ls="--",label="renters"); ax.plot(oo_,100*R[:,1],c=G1,label="owners"); ax.plot(oo_,100*R[:,2],c=BL,lw=2,label="all"); ax.set_title(tt,fontsize=10.5); ax.set_xlabel("ownership rate")
    note(f"9 xi={xi} o=.2/.7",[np.round(100*np.array(dmp(o,xi=xi)[:3]),2) for o in (.2,.7)])
axs[0].set_ylabel("unemployment rate (percent)"); axs[1].legend(loc="best"); save("f9_1")

# ---- 10.1 Harris-Todaro with housing
def HT(LF,k,wF=2.,wI=1.,wr=.8,R0=.05): return brentq(lambda n:(wF-wI)*LF/n+wI-R0-k*n-wr,1e-6,1e6)
ks=np.linspace(0,1.6,200); 
def dN(k,LF=.3): return (HT(LF+1e-5,k)-HT(LF-1e-5,k))/2e-5
def HT0(LF,k): return HT(LF,k)
wI0=.75
def HTb(LF,k): return brentq(lambda n:(2-wI0)*LF/n+wI0-.05-k*n-.8,1e-6,1e6)
d1=np.array([(HTb(.3+1e-5,k)-HTb(.3-1e-5,k))/2e-5 for k in ks]); fig,ax=plt.subplots(); ax.plot(ks,d1,c=BL); ax.axhline(1,c=G1,ls="--"); i=np.argmin(abs(d1-1)); note("10.1 k where dN/dLF=1",round(ks[i],2)); note("10.1 at k=0",round(d1[0],2))
ax.text(.75,1.7,"one migrant per formal job",fontsize=9.5,color=G1); ax.set_xlabel(r"slope of urban housing costs, $k$"); ax.set_ylabel(r"$dN/dL_F$"); ax.set_ylim(0,None); save("f10_1")
# ---- 10.2 loan term and density of formal employment
fig,ax=plt.subplots(); sd=np.linspace(.3,1,400)
for i,ls in [(.04,"-"),(.08,"--"),(.11,":")]:
    m=i/(1-(1+i)**-20); arg=1-i/(sd*m); T=np.where(arg>0,-np.log(np.maximum(arg,1e-12))/np.log(1+i),np.nan); ax.plot(sd,T,c=BL,ls=ls,label=rf"rate ${int(i*100)}\%$, $s^*={i/m:.2f}$"); note(f"10.2 i={i} s*, T(.8), T(.9)",(round(i/m,3),round(float(np.interp(.8,sd,T)),1),round(float(np.interp(.9,sd,T)),1)))
ax.set_ylim(15,80); ax.axhline(20,c=G2,lw=.8); ax.set_xlabel(r"density of formal employment, $s$"); ax.set_ylabel("years to repay a 20-year loan"); ax.set_xlim(.5,1.0); ax.legend(loc="upper right",bbox_to_anchor=(1.02,1.02)); save("f10_2")
P=np.array([[.90,.05,.02,.03],[.06,.82,.03,.09],[.22,.33,.25,.20],[.04,.13,.04,.79]]); ev,V=np.linalg.eig(P.T); pi=np.real(V[:,np.argmax(np.real(ev))]); pi/=pi.sum(); note("10 ergodic F I U N",pi.round(3)); 
p=np.array([1,0,0,0.]); sF=[]
for q in range(80): sF.append(p[0]); p=p@P
note("10 formal density over 80 quarters starting in F",round(np.mean(sF),3)); note("10 rows sum",P.sum(1))

# ---- 11.1 rigid wages
d=np.linspace(-.2,.1,200); al_=.35; fig,ax=plt.subplots()
# nontradable labor share om; ls elasticity eps; flexible: total labor fixed supply elasticity small
om=.65; eN=1.; eT=1/(1-.65)
flexw=om*d/(om*eN+(1-om)*eT+.3); LN=lambda w:d-w; LT=lambda w:-eT*w
ax.plot(100*d,100*(om*LN(flexw)+(1-om)*LT(flexw)),c=G1,ls="--",label="flexible wage"); wr_=np.where(flexw<0,0,flexw); ax.plot(100*d,100*(om*LN(wr_)+(1-om)*LT(wr_)),c=BL,label="downwardly rigid wage"); ax.axhline(0,c=G2,lw=.7); ax.axvline(0,c=G2,lw=.7)
note("11.1 rigid slope, flex slope",(om,round(om-(om+(1-om)*eT)*om/(om+(1-om)*eT+.3),3)))
ax.set_xlabel("change in local spending caused by housing wealth (percent)"); ax.set_ylabel("change in employment (percent)"); ax.legend(); save("f11_1")

# ---- 12.1 siting
x=np.linspace(0,1,300); p0,te,al=1.,.2,.3; pr=p0*(1-te*x)**(1/al); qx=al*(1-te*x)/pr
qs,ts=.5*.3,.2; land=qs*pr; comm=ts*x; fig,ax=plt.subplots(); ax.plot(x,land/ land[0],c=G1,ls="--",label="land cost of the unit"); ax.plot(x,(land+comm)/land[0],c=BL,label="land plus commuting"); ax.plot(x,comm/land[0],c=G1,ls=":",label="commuting"); ax.set_xlabel(r"distance of the site to jobs, $x$"); ax.set_ylabel("cost relative to land at the center"); ax.legend(); save("f12_1")
note("12.2 landlord share s*ey/(eD+eS): .3,.7,.6; eS=.5,1.5",(round(.3*.7/1.1,3),round(.3*.7/2.1,3)))

# ---- 13.1 remote work gradient
fig,ax=plt.subplots(); x=np.linspace(0,1,200)
for rho,ls in [(0,"-"),(.4,"--"),(.8,":")]: ax.plot(x,(1-.6*(1-rho)*x)**(1/.3),c=BL,ls=ls,label=rf"$\rho={rho}$")
ax.set_xlabel(r"distance to jobs $x$"); ax.set_ylabel(r"rent relative to the center"); ax.legend(title="share of days at home",title_fontsize=9.5); save("f13_1")
# ---- 13.2 screening
def appr(g,sig,cut):  # signal s=theta+sig*e, theta in{0,1}; approve if posterior>=cut
    sb=.5+sig**2*np.log(cut/(1-cut)*(1-g)/g); return g*(1-norm.cdf((sb-1)/sig))+(1-g)*(1-norm.cdf(sb/sig)), g*(1-norm.cdf((sb-1)/sig)), (1-g)*(1-norm.cdf(sb/sig))
prc=np.linspace(.15,6,300); fig,ax=plt.subplots(); cut=.8
for g,ls,c,t in [(.65,"-",BL,"excluded group, $g=0.65$"),(.92,"--",BL,"included group, $g=0.92$")]:
    a=[appr(g,1/h,cut)[0] for h in prc]; ax.plot(prc,a,c=c,ls=ls,label=t); ax.axhline(g,c=G2,lw=.7)
note("13.2 approvals at precision .3,1,2,5",[[round(appr(g,1/h,cut)[0],2) for h in (.3,1,2,5)] for g in (.65,.92)])
ax.set_xlabel(r"quality of prediction, $1/\varsigma$"); ax.set_ylabel("share approved"); ax.set_ylim(0,1.02); ax.legend(loc="center right"); save("f13_2")
(OUT/"numbers.txt").write_text("\n".join(N)+"\n",encoding="utf-8"); print("\n".join(N))
