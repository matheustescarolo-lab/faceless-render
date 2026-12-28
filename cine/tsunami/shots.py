"""Una toma por frase del guion cr20c. Cada una: camara, luz, mar y objetos en funcion del segundo t."""
import numpy as np
from coast import H,LH,HL
def sun(az,el):a,e=np.radians(az),np.radians(el);return np.array([np.cos(a)*np.cos(e),np.sin(a)*np.cos(e),np.sin(e)])
def sm(a,b,x):x=np.clip((x-a)/(b-a),0,1);return x*x*(3-2*x)
def I(x,y,z,s=1,rx=0,ry=0,rz=0,t=(1,1,1),m=0,sd=.5):return [x,y,z,s,rx,ry,rz,sd,*t,m]
V=240.
sh_=lambda t,k:k*np.array([np.sin(t*7.1)+.6*np.sin(t*15.3),np.sin(t*6.3+1)+.6*np.sin(t*13.1),np.sin(t*8.7+2)])
def carrera(t):   # travelling frontal bajo: el avion y el frente del tsunami, a la par
    x=V*t;p=np.array([x,0,34+1.0*np.sin(t*1.3)]);az=np.radians(31+7*t);d=66
    e=p+np.array([np.cos(az)*d,-np.sin(az)*d,-13+2*t]);return dict(land=0.,eye=e+sh_(t,.08),tgt=p+[1,3,-13],fov=54,roll=np.radians(-7+1.5*t),sun=sun(-62,34),bH=2.2,bW=16,bX=x+1,bV=V,r0=4.,gl=1.5,amp=.75,deep=DP,inst=dict(airliner=[I(*p,1,.05*np.sin(t*1.1),-.02,0)]),shC=p,shR=60,ha=.9,ex=.52,near=1.)
DP=(.006,.085,.125)
def shot(i,t):
    if i==0:return carrera(t)
    if i==10:return carrera(t-1.83333)       # bucle: misma toma en tiempo negativo, empata con el cuadro 1
    if i==1:   # cenital que se abre a gran plano general
        x=V*t;k=sm(0,3.1,t);z=150*(16.**k);e=np.array([x-30-60*k,-10-40*k,z]);return dict(land=0.,eye=e,tgt=(x+4+.12*z,0,0),fov=46,roll=np.radians(16-10*k),sun=sun(-40,52),bH=1.,bW=30+60*k,bX=x+14,bV=V,gl=1.3,bR=1/5200.,amp=1.15,deep=DP,inst=dict(airliner=[I(x,0,60)]),shC=(x,0,30),shR=90,ha=3.15,near=5.,r0=60.,ex=.50)
    if i==2:   # plano general a la altura de los ojos, travelling lateral
        fx=-150+190*t;hv=.45*sm(-90,60,fx)+.25*np.sin(t*.9);e=(226-14*t,-262+12*t,17.);return dict(land=0.,eye=e,tgt=(8-3*t,0,14),fov=54,deep=DP,sun=sun(-70,30),bH=.9,bW=42,bX=fx,bV=190,gl=1.,amp=.62,wl=0.,inst=dict(ship=[I(0,0,-10+hv,1,.012*np.sin(t*.8),-.006*np.sin(t*.7+1),.0)]),shC=(0,0,15),shR=130,ha=.8,ex=.52)
    if i==3:   # plano detalle: la marca de calado y un metro de agua
        L=1.0*sm(.55,1.55,t);e=np.array([72.4-.5*t,-30.5+1.3*t,1.15+.35*t]);return dict(land=0.,eye=e,tgt=(70.2,-15.5,1.25+.15*t),fov=42,roll=np.radians(3),sun=sun(-100,42),deep=DP,lvl=L-.35,amp=.32,wl=L-.35,inst=dict(ship=[I(0,0,-9.3)]),shC=(70,-16,4),shR=30,ha=1.1,near=.2,ex=.50,clouds=False)
    if i in(4,):   # corte: la energia ocupa toda la columna y corre segun la profundidad
        xs,ts=CORT;fx=np.interp(t*.60+.55,ts,xs);iso=[np.interp(q,ts,xs) for q in np.arange(.1,t*.60+.55,.17)];return dict(cut=dict(fx=fx,iso=iso),eye=(-.9+.55*t,-8.6+.25*t,1.15-.1*t),tgt=(-.45+.55*t,0,-1.0),fov=52,sun=sun(60,35),ex=.60,clouds=False)
    if i==5:   # picado aereo: el frente llega a la costa y frena
        x=-318+78*t-7.5*t*t;v=78-15*t;e=np.array([x-215+30*t,-150+16*t,150-9*t]);return dict(eye=e+sh_(t,.12),tgt=(x+92+14*t,8,0),fov=52,r0=70.,roll=np.radians(3),sun=sun(-105,34),bH=1.7+.5*t,bW=9,bX=x,bV=v,bD=260.,bT=.75,gl=.0,mud=.25,amp=.7,shC=(120,20,0),shR=330,ha=1.1,ex=.52,near=2.,spray=(-330,330,5000))
    if i==6:   # contrapicado a ras de agua, a contraluz: la pared crece
        x=-268+17*t;h=2.6+3.4*t;return dict(eye=(-196+2*t,22,1.7+.1*t),tgt=(-250+3*t,16,4.6+1.2*t),fov=60,roll=np.radians(-9+2*t),sun=sun(148,24),lvl=0.,bH=h,bW=4+h*.42,bX=x,bV=17,bT=.8,mud=.22,amp=.55,shC=(-230,20,0),shR=90,ha=1.2,ex=.50,near=.2,town=False,r0=2.,spray=(-60,100,7000))
    if i==7:
        a,b=LH
        if t<2.98:   # plano entero: 3 metros contra un faro de 30
            x=a-46+17.*t;return dict(eye=(a-20+4*t,b-88+3*t,9.),tgt=(a+1,b,14.5),fov=47,sun=sun(-140,30),bH=3.,bW=4.2,bX=x,bV=17,bD=400.,bT=.9,mud=.5,amp=.5,wl=2.0,shC=(a,b,8),shR=70,ha=1.1,spray=(b-110,b+90,9000),hit=(a-11,b,9.,2.05),r0=12.,ex=.50)
        u=t-2.98;x=a-52+17*u;return dict(eye=(a+30-2*u,b-50+3*u,4.2),tgt=(a-12+2*u,b+2,19+1.5*u),fov=68,roll=np.radians(11-2*u),sun=sun(-75,34),bH=30.,bW=20,bX=x,bV=17,bT=.55,mud=.55,amp=.6,wl=2.,shC=(a-20,b,15),shR=110,ha=1.4,spray=(b-130,b+150,9000),r0=12.,ex=.52)
    if i==8:   # el mar se va: picado desde la playa, grua hacia atras
        L=.35-6.6*sm(.25,2.75,t);bo=[]
        for k,(x,y,r) in enumerate([(-17,-13,.5),(-30,5,2.5),(-13,8,-.7),(-47,-14,1.3),(-60,16,.2),(-84,-4,1.9)]):
            g=float(H(x,y));z=max(L-.32,g-.05);d=np.clip((g+.27-L)/.7,0,1);bo.append(I(x,y,z+.02*np.sin(t*2+k)*(1-d),1.15,(.42 if k%2 else -.38)*d,.05*d,r,[(.72,.12,.07),(.10,.34,.45),(.80,.66,.20),(.75,.75,.72),(.12,.40,.30),(.65,.30,.10)][k],1))
        return dict(eye=(4+2.2*t,-12+1.2*t,5.2+1.1*t),tgt=(-40,3,-4.5),fov=56,sun=sun(-42,36),lvl=L,amp=.35,wetz=.35,wet=1.,inst=dict(boat=bo,rock=RK),shC=(-35,3,0),shR=70,ha=1.3,ex=.52)
    if i==9:   # sobre el hombro: gente a salvo en el mirador
        hx,hy=HL[0]-32,HL[1]+22;hz=float(H(hx,hy));x=150+26*t;pp=[]
        for k,(dx,dy,r) in enumerate([(0,-1.25,.10),(.35,.15,-.12),(-.15,1.35,.05)]):pp.append((f'p{k}',I(hx+dx,hy+dy,float(H(hx+dx,hy+dy))-.02,1.,0,0,np.radians(150)+r)))
        return dict(eye=(hx+3.1,hy-1.9,hz+2.0+.5*t),tgt=(hx-60,hy+30,hz-24-3*t),fov=58,sun=sun(-96,42),bH=11.5,bW=8,bX=x,bV=9,bT=.7,mud=.8,amp=.5,r0=60.,inst={**{k:[v] for k,v in pp},'grass':GR},shC=(hx-60,hy+30,20),shR=230,ha=1.2,ex=.52,near=.3,spray=(-420,200,9000))
def _c():
    x=np.linspace(-4.2,4.6,900);b=-3.9+np.clip((x+1.0)/4.4,0,1)**2*(3-2*np.clip((x+1.0)/4.4,0,1))*3.45;v=2.05*np.sqrt(np.maximum(-b,.03));return x,np.r_[0,np.cumsum(np.diff(x)/v[1:])]
CORT=_c()
_g=np.random.default_rng(3)
RK=[I(x,y,float(H(x,y))-.05,s,a,b,a,sd=b) for x,y,s,a,b in zip(_g.uniform(-60,-8,34),_g.uniform(-30,30,34),_g.uniform(.12,.55,34),_g.uniform(0,6,34),_g.uniform(0,6,34))]
_x=HL[0]-32+_g.uniform(-7,3.2,5200);_y=HL[1]+22+_g.uniform(-6,6,5200);GR=[I(x,y,z-.02,s,0,0,a,sd=.5) for x,y,z,s,a in zip(_x,_y,H(_x,_y),_g.uniform(.6,1.3,5200),_g.uniform(0,6,5200))]
