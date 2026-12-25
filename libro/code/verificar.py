"""Numerical checks of selected propositions (independent of the proofs). Usage: python verificar.py"""
import numpy as np
from scipy.optimize import brentq, minimize, minimize_scalar
ok=lambda n,a,b,t=1e-3: print(f"{'OK ' if abs(a-b)<=t*max(1,abs(b)) else 'FAIL'} {n}: {a:.5f} vs {b:.5f}")
rng=np.random.default_rng(0)
# 2.2 incidence: solve the two-city model directly
ph,ka,kb,m,N=.3,.5,1.2,.7,1.
def eq(X): 
    f=lambda n:(X-ph*n-kb*n)-(1-ph*(N-n)-ka*(N-n))-m*(2*n-N)/N
    return brentq(f,-50,50)
n0,n1=eq(1.),eq(1.1); D=2*ph+ka+kb+2*m/N; ok("Prop 2.2 population",n1-n0,.1/D); ok("Prop 2.2 net wage b",.1-(ph+kb)*(n1-n0),.1*(D-ph-kb)/D)
# 2.4 output loss
al=.65; A=np.exp(rng.normal(0,.2,4000)); L=A**(1/(1-al)); L/=L.sum(); x=rng.normal(0,.05,4000); Ld=L*np.exp(-x/(1-al)); Ld/=Ld.sum()
V=(L*(x-(L*x).sum())**2).sum(); ok("Prop 2.4 loss",-np.log((A*Ld**al).sum()/(A*L**al).sum()),.5*al/(1-al)*V,2e-4)
# 3.2 gravity by simulation
eps=4.; Phi=rng.uniform(.5,2,(3,4)); z=rng.exponential(size=(400000,3,4))**(-1/eps); u=(Phi**(1/eps))*z; i=u.reshape(len(u),-1).argmax(1); ok("Prop 3.2 share",(i==5).mean(),Phi.ravel()[5]/Phi.sum(),5e-3)
# 4.2 hours
psi,w,mm=.5,1.,.3; n=brentq(lambda n:w/(w*n-mm)-n**(1/psi),mm+1e-9,9); ok("Prop 4.2 hours",n,(1-mm/n)**(-psi/(1+psi)))
# 5.2 optimal deduction
a,c,s2=2.,1.,.8; r=minimize_scalar(lambda b:-((1-b)/c-(1-b)**2/(2*c)-a/2*(1-b)**2*s2),bounds=(0,1),method="bounded"); ok("Prop 5.2 beta",r.x,a*c*s2/(1+a*c*s2))
# 7.1 reservation price, uniform
be,cc=.99,.005; p=brentq(lambda p:(1-be)*p+cc-be*(1-p)**2/2,0,1); v=.5
for _ in range(20000): v=-cc+be*(v**2+(1-v**2)/2) if 0<v<1 else v
ok("Prop 7.1 value iteration",v,p)
# 8.2 Hosios: planner vs equilibrium with r=0
M,eta,mu,z_,c_=2.,.4,.08,1.,.2
def W(lv):
    v=np.exp(lv); B=brentq(lambda B:M*B**(1-eta)*v**eta-mu*(1-B),1e-12,1); return -(z_*(1-B)-c_*v),B/v
t=minimize_scalar(lambda l:W(l)[0],bounds=(-9,0),method="bounded",options={"xatol":1e-10}).x; thP=W(t)[1]
q=lambda t:M*t**(1-eta); f=lambda t:M*t**(-eta)
thE=brentq(lambda t:q(t)*eta*(z_+c_)/(mu+(1-eta)*f(t)+eta*q(t))-c_,1e-6,1e4); ok("Prop 8.2 Hosios",thP,thE)
# 10.1 migrants per job
g=lambda LF,k:brentq(lambda n:1.25*LF/n+.75-.05-k*n-.8,1e-6,1e6); k=.7; n=g(.3,k); ok("Prop 10.1",(g(.3001,k)-g(.2999,k))/2e-4,(1.25/n)/(1.25*.3/n**2+k))
# 10.2 term
i_,s=.04,.8; mP=i_/(1-(1+i_)**-20); B=1.;T=0
while B>0: Bp=B; B=B*(1+i_)-s*mP; T+=1
ok("Prop 10.2 term (whole years)",T,np.ceil(-np.log(1-i_/(s*mP))/np.log(1+i_)))
# 13.3 variance and one-step error
ph_=.8; e=rng.normal(size=400000); p=np.zeros_like(e)
for j in range(1,len(e)): p[j]=ph_*p[j-1]+e[j]
ok("Prop 13.3 variance",p.var(),1/(1-ph_**2),2e-2); ok("Prop 13.3 error",np.diff(p).var(),2/(1+ph_),2e-2)
